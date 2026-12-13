"""Compare a pure-Python calculation in sequence and in a thread pool."""

import time
from concurrent.futures import ThreadPoolExecutor


def count_up(limit: int) -> int:
    total = 0
    for number in range(limit):
        total += number
    return total


def main():
    limits = [10_000_000] * 4
    start = time.perf_counter()
    sequential = [count_up(limit) for limit in limits]
    sequential_elapsed = time.perf_counter() - start

    with ThreadPoolExecutor(max_workers=4) as executor:
        start = time.perf_counter()
        threaded = list(executor.map(count_up, limits))
        threaded_elapsed = time.perf_counter() - start

    if sequential != threaded:
        raise RuntimeError("The two runs produced different sums")

    print(f"Sequential CPU: {sequential_elapsed:.4f} seconds")
    print(f"Threaded CPU:   {threaded_elapsed:.4f} seconds")


if __name__ == "__main__":
    main()
