# Draft decision rule

**Synchronous.** I start with plain synchronous code if the work is quick, there are only a few calls, or each call needs the previous one's result. I can follow the steps in order and see where an error came from. I only add concurrency when I have independent work and a measured reason to overlap it.

**Threads for blocking I/O.** If I have several independent blocking calls and most of the time goes to waiting, I try a thread pool with a worker limit. The same three nutrition calls took 3.0201 s in sequence and 1.0106 s with three workers. The server could handle the requests together, so the waits overlapped.

**Processes for heavy Python calculations.** My four counting jobs took 0.7493 s in sequence and 0.6539 s with four threads on the first run. That small difference by itself cannot show parallel Python execution. On the standard CPython build in this lab, threads in one process take turns running Python bytecode under the GIL. If a calculation splits into independent chunks and takes long enough to justify startup and moving data between workers, I would measure a process pool. Each worker process has its own interpreter and GIL and can run on its own core.
