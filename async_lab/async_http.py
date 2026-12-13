"""Concurrent HTTP calls to the local slow service with httpx.AsyncClient."""

import asyncio
import time

import httpx


async def main():
    start = time.perf_counter()

    async with httpx.AsyncClient() as client:
        # The three requests are handed to gather together, so their waits
        # overlap and the total time is about the slowest call, not the sum.
        responses = await asyncio.gather(
            client.get("http://127.0.0.1:5001/nutrition/eggs"),
            client.get("http://127.0.0.1:5001/nutrition/milk"),
            client.get("http://127.0.0.1:5001/nutrition/bread"),
        )

    elapsed = time.perf_counter() - start

    print("elapsed_seconds:", f"{elapsed:.4f}")
    print("statuses:", *(r.status_code for r in responses))


if __name__ == "__main__":
    asyncio.run(main())
