# Week 3, Lesson 2 — Synchronous HTTP baseline

| Calls in order | Elapsed seconds |
| --- | ---: |
| eggs | 1.0069 |
| eggs, milk, bread | 3.0433 |

Three requests took 3.02 times as long. Each blocking GET waits for its
response before the next starts, so the delays add up.

The original runs used Python 3.9.6 and HTTPX 0.28.1. For the first run only
the eggs GET was present. Both measurements exclude client setup.
Compare future versions with the same three ingredients and the same
perf_counter boundaries, from before the first GET through the final
status check. A repeat run of the three calls took 3.0265 seconds.

## Rerun with Python 3.12

Keep slow-service running at http://127.0.0.1:5001. From the project root run

```sh
uv run --no-project --python 3.12 --with-requirements async_lab/requirements.txt async_lab/sync_baseline.py
```

The Python 3.9 dependency resolution selected AnyIO 4.12.1, which had two
audit findings. The lab requires AnyIO 4.14.2 or later. The Python 3.12
verification run used AnyIO 4.16.0 and took 3.0129 seconds for three calls.
