# Rating endpoints

These are the endpoints in this API that deal with the star ratings people
leave on a recipe, with the reason for each one.

- `GET /recipes/<id>/ratings` - lists the ratings for one recipe, plus
  the average star value. It is never served from a cache, because the
  ratings change every time somebody rates, and a stale copy would show a
  wrong average. Reading is not what we are protecting here, so it is not
  rate limited either.
- `POST /recipes/<id>/ratings` - adds one rating. It is limited to **5
  per minute**, because the ratings are anonymous and there is no token to
  check, so the limit is the only thing between a bot and thousands of
  rows dumped into one recipe.

## The feature

One Recipe has many Ratings. The rating rows carry the `recipe_id`
foreign key, so the relationship lives in the database and not just in the
code. The ratings table has four columns:

- `id` - integer primary key
- `recipe_id` - integer, foreign key to `recipes.id`, NOT NULL
- `value` - integer, NOT NULL, and it has to be between 1 and 5
- `created_at` - timestamp, NOT NULL, defaults to now

Two things are checked twice on purpose. The service layer refuses a value
that is not a whole number from 1 to 5, and the column also carries a
`CHECK` constraint called `rating_value_between_1_and_5`, so the
database refuses a bad value even if something writes to it without going
through the service. The service is the friendly error for the caller; the
constraint is the guarantee.

There is no `user_id`, so the ratings are anonymous and the POST does not
need a token. There is also no comment column and no stored average: the
average is worked out from the rows every time it is asked for, so it can
never go stale.

## How the code is split

- `app/data/ratings.py` - the data layer. `insert_rating(recipe_id,
  value)` writes the row and commits it, and `select_ratings_for_recipe(
  recipe_id)` reads the ratings back oldest first. It is the only part of
  this feature that touches the ORM.
- `app/services/ratings.py` - the service layer. It decides what is true:
  the recipe has to exist (404), the value has to be a whole number from 1
  to 5 (400), and the average is calculated here.
- `app/routes/ratings.py` - the routes. They only translate HTTP: read
  the request, call the service, map the outcome to a status code, build
  the response.

The blueprint carries `url_prefix="/recipes"`, so the routes land on
`/recipes/<id>/ratings` right next to the recipe routes.

## The rate limit on the POST

The limit is on the POST only, and it is 5 per minute per IP.

It protects the ratings from spam. The cost is that a shared IP - a school
lab or an office behind one router - shares one counter, so if people
there are rating at the same time one of them gets a 429 and has to wait a
few seconds and try again. Rating is a rare action, so that is a small
price.

One gotcha worth knowing: the limiter wraps the whole route, so a rating
that gets rejected for being out of range still uses up one of the five.
A bad request cannot be used to get free attempts.

The limit lives in the code as a decorator on the route, in
`app/routes/ratings.py`:

```python
@ratings_bp.post("/<int:recipe_id>/ratings")
@limiter.limit("5 per minute")
def create_rating(recipe_id):
    ...
```

The limiter itself is the shared one from `app/extensions.py`, the same
one that limits `POST /login` and `POST /register`. There are tests in
`tests/test_ratings.py` that check the 429 and the headers, and that the
read endpoint is never limited.
