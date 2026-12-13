BE105 • Week 3 • Lesson 7 • Study guide

The four timings for the same three slow calls (eggs, milk, bread, about one second each)

| Version | Elapsed seconds |
| --- | ---: |
| Sequential sync httpx | 3.0203 |
| Sequential async httpx, one await after another | 3.1344 |
| Threaded, ThreadPoolExecutor with 3 workers | 1.0117 |
| Async httpx, concurrent via asyncio.gather | 1.0514 |

Async by itself changes nothing. Awaiting the three requests one after another cost 3.1344 s, the same as the synchronous version, because the wait is still paid one call at a time. Handing the requests to gather is what overlaps them, and the total drops to about the slowest call, the same result the thread pool gave.

The async client
• httpx.AsyncClient is the async counterpart of httpx.Client. Use it inside an async with block so the connection pool is opened and closed properly.
• Await client.get(url) instead of calling it. The await hands control back to the event loop while the response is on the way.
• async with httpx.AsyncClient() as client: creates the client, runs the block, and closes the client and its connections at the end.

The concurrent version
"""Concurrent HTTP calls to the local slow service with httpx.AsyncClient."""

import asyncio
import time

import httpx


async def main():
    start = time.perf_counter()

    async with httpx.AsyncClient() as client:
        # The three requests are handed to gather together, so their waits
        # overlap and the total time is about the slowest call, not the sum.
        responses = await asyncio.gather(
            client.get("http://127.0.0.1:5001/nutrition/eggs"),
            client.get("http://127.0.0.1:5001/nutrition/milk"),
            client.get("http://127.0.0.1:5001/nutrition/bread"),
        )

    elapsed = time.perf_counter() - start

    print("elapsed_seconds:", f"{elapsed:.4f}")
    print("statuses:", *(r.status_code for r in responses))


if __name__ == "__main__":
    asyncio.run(main())

Output of python3 -m async_lab.async_http
elapsed_seconds: 1.0514
statuses: 200 200 200

The endpoint note
Our copy of the slow service serves /, /health and /nutrition/<ingredient>. The path /slow/ingredient/1 returns 404, so the calls here use http://127.0.0.1:5001/nutrition/<ingredient>, the same endpoint as the earlier baselines.

Decision rule
The rule I wrote into async_lab/DECISION_RULE.md is now based on numbers:
• Sync when the work is small, when each call needs the previous result, or when the total wait is short.
• Threads for a few independent blocking calls when the surrounding code is synchronous. 1.0117 s against 3.0 s sequential.
• Async with httpx.AsyncClient and gather for many independent slow calls, especially inside an async web handler. 1.0514 s, same win, but it stays on one thread so it scales further, and gather returns results in input order.
• Processes for real CPU work. My four counting jobs went 0.7493 s to 0.6539 s with threads, which is not a real speedup, because the GIL lets one thread at a time run Python bytecode.

Quick checks
• A service call takes 1 second and three of them run concurrently. Total time? About 1 second, not 3.
• You swap httpx.Client for httpx.AsyncClient but keep one await after another. Faster? No, 3.1344 s, the same as sync.
• One call needs a token from another. Can they overlap? Not fully, the second depends on the first.
• Async with gather versus threads. Which scales to hundreds of calls without a thread per call? Async, because it stays on one thread.

Lesson transcript and tutor feedback
Today

Welcome to your next lesson: Concurrent HTTP with httpx.

I’m preparing your personalized lesson based on what you’ve learned about tasks and asyncio.gather, what’s next, and how to reinforce your knowledge.

Step by step, you’re moving forward.

Generated your personalized lesson

Wayne, for this lesson we’re going to do something very concrete:

What we’re learning:
How to use httpx.AsyncClient to send several HTTP requests at the same time from one async function, then prove it’s faster than doing them one by one.

Why it matters:
In real backend work, your service often calls other services. If you wait on each call in order, your users pay that full wait time. If you overlap those waits, the whole thing can finish much sooner.

How it connects to real work:
This is exactly what API backends and microservices do when they call multiple downstream services (ingredients, prices, recommendations, etc.) and need to answer quickly.

By the end, you should be able to:

Create an async HTTP client with httpx.AsyncClient.
Fire 3 slow HTTP calls concurrently from one async entry point and collect the results.
Measure the time, compare it to your old sequential baseline, and update your decision rule based on real numbers.

First tiny step 🎯

We’ll start by getting a basic async HTTP client in place.

On your Mac, in your repo, create a file async_lab/async_http.py if it doesn’t exist yet, and add a minimal async “entry point” like:

Python

import asyncio

import httpx

async def main():

    print("async http starting")

if __name__ == "__main__":

    asyncio.run(main())

Then run:

Bash

python -m async_lab.async_http

and tell me what it prints (just paste the terminal output).

Made async_lab/async_http.py in VS Code with the entry point you described and ran it with python3 -m async_lab.async_http. It printed:

Text

async http starting

The module ran fine, so httpx imported cleanly and asyncio.run started the coroutine. Ready for the async client and the concurrent calls.

