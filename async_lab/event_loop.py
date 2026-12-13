"""Two coroutines taking turns on one event loop.

Rule: never use time.sleep() in a coroutine; it blocks the event loop.
Use await asyncio.sleep() so other coroutines can run while this one waits.
"""

import asyncio
import time


async def worker_a():
    print("A: step 1")
    await asyncio.sleep(1)
    print("A: step 2")
    await asyncio.sleep(1)
    print("A: step 3")


async def worker_b():
    print("B: step 1")
    await asyncio.sleep(1)
    print("B: step 2")
    await asyncio.sleep(1)
    print("B: step 3")


async def main():
    print("start main")
    start = time.perf_counter()
    await worker_a()
    await worker_b()
    elapsed = time.perf_counter() - start
    print(f"total elapsed: {elapsed:.4f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
