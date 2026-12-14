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

## Week 3, Lesson 4 — Coroutines, await, and one entry point

Verified in the VS Code terminal with python3 -u async_lab/coroutines.py.

| Step | Output |
| --- | --- |
| Awaited coroutine | main: waiting for compute_twice, compute_twice: waiting for get_number, get_number: returning 7, Final result from main: 14 |
| Bare call, never awaited | RuntimeWarning: coroutine 'say_hello' was never awaited, and no message from inside say_hello |

The chain runs top down and the value comes back up: 7 from get_number, 14
from compute_twice, then out to ordinary Python through asyncio.run.

## Week 3, Lesson 5 — Stall the event loop on purpose

Verified in the VS Code terminal with python3 -u async_lab/event_loop.py,
same script and Python 3.9.6 for every row.

| Version | Print order | Elapsed seconds |
| --- | --- | ---: |
| One worker awaited twice | A1, A2, B1, B2 | 2.0016 |
| Worker A switched to time.sleep(1) | A1, A2, B1, B2 | 2.0027 |
| Two workers, three steps each | A1, A2, A3, B1, B2, B3 | 4.0049 |
| Same file after adding the rule comment | A1, A2, A3, B1, B2, B3 | 4.0046 |

The blocking swap changed nothing visible because main awaited worker A to
completion before calling worker B, so no other coroutine was runnable while
the loop was frozen. A side comparison with asyncio.gather ran in 1.0014
seconds with the order A1, B1, A2, B2, which is the shape where the loop
actually switches. This unit stays on plain awaits.

## Week 3, Lesson 6 — Tasks and asyncio.gather

Verified in the VS Code terminal with python3 -u async_lab/gather_demo.py.

| Workload | Elapsed seconds |
| --- | ---: |
| Three concurrent sleeps of 1s, 2s and 3s | 3.0013 |
| Same three sleeps one after another (expected) | about 6 |

The total tracks the longest wait, not the sum of the waits. A second run
outside VS Code measured 3.0014 seconds. gather returns the results in the
order the awaitables were passed in, not the order they finished.

## Week 3, Lesson 7 - Concurrent HTTP with httpx

Verified in the VS Code terminal with python3 -m async_lab.async_http against
the local slow service, three nutrition calls (eggs, milk, bread), each about
one second. Timers cover the whole async with block.

| Version | Elapsed seconds |
| --- | ---: |
| Sequential sync httpx (Lesson 2 baseline) | 3.0203 |
| Sequential async httpx, one await after another | 3.1344 |
| Threaded, ThreadPoolExecutor with 3 workers (Lesson 3) | 1.0117 |
| Async httpx, concurrent via asyncio.gather | 1.0514 |

An async client on its own does not speed anything up. Awaiting the three
requests one after another cost the same as the synchronous version, because
the wait is still paid one call at a time. Handing the three requests to
asyncio.gather overlapped the waits, so the total dropped to about the
slowest call, the same result the thread pool gave.

Both runs returned status 200 for all three requests.

## Week 3, Lesson 9 - Async views and their limits

Verified in the VS Code terminal against Flask on port 5000 and the local
slow service on port 5001. Both routes requested eggs, milk, and bread.

| Flask async view | Route elapsed (s) | Curl total (s) |
| --- | ---: | ---: |
| GET /async/nutrition | 1.0444 | 1.082225 |
| GET /async/nutrition-with-blocking-db | 2.0466 | 2.049010 |

GET /recipes/async-test also returned HTTP 200 with all three results
and a shell wall time of 1.13 seconds.

The first view used httpx.AsyncClient and asyncio.gather, so the three
one-second HTTP waits overlapped inside one request. The second view still
overlapped the HTTP waits, but its synchronous SQLite query called
pause_one_second() and blocked the event loop for about one second first.
The query returned the sentinel value 1 and added about one full second.
The three HTTP calls still overlapped with one another after the query.

Async makes waiting work overlap inside one request. It does not create
unlimited server capacity. Never run blocking work directly inside an async
view. Use an async library or move the blocking call to a worker.
