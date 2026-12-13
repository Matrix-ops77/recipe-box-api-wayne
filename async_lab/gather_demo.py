"""Run several slow coroutines at the same time with asyncio.gather."""

import asyncio
import time


async def do_thing(name, delay):
    await asyncio.sleep(delay)
    return f"{name} done after {delay}s"


async def main():
    start = time.perf_counter()

    # The three sleeps all start together, so the waits overlap and the total
    # time is about the longest sleep (3s), not the sum of all three (6s).
    task_a = asyncio.create_task(do_thing("A", 1))
    task_b = asyncio.create_task(do_thing("B", 2))
    task_c = asyncio.create_task(do_thing("C", 3))

    # gather waits for all three and returns the results in input order,
    # not in the order the tasks happened to finish.
    results = await asyncio.gather(task_a, task_b, task_c)

    end = time.perf_counter()

    print(results)
    # Slightly more than 3 seconds because of runtime overhead, but it still
    # tracks the longest wait instead of the sum of the waits.
    print(f"Took {end - start:.4f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