Nice, that’s exactly what we needed ✅

Now we’ll add the async HTTP client and make one real call to the slow service, just to confirm everything is wired up before we think about concurrency.

Here’s the pattern we’ll use:

Async HTTP client pattern (one request):

Use httpx.AsyncClient inside an async with block, then await client.get(...).

Concretely, inside your main() (replacing the print), do something like this:

Python

async def main():

    async with httpx.AsyncClient() as client:

        response = await client.get("http://localhost:5001/slow/ingredient/1")

        print("status:", response.status_code)

        print("body:", response.text)

Keep everything else in the file the same (import asyncio, import httpx, asyncio.run(main())).

Run:

Bash

python3 -m async_lab.async_http

with your slow service running on port 5001, and paste:

The exact command you ran.
The full output (status + body).

Command: python3 -m async_lab.async_http

Output:

Text

status: 200

body: {

  "calories": 155,

  "carbs_g": 1.1,

  "fat_g": 11.0,

  "ingredient": "eggs",

  "per": "100 g",

  "protein_g": 13.0,

  "took_seconds": 1.0

}

One note on the URL: I used http://127.0.0.1:5001/nutrition/eggs instead of /slow/ingredient/1, because that path 404s on the slow service I have running locally. Our copy serves /, /health and /nutrition/<ingredient>, and that is the same endpoint I used for the sequential and threaded baselines earlier. The status 200 and the took_seconds of 1.0 confirm it is the same slow service.

Perfect. You’ve got a working async client talking to the same slow endpoint you used for your baselines ✅

Next, we’ll measure an async version that is still sequential, on purpose. Then we’ll fix it to be concurrent.

Here’s what we’re aiming for in this step:

Run 3 async requests one after another inside main(), and time how long that takes.

Because each call takes about 1 second, we expect the total to be around 3 seconds, just like your original sequential baseline.

In main(), update it roughly like this pattern (don’t copy-paste blindly; adapt to your nutrition/eggs endpoint):

Python

import time

async def main():

    start = time.perf_counter()

    async with httpx.AsyncClient() as client:

        r1 = await client.get("http://127.0.0.1:5001/nutrition/eggs")

        r2 = await client.get("http://127.0.0.1:5001/nutrition/eggs")

        r3 = await client.get("http://127.0.0.1:5001/nutrition/eggs")

    elapsed = time.perf_counter() - start

    print("elapsed_seconds:", elapsed)

    print("statuses:", r1.status_code, r2.status_code, r3.status_code)

Key ideas here:

All 3 awaits are inside the async with block.
Each request is awaited before the next one starts → still sequential.

Your turn:

Apply that pattern in async_http.py (keeping your imports and asyncio.run(main())).
Run python3 -m async_lab.async_http.
Paste:
The code of your main() only.
The terminal output (elapsed time + statuses).

Here is my main():

Python

async def main():

    start = time.perf_counter()

    async with httpx.AsyncClient() as client:

        r1 = await client.get("http://127.0.0.1:5001/nutrition/eggs")

        r2 = await client.get("http://127.0.0.1:5001/nutrition/milk")

        r3 = await client.get("http://127.0.0.1:5001/nutrition/bread")

    elapsed = time.perf_counter() - start

    print("elapsed_seconds:", f"{elapsed:.4f}")

    print("statuses:", r1.status_code, r2.status_code, r3.status_code)

Terminal output:

Text

elapsed_seconds: 3.1344

statuses: 200 200 200

That matches my old baseline: the sequential httpx version was 3.0203 s and the threaded version was 1.0117 s for the same three ingredients, so about 3 seconds here too. Using an async client alone does not make it fast, because each await still blocks until that response is fully read before the next request starts. The timing has to sit around the whole block, which is why I put start before the async with and end after it.

Exactly right: you just proved that “async” by itself doesn’t give you a speedup 🚦

You used an async client, but
You still did await → await → await in sequence,
So the total time is basically the sum of all three waits.

Now we’ll do the real async move: fire those 3 requests so they run concurrently, using the orchestration pattern you already practiced (asyncio.gather / tasks).

Plain-language goal for this step:

Keep the same URLs and validation, but change only the middle so the three HTTP calls overlap in time instead of waiting one after another.

The shape you want inside main() is:

Still start the timer before the block, stop it after.
Still use async with httpx.AsyncClient() as client:.
Inside that block, instead of three sequential await client.get(...), create three concurrent operations and wait for them together (using the pattern you used in the last lesson).

Try updating just the “three requests” part of main() to use that pattern, then:

Run python3 -m async_lab.async_http again.
Paste:
Your updated main()
The new terminal output (elapsed + statuses)

Don’t worry if the time isn’t “perfectly 1 second” — anything clearly closer to your threaded timing than to ~3 seconds is what we’re looking for.

Updated main():

Python

