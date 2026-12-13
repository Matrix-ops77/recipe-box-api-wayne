"""Time three independent nutrition requests using a thread pool."""

import time
from concurrent.futures import ThreadPoolExecutor

import httpx


def main():
    with httpx.Client(base_url="http://127.0.0.1:5001", timeout=5.0) as client:
        with ThreadPoolExecutor(max_workers=3) as executor:
            start = time.perf_counter()
            futures = [
                executor.submit(client.get, "/nutrition/eggs"),
                executor.submit(client.get, "/nutrition/milk"),
                executor.submit(client.get, "/nutrition/bread"),
            ]
            for future in futures:
                future.result().raise_for_status()
            end = time.perf_counter()

    print(f"Elapsed for 3 threaded calls: {end - start:.4f} seconds")


if __name__ == "__main__":
    main()
