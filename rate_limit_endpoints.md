# Rate-limited endpoints

These are the endpoints in this API that have a rate limit on them, with the
reason for each one and what the limit costs a normal user.

- `POST /login` - limited to **5 per minute**. This one protects real
  accounts. If somebody keeps guessing passwords, one IP can only try five
  times a minute, so guessing a password becomes too slow to be worth doing.
  The cost is that a real user who fumbles their password more than five
  times in a minute gets a 429 and has to wait about a minute and try again.
- `POST /register` - limited to **10 per hour**. This one stops bots from
  creating thousands of fake accounts. Registering is a one-time thing for a
  real person, so an hour is a more natural window than a minute, and 10 an
  hour still stops a bot. The cost is a shared IP - a school lab or an
  office behind one router - can only sign up 10 people in the same hour.
- `POST /recipes/<id>/ratings` - limited to **5 per minute**. This one
  stops a bot from filling one recipe with thousands of ratings. The
  ratings are anonymous, so there is no token to check and the limit is the
  only thing standing in the way. The cost is that a shared IP shares one
  counter, so if people in an office or a school lab rate at the same time
  one of them gets a 429 and has to wait a few seconds and try again.
  Rating is a rare action, so that is a small price.

Everything else is unlimited on purpose. `GET /recipes` and
`GET /recipes/<id>` are how people browse, and protecting them would mean
blocking normal reading for no real gain. The rating GET is unlimited for
the same reason: the ratings list changes every time somebody rates, so
there is nothing worth caching and nothing worth blocking.

The limits live in the code as decorators on the routes, in
`app/routes/auth.py`:

```python
@auth_bp.post("/login")
@limiter.limit("5 per minute")
def login():
    ...


@auth_bp.post("/register")
@limiter.limit("10 per hour")
def register():
    ...
```

and in `app/routes/ratings.py`:

```python
@ratings_bp.post("/<int:recipe_id>/ratings")
@limiter.limit("5 per minute")
def create_rating(recipe_id):
    ...
```

The limiter itself is created in `app/extensions.py`:

```python
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="memory://",
)
```

`key_func=get_remote_address` means the counter is per client IP. That is
also the biggest gotcha: everyone behind the same router shares one
counter, so a shared IP can hit the limit faster than one single person.

`storage_uri="memory://"` keeps the counters in this process's memory, so
they are gone when the server restarts. That is fine for local work. A real
deployment with more than one worker process would need a shared store like
Redis, or each worker would keep its own counters and the limit would be
much easier to get around.

When the limit is hit, the response is a 429 and the headers tell the
client where it stands:

```
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1796597390
Retry-After: 49
```

There are tests in `tests/test_rate_limit.py` that check the 429 and those
headers, and that the read endpoints are never limited. The rating limit
has the same tests in `tests/test_ratings.py`.
