import time

import httpx


with httpx.Client(base_url="http://127.0.0.1:5001", timeout=5.0) as client:
    start = time.perf_counter()
    client.get("/nutrition/eggs").raise_for_status()
    client.get("/nutrition/milk").raise_for_status()
    client.get("/nutrition/bread").raise_for_status()
    end = time.perf_counter()

print(f"Elapsed for 3 calls: {end - start:.4f} seconds")
