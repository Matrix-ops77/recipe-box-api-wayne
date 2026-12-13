# Decision rule for slow downstream calls

All numbers below are measured on this machine against the local slow service,
three nutrition calls (eggs, milk, bread), each taking about one second.

| Version | Elapsed seconds |
| --- | ---: |
| Sequential sync httpx | 3.0203 |
| Sequential async httpx, one await after another | 3.1344 |
| Threaded, ThreadPoolExecutor with 3 workers | 1.0117 |
| Async httpx, concurrent via asyncio.gather | 1.0514 |

**Synchronous calls.** I stay with plain sync calls when the work is small, when
each call needs the previous call's result, or when the total wait is short
enough that the extra machinery is not worth it. One request at a time keeps
the code easy to read and to trace. Using an async client by itself does not
help either: awaiting the three requests one after another took 3.1344 s, the
same as the sync version, because the wait is still paid one call at a time.

**Threads.** I use a thread pool when I have several independent blocking
calls and the surrounding code is synchronous. The same three calls took
1.0117 s, about three times faster than sequential. Threads cost per thread
overhead and make shared state harder to reason about, so I keep the pool
small and the work clearly separated.

**Async with httpx.AsyncClient and asyncio.gather.** I use this when I have
many independent calls to slow services, especially inside an async web
handler where a thread per call would be awkward. The same three calls took
1.0514 s, the same win as threads, because both approaches overlap the same
waiting. The difference is that async stays on one thread, so it scales to
many more calls, and gather hands the results back in the order I asked for.

**Processes for heavy CPU work.** Neither threads nor async make pure Python
math faster. My four counting jobs took 0.7493 s sequential and 0.6539 s
threaded, which is not a real speedup, because in standard CPython one
thread at a time runs Python bytecode under the GIL. For CPU-heavy work that
splits into independent chunks, I would measure a process pool, where each
worker has its own interpreter and can use another core.

**In one sentence.** When the time is spent waiting on a slow service, overlap
the waits: threads for a small number of independent blocking calls, async
with gather for many of them in an async service, because my three slow calls
went from about 3.0 seconds to about 1.0 second either way.
