#!/usr/bin/env bash
#
# Acceptance check for the Recipe Box API.
#
# This hits every endpoint the app exposes and prints the status code for
# each one, then a pass / fail summary. It is the "prove the old endpoints
# still behave the same" check that goes with any change to this API.
#
# Start the dev server first:
#
#   .venv312/bin/python -m flask --app app run --port 5056
#
# then run:
#
#   bash acceptance_check.sh
#
# Two things to know before you run it:
#
#   - The rate limits are per IP and per minute, and this script spends
#     the whole allowance on purpose, to prove the limits still bite. Run
#     it against a freshly started server, or wait a minute between runs.
#   - It leaves one user row behind, because the API has no way to delete
#     an account. The last line of the output tells you how to remove it.
#
# It creates one throwaway recipe and deletes it again through the API, so
# it proves DELETE works and leaves no recipe behind.

set -u

BASE="${BASE:-http://127.0.0.1:5056}"
USER="acceptance_$(date +%s)"
TOKEN=""
USE_TOKEN=0
PASS=0
FAIL=0

status() {
    # status <method> <path> [json-body] -> the HTTP status code
    local method="$1" path="$2" body="${3:-}"
    local args=(-s -o /dev/null -w '%{http_code}' -X "$method" "$BASE$path")
    if [ "$USE_TOKEN" = "1" ] && [ -n "$TOKEN" ]; then
        args+=(-H "Authorization: Bearer $TOKEN")
    fi
    if [ -n "$body" ]; then
        args+=(-H 'Content-Type: application/json' -d "$body")
    fi
    curl "${args[@]}"
}

report() {
    # report <label> <expected> <actual>
    if [ "$3" = "$2" ]; then
        PASS=$((PASS + 1))
        printf 'PASS  %-48s %s\n' "$1" "$3"
    else
        FAIL=$((FAIL + 1))
        printf 'FAIL  %-48s expected %s, got %s\n' "$1" "$2" "$3"
    fi
}

check() {
    # check <label> <expected> <method> <path> [json-body]
    local actual
    actual="$(status "$3" "$4" "${5:-}")"
    report "$1" "$2" "$actual"
}

limit_check() {
    # limit_check <label> <method> <path> <json-body>
    # Hammer the endpoint until the limiter answers 429, then report it.
    local label="$1" method="$2" path="$3" body="$4"
    local attempt=1 code=""
    while [ "$attempt" -le 12 ]; do
        code="$(status "$method" "$path" "$body")"
        if [ "$code" = "429" ]; then
            report "$label (blocked on attempt $attempt)" 429 "$code"
            return
        fi
        attempt=$((attempt + 1))
    done
    report "$label (never blocked)" 429 "$code"
}

echo "=== Recipe Box API acceptance check ==="
echo "base: $BASE"
echo "test user: $USER"
echo

echo "--- auth endpoints ---"
check "GET /" 200 GET /
check "POST /register (new user)" 201 POST /register "{\"username\":\"$USER\",\"email\":\"$USER@example.com\",\"password\":\"pw12345\"}"
check "POST /register (duplicate)" 409 POST /register "{\"username\":\"$USER\",\"email\":\"$USER@example.com\",\"password\":\"pw12345\"}"
check "POST /register (missing password)" 400 POST /register "{\"username\":\"$USER\"}"

# The login that gets the token is also the first check.
LOGIN_OUT="$(curl -s -w '|||%{http_code}' -X POST "$BASE/login" -H 'Content-Type: application/json' -d "{\"username\":\"$USER\",\"password\":\"pw12345\"}")"
LOGIN_BODY="${LOGIN_OUT%%|||*}"
LOGIN_STATUS="${LOGIN_OUT##*|||}"
TOKEN="$(printf '%s' "$LOGIN_BODY" | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')"
USE_TOKEN=1
report "POST /login (correct password)" 200 "$LOGIN_STATUS"
check "POST /login (wrong password)" 401 POST /login "{\"username\":\"$USER\",\"password\":\"wrong\"}"
check "POST /login (missing password)" 400 POST /login "{\"username\":\"$USER\"}"

echo
echo "--- recipe endpoints (reads) ---"
check "GET /recipes" 200 GET /recipes
check "GET /recipes/2" 200 GET /recipes/2
check "GET /recipes/9999 (missing)" 404 GET /recipes/9999

echo
echo "--- recipe endpoints (writes) ---"
USE_TOKEN=0
check "POST /recipes (no token)" 401 POST /recipes "{\"title\":\"no token probe\",\"ingredients\":\"water\"}"
USE_TOKEN=1
check "POST /recipes (missing title)" 400 POST /recipes "{\"ingredients\":\"water\"}"

CREATE_OUT="$(curl -s -w '|||%{http_code}' -X POST "$BASE/recipes" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d "{\"title\":\"Acceptance probe $USER\",\"ingredients\":\"water\",\"instructions\":\"none\"}")"
CREATE_BODY="${CREATE_OUT%%|||*}"
CREATE_STATUS="${CREATE_OUT##*|||}"
PROBE_ID="$(printf '%s' "$CREATE_BODY" | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')"
report "POST /recipes (with token)" 201 "$CREATE_STATUS"

check "POST /recipes (duplicate title)" 409 POST /recipes "{\"title\":\"Acceptance probe $USER\",\"ingredients\":\"water\"}"
check "PATCH /recipes/4 (not the owner)" 403 PATCH /recipes/4 "{\"title\":\"hijacked\"}"
check "PATCH /recipes/9999 (missing)" 404 PATCH /recipes/9999 "{\"title\":\"nope\"}"
check "PATCH /recipes/<probe> (owner)" 200 PATCH "/recipes/$PROBE_ID" "{\"title\":\"Acceptance probe renamed $USER\"}"
check "DELETE /recipes/<probe>" 204 DELETE "/recipes/$PROBE_ID"
check "GET /recipes/<probe> after delete" 404 GET "/recipes/$PROBE_ID"

echo
echo "--- rating endpoints (new) ---"
check "GET /recipes/2/ratings" 200 GET /recipes/2/ratings
check "POST /recipes/2/ratings (value 4)" 201 POST /recipes/2/ratings "{\"value\": 4}"
check "POST /recipes/2/ratings (value 0)" 400 POST /recipes/2/ratings "{\"value\": 0}"
check "POST /recipes/2/ratings (value 6)" 400 POST /recipes/2/ratings "{\"value\": 6}"
check "POST /recipes/9999/ratings (missing recipe)" 404 POST /recipes/9999/ratings "{\"value\": 3}"
check "GET /recipes/9999/ratings (missing recipe)" 404 GET /recipes/9999/ratings

echo
echo "--- rate limits (the allowance is spent on purpose) ---"
limit_check "POST /login" POST /login "{\"username\":\"$USER\",\"password\":\"wrong\"}"
limit_check "POST /recipes/2/ratings" POST /recipes/2/ratings "{\"value\": 4}"
check "GET /recipes/2/ratings (reads stay open)" 200 GET /recipes/2/ratings
check "GET /recipes (reads stay open)" 200 GET /recipes

echo
TOTAL=$((PASS + FAIL))
echo "=== $PASS of $TOTAL checks passed ==="
if [ "$FAIL" -ne 0 ]; then
    echo "$FAIL check(s) failed."
    exit 1
fi
echo "All checks passed."
echo "Left behind: one user row. Remove it with:"
echo "  sqlite3 recipes.db \"delete from users where username='$USER';\""
