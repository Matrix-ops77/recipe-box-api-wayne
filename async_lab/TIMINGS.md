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

## Week 3, Lesson 3 — Threads versus async

Same local service, ingredients (eggs, milk, bread), HTTPX client
configuration, and Python 3.12 for both HTTP runs. Timers cover request
submission through the last successful response check.

| Workload | Sequential (s) | Threaded (s) |
| --- | ---: | ---: |
| Three HTTP requests (3 workers) | 3.0201 | 1.0106 |
| Four pure-Python counting jobs (4 workers) | 0.7493 | 0.6539 |
| CPU repeat 2 | 0.7000 | 0.6488 |
| CPU repeat 3 | 0.7092 | 0.6532 |
| CPU repeat 4 | 0.7031 | 0.6446 |

The HTTP run saved 2.0095 seconds (about 2.99× speedup). Each CPU job
summed the integers from 0 through 9,999,999, and both modes returned
identical results. An extra check that started with threads measured
0.6511 s threaded and 0.6971 s sequential. These wall times cannot
establish parallel execution of Python bytecode.

```sh
uv run --python 3.12 --with-requirements async_lab/requirements.txt async_lab/threaded_io.py
uv run --python 3.12 --with-requirements async_lab/requirements.txt async_lab/threaded_cpu_demo.py
```