async def main():

    start = time.perf_counter()

    async with httpx.AsyncClient() as client:

        # The three requests are handed to gather together, so their waits

        # overlap and the total time is about the slowest call, not the sum.

        responses = await asyncio.gather(

            client.get("http://127.0.0.1:5001/nutrition/eggs"),

            client.get("http://127.0.0.1:5001/nutrition/milk"),

            client.get("http://127.0.0.1:5001/nutrition/bread"),

        )

    elapsed = time.perf_counter() - start

    print("elapsed_seconds:", f"{elapsed:.4f}")

    print("statuses:", *(r.status_code for r in responses))

Terminal output:

Text

elapsed_seconds: 1.0514

statuses: 200 200 200

That is about a second, so the three one-second waits overlapped. Side by side for the same three ingredients: sequential httpx 3.1344 s, sequential sync httpx 3.0203 s, threaded 1.0117 s, and now async with gather 1.0514 s. The async version is in the same range as the threaded one, which makes sense because both just overlap the same waiting.

That’s a clean async implementation, and your reasoning is spot on 💪

You’ve now got all four timings for the same three calls:

Version	Time (s)	What it’s doing
Sequential sync httpx	3.0203	One request finishes before next starts
Sequential async httpx	3.1344	Same behavior, just inside async
Threaded	1.0117	Overlaps the three waits using threads
Async + asyncio.gather	1.0514	Overlaps the three waits using coroutines
Save to notebook

So you’ve clearly:

Created an async HTTP client and fired several requests concurrently ✅
Verified the concurrency gain against your sequential baseline ✅

Next two small pieces to finish the lesson:

Record both async timings in TIMINGS.md.
Add lines (or a tiny table row) for:

The sequential async run: ~3.1344 s
The concurrent async run with gather: ~1.0514 s

Use wording that makes the difference clear (e.g. “async httpx, sequential awaits” vs “async httpx, concurrent via asyncio.gather”).

Update DECISION_RULE.md from “draft” to a working rule.
In your own words, answer things like:

When would you pick plain synchronous calls for this kind of work?
When would you pick threads (like your 1.0117 s run)?
When would you pick async with httpx.AsyncClient + gather (your 1.0514 s run)?
How do your actual numbers (3.0 vs ~1.0 seconds) support that rule?

Keep it short but specific, and base it on your measured timings, not theory.

Once you’ve done that, paste:

The new lines (or table snippet) you added to TIMINGS.md.
The updated text of DECISION_RULE.md.

I’ll sanity-check and then, if everything looks good, we can wrap this lesson 🎯

Added to TIMINGS.md:

## Week 3, Lesson 7 - Concurrent HTTP with httpx

| Version | Elapsed seconds |

| --- | ---: |

| Sequential sync httpx (Lesson 2 baseline) | 3.0203 |

| Sequential async httpx, one await after another | 3.1344 |

| Threaded, ThreadPoolExecutor with 3 workers (Lesson 3) | 1.0117 |

| Async httpx, concurrent via asyncio.gather | 1.0514 |

And DECISION_RULE.md is now a working rule instead of a draft. The short version of it:

Synchronous calls when the work is small, when each call needs the previous result, or when the total wait is short. Async alone does not help: my three awaits one after another took 3.1344 s, the same as sync, because the wait is still paid one call at a time.
Threads when I have a handful of independent blocking calls and the surrounding code is synchronous. 1.0117 s for the same three calls, about three times faster than sequential, but threads cost per thread overhead and make shared state harder to reason about.
Async with httpx.AsyncClient and asyncio.gather when I have many independent calls to slow services, especially inside an async web handler. 1.0514 s for the same three calls, the same win as threads, but it stays on one thread so it scales further, and gather returns the results in the order I asked for.
Processes for heavy CPU work, because my four counting jobs went 0.7493 s to 0.6539 s with threads, which is not a real speedup, since the GIL means one thread at a time runs Python bytecode.

The one sentence at the bottom: when the time is spent waiting on a slow service, overlap the waits, threads for a few independent blocking calls and async with gather for many of them in an async service, because my three slow calls went from about 3.0 seconds to about 1.0 second either way.

This is excellent work, Wayne 🎯

You’ve done exactly what this lesson asked for:

Built an async HTTP client with httpx.AsyncClient and used it correctly inside async with.
Shown a sequential async version (~3.1344 s) that matches your sync baseline (~3.0203 s), proving “async” alone doesn’t make things faster.
Swapped in concurrent orchestration with asyncio.gather, bringing the same three calls down to ~1.0514 s—right in line with your threaded timing (~1.0117 s).
Captured all of this cleanly in TIMINGS.md.
Turned DECISION_RULE.md into a clear, evidence-based rule that:
chooses sync for simple/short or dependent work,
uses threads for a few independent blocking calls in sync code,
prefers async + gather for many independent slow calls in async code,
keeps processes for real CPU work, not I/O.

That’s exactly how a senior backend dev justifies execution-model choices: with numbers and context, not vibes.

You’ve fully mastered this lesson.

Next up in your journey, we’ll build on this foundation and push your async / backend skills further.

Whenever you’re ready, you can move on to the next lesson from the Learn tab 🚀