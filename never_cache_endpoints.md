# Never-cache endpoints

These are the endpoints in this API that must never be served from a
cache, with the reason for each one.

- `POST /login` - it issues a JWT. If the response were cached, the next
  caller could get somebody else's token back, and a token could keep
  working long after it should have expired.
- `POST /register` - it creates a user. A cached success response would tell
  a second person their account was created when no request was ever made,
  and a cached 409 would report a conflict that no longer exists.
- `GET /recipes/<id>` - one recipe is a primary key lookup, so it is cheap
  and there is nothing to gain from caching it. On the other hand it can go
  out of date: an edit or a delete could still be served from the cache, and
  a recipe can be flipped to `is_public = 0`, so a stale copy could show
  content that should be private.
- `PATCH /recipes/<id>` - it writes, and the permission check depends on
  who is calling. A cached response would replay the same answer for a
  later update that never happened, and it would let somebody else see that
  an update was allowed.
- `DELETE /recipes/<id>` - it writes, and it answers 204 with no body. A
  cached 204 would tell the caller the recipe is gone when it might not be,
  and it would hide that somebody else already deleted it.
- `GET /recipes/<id>/ratings` - it reads the ratings for one recipe and
  works out the average from them. The ratings change every time somebody
  rates, so a cached copy would show a stale average, and the whole point
  of the number is that it is true right now. It is also a read, so there
  is nothing to gain from caching it either.
- `POST /recipes/<id>/ratings` - it writes a new rating. A cached 201
  would tell a caller their rating was saved when it was not, and a cached
  400 would report a value as out of range when it is not.

`GET /recipes` is the only endpoint in this project that gets a cached copy,
and that copy is dropped after any successful write.

The same rule is written down in code, in `app/routes/recipes.py`:

```python
NEVER_CACHE_ENDPOINTS = frozenset({
    "recipes.get_recipe",
    "recipes.create_recipe",
    "recipes.update_recipe",
    "recipes.delete_recipe",
})
```

The auth endpoints (`/register` and `/login`) live in a different
blueprint, so they are never decorated with `@cache.cached` in the first
place. The rating endpoints live in their own blueprint too
(`app/routes/ratings.py`), and they are never decorated either - so
`GET /recipes/<id>/ratings` is always read fresh from the database. There
is a test in `tests/test_ratings.py` that changes a rating straight in the
database and checks that the next GET shows the new value.

There is also a test that asserts `recipes.list_recipes` is the only recipe
endpoint that is *not* on that list, so a new endpoint cannot quietly start
being cached without the test failing.
