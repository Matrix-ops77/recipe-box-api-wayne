"""Async Flask views for BE105 Week 3, Lesson 9.

The first view overlaps several slow HTTP waits. The second deliberately
runs a blocking SQLite query inside an async view so the cost is visible.
"""

import asyncio
import time

import httpx
from flask import Blueprint, jsonify, request
from sqlalchemy import text

from ..extensions import db

async_views_bp = Blueprint("async_views", __name__, url_prefix="/async")

SLOW_SERVICE_URL = "http://127.0.0.1:5001"
DEFAULT_INGREDIENTS = ("eggs", "milk", "bread")


def requested_ingredients():
    """Read a comma-separated ingredient list from the query string."""
    raw = request.args.get("ingredients", "")
    ingredients = tuple(part.strip() for part in raw.split(",") if part.strip())
    return ingredients or DEFAULT_INGREDIENTS


async def fetch_nutrition(client, ingredient):
    """Fetch one ingredient and fail loudly on a bad response."""
    response = await client.get(f"{SLOW_SERVICE_URL}/nutrition/{ingredient}")
    response.raise_for_status()
    return response.json()


def blocking_recipe_count():
    """Run a deliberately slow, synchronous SQLite query.

    SQLite has no built-in sleep function, so this teaching demo registers
    one on the current connection. The database call then blocks the event
    loop for about one second while SQLite is executing the SELECT.
    """
    raw_connection = db.session.connection().connection.driver_connection
    raw_connection.create_function(
        "pause_one_second",
        0,
        lambda: (time.sleep(1), 1)[1],
    )
    return db.session.execute(text("SELECT pause_one_second()")).scalar_one()


async def blocking_recipe_count_task():
    """Make the blocking query schedulable by asyncio.gather."""
    return blocking_recipe_count()


@async_views_bp.get("/nutrition")
async def concurrent_nutrition():
    """Call the slow service concurrently for every ingredient."""
    ingredients = requested_ingredients()
    started = time.perf_counter()

    async with httpx.AsyncClient(timeout=5.0) as client:
        results = await asyncio.gather(
            *(fetch_nutrition(client, ingredient) for ingredient in ingredients)
        )

    elapsed = time.perf_counter() - started
    return jsonify(
        {
            "mode": "concurrent_http",
            "ingredients": list(ingredients),
            "results": results,
            "elapsed_seconds": round(elapsed, 4),
        }
    )


@async_views_bp.get("/nutrition-with-blocking-db")
async def nutrition_with_blocking_db():
    """Show that blocking database work stalls the async event loop."""
    ingredients = requested_ingredients()
    started = time.perf_counter()

    async with httpx.AsyncClient(timeout=5.0) as client:
        recipe_count, *results = await asyncio.gather(
            blocking_recipe_count_task(),
            *(fetch_nutrition(client, ingredient) for ingredient in ingredients),
        )

    elapsed = time.perf_counter() - started
    return jsonify(
        {
            "mode": "blocking_db_inside_async_view",
            "recipe_count": recipe_count,
            "ingredients": list(ingredients),
            "results": results,
            "elapsed_seconds": round(elapsed, 4),
            "rule": (
                "Never run blocking work directly inside an async view. "
                "Use an async library or move the blocking call to a worker."
            ),
        }
    )
