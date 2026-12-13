# BE105 Week 3 - Asynchronous Python with asyncio

Maestro notebook export, lessons 1 through 7.

**Lesson 1 · Where a program waits**

Nice, let’s lock this in and then I’ll give you a big study guide you can reuse later 🔒📚

**Fast recap (plain language):**

1. **Waiting vs computing**

   - **Waiting** = program is paused for something external (network, disk, DB, another service).

     - Examples: `requests.get(...)`, `f.read()`, slow DB query.
   - **Computing** = CPU is actively doing work (loops, math, parsing, JSON decoding).

     - Examples: big `for` loops, `heavy_math(x)`, `complex_formula(x)`.
2. **I/O-bound vs CPU-bound**

   - **I/O-bound work** = total time is dominated by **waiting on I/O** (Input/Output).

     > Feels slow because network/disk/DB is slow, not because CPU is maxed out.

     - e.g. many HTTP calls, reading lots of files from slow disk.
   - **CPU-bound work** = total time is dominated by **CPU doing calculations**.

     > Feels slow because the CPU is constantly busy.

     - e.g. looping over millions of items doing heavy math or hashing.
3. **Blocking vs non-blocking (conceptual, not syntax):**

   - **Blocking operation** = current flow *stops* and waits until it’s done.

     - While blocked, that piece of code can’t do anything else.
     - e.g. “Go to the kitchen and don’t come back until the food is ready.”
   - **Non-blocking operation** = you start something that might take time, but you’re allowed to do **other work** while you wait.

     - e.g. “Put in three orders with the kitchen, then go take drink orders while they cook.”

   Key point:

   - Non-blocking does **not** make the CPU compute faster;
   - It just helps you **not waste time** when you’d otherwise be idle and waiting.
4. **When overlapping helps (your big mental rule):**

   - If code is **I/O-bound** and doing *multiple independent* waits  
     → overlapping those waits *can* reduce total wall time.

     - Many HTTP calls to the same/other APIs.
     - Many file reads, many DB calls.
   - If code is **CPU-bound** (CPU grinding constantly)  
     → overlapping doesn’t make the math/CPU work itself faster.

     - Same amount of computation must be done.

Here’s the **study guide** you asked for — something you can review quickly before you touch async/threading later 🔁

### 1. Core definitions (flashcard style)

- **Waiting**

  > Program is paused, doing nothing, because it’s waiting for an external resource (network, disk, DB, another service).
- **Computing**

  > Program is actively using the CPU to execute instructions and do calculations.
- **I/O-bound work**

  > Work whose speed is limited mainly by I/O (network, disk, DB). CPU often idle, waiting.
- **CPU-bound work**

  > Work whose speed is limited mainly by CPU calculations. CPU is busy most of the time.
- **Blocking operation**

  > An operation that does not let the current flow continue until it finishes (the waiter just stands and waits).
- **Non-blocking operation**

  > An operation that lets other eligible work run while the external operation is still in progress (waiter can handle other tables while food cooks).

### 2. Quick visual table

| Question | I/O-bound | CPU-bound |
| --- | --- | --- |
| Main cause of slowness? | Waiting on network/disk/DB | Heavy calculations / loops |
| CPU during most of the time? | Often idle, not fully used | Busy/pegged doing work |
| Typical examples | HTTP calls, file reads, DB queries | Numerical loops, hashing, parsing huge data in-memory |
| Does overlapping waiting help? | Often yes (if waits are independent) | Not much; CPU still must do same work |

### 3. How to analyze a snippet (step-by-step checklist)

When you see *any* code and want to understand its performance nature:

1. **Scan for I/O first**

   - Look for: `requests.get`, `read()`, DB client calls, socket calls, anything that touches network/disk.
   - Mark those as **waiting** segments.
2. **Scan for heavy loops/computation**

   - Large `for` or `while` loops, nested loops, big list comprehensions with math or expensive functions.
   - Mark those as **computing** segments.
3. **Decide I/O-bound vs CPU-bound**

   - Ask: “Where does this program spend **most** of its time — in waiting lines or in the kitchen?”
   - Mostly waiting lines → **I/O-bound**.
   - Mostly kitchen work → **CPU-bound**.
4. **Ask if overlapping could help**

   - Multiple **independent** waits?  
     → Maybe overlapping will help (e.g. several HTTP/file/DB calls).
   - Mostly pure CPU compute?  
     → Overlap doesn’t reduce total compute time.

### 4. Mini examples to practice (with answers)

You can quiz yourself later with these.

**Example 1**

```
for user_id in ids:
    response = requests.get(f"https://api.example.com/users/{user_id}")
    users.append(response.json())
```

- Mostly waiting or computing? → **Waiting (I/O-bound)**
- Could overlapping help? → **Yes, multiple independent HTTP calls.**

**Example 2**

```
for x in big_list:
    value = (x ** 3 - 5 * x + 7) ** 2
    total += value
```

- Mostly waiting or computing? → **Computing (CPU-bound)**
- Could overlapping help? → **Not really; CPU still must do all math.**

**Example 3**

```
with open("huge.json") as f:
    text = f.read()

data = json.loads(text)
```

- `f.read()` → **Waiting on disk (I/O)**
- `json.loads(text)` → **Computing (CPU)**
- Overall nature depends on which dominates in reality, but conceptually:

  - Disk read = I/O-bound piece
  - Parsing = CPU-bound piece

### 5. Quick mental slogans you can remember

- “**Slow doesn’t always mean CPU busy** — sometimes it’s just waiting.”
- “If I see `requests.get` or `read()`, I should ask: how much time is just waiting?”
- “Overlapping makes **waiting** less painful; it doesn’t make **math** faster.”

If you’d like, I can turn this into a **checklist you follow line by line** the next time you debug a slow endpoint:

1. mark waiting spots, 2) mark compute spots, 3) label I/O- vs CPU-bound, 4) decide if overlapping is even worth thinking about.

Welcome to your next lesson: **Where a program waits**.

I’m preparing a personalized lesson based on what you’ve learned, what comes next, and how best to reinforce your knowledge.

Step by step, you’re moving forward.

Wayne, let’s keep this tight and practical, just how you asked 🔧

For this lesson, here’s what we’re doing:

1. **What we are learning:**  
   How to see *where* your program is actually working vs. just sitting and waiting.
2. **Why it matters:**  
   When something is slow, you need to know: is the CPU busy, or is it just waiting on the network/disk? That decides what kind of fix is even possible.
3. **How it connects to real work:**  
   In real backend systems, this is how you decide:

   - “Can I make this endpoint faster by overlapping calls?”
   - Or “No, this is heavy computation, I need a different strategy.”
4. **What you should be able to do by the end:**

   - Point to lines in code and say: “Here it’s **waiting**, here it’s **computing**.”
   - Tell if a slow program is **I/O-bound** or **CPU-bound**.
   - Decide if overlapping waiting *could* help or not.

Let’s start with something you know: the **waiter and kitchen** analogy 🍽️

- The *kitchen* is doing the real cooking = **computing**.
- The *waiter* is often just standing around, waiting for the food = **waiting**.

In your code:

- When it’s doing math / hashing / loops → like the kitchen cooking → **computing**.
- When it’s waiting on a file or HTTP response → like the waiter waiting → **waiting**.

Make sense so far: the difference between *doing work* vs *waiting on someone else*?

Yes, that makes sense

What do you think? Take a shot at the question below 👇

**Imagine this backend code:**

**python**

```
start = time.time()
response = requests.get("https://example.com/data")
items = json.loads(response.text)
for item in items:
    total += item["price"] * item["quantity"]
end = time.time()
```

**Where is the program mostly waiting, like a waiter standing by the kitchen?**

A.

During `requests.get(...)`

B.

During `json.loads(response.text)`

C.

Inside the `for` loop that multiplies price \* quantity

D.

Spread evenly across all three lines

Nice, thanks for answering so quickly 💪

In that snippet, the main **waiting** spot is:

**Python**

```
response = requests.get("https://example.com/data")
```

Here’s why:

- That line has to **go over the network**, reach `example.com`, and wait for the remote server to:

  - receive the request
  - process it
  - send back the response

During that time, your program is like a waiter just standing by the kitchen door, doing nothing but waiting.

The other parts:

- `json.loads(response.text)` → CPU is actively parsing text into Python objects = **computing**.
- The `for` loop multiplying `price * quantity` → CPU is doing straightforward math = **computing** (usually very fast compared to network).

So even if the whole thing *feels* slow, most of the slowness is usually in that `requests.get(...)` line.

Want to try another quick one like this, to lock in “where is it waiting?” before we add new terms like I/O-bound and CPU-bound?

Give me another example

What do you think for this one? 👇

**Look at this code:**

**python**

```
start = time.time()
with open("report.csv") as f:
    data = f.read()

numbers = [int(x) for x in data.split(",")]

result = 0
for n in numbers:
    result += n * n
end = time.time()
```

**Where is the program mostly waiting, like a waiter standing by the kitchen?**

A.

While opening and reading the file inside `with open(...) as f: data = f.read()`

B.

While building the list with `[int(x) for x in data.split(",")]`

C.

Inside the `for` loop that does `result += n * n`

D.

Spread evenly across all three parts

Nice job, Wayne — you nailed that one 🎯

You were right: the main **waiting** is here:

**Python**

```
with open("report.csv") as f:
    data = f.read()
```

Reason in plain language:

- When you **open and read a file**, the program has to wait for the disk to deliver the data (like waiting on the kitchen).
- After that:

  - Turning text into ints with `[int(x) for x in data.split(",")]` is the CPU working.
  - Squaring numbers in the `for` loop is also pure CPU work.

So: file open/read = mostly **waiting**, the rest = mostly **computing** 💡

Next small step: I want to give you a side‑by‑side example and have you tell me which one is “waiting on others” vs “crunching numbers.” Ready for that?

Ready—show me the example

What do you think? Focus on: which one is like “kitchen is busy cooking,” and which one is like “waiter standing by the network door” 👇

**Here are two slow programs. In each one, what is the main thing making it slow?**

**Program A:**

**python**

```
for i in range(5_000_000):
    total += i * i
```

**Program B:**

**python**

```
for i in range(50):
    response = requests.get("https://api.example.com/data")
    rows.append(response.json())
```

**Pick the best description:**

A.

Program A is mostly **waiting** on something external; Program B is mostly **computing**

B.

Program A is mostly **computing**; Program B is mostly **waiting** on something external

C.

Both are mostly **computing**

D.

Both are mostly **waiting** on something external

Love it. You’re seeing the pattern clearly now 💪

You chose: **Program A is mostly computing; Program B is mostly waiting on something external.** That’s exactly right:

- **Program A**

  ```
  for i in range(5_000_000):
      total += i * i
  ```

  This is the CPU grinding through millions of multiplications. No files, no network, no database. The “kitchen” (CPU) is slammed the whole time → **computing**.
- **Program B**

  ```
  for i in range(50):
      response = requests.get("https://api.example.com/data")
      rows.append(response.json())
  ```

  Each `requests.get(...)` goes over the network and waits for a remote server. Your program is like a waiter, standing around most of the time → **waiting on something external**.

Next step: I want to put names on these two kinds of slowness: **I/O-bound** vs **CPU-bound**.

Here’s the simple idea in words first:

- One is “slow because of **waiting** on outside stuff (network/disk)”
- One is “slow because the **CPU** is working nonstop.”

Want me to walk through those terms using Program A and Program B as the examples?

Yes, explain the terms

Great, let’s name what you’ve already been reasoning about 🔧

Using our two programs:

- **Program A** (lots of math in a loop) → CPU is busy the whole time.
- **Program B** (many HTTP requests) → mostly sitting and waiting on the network.

Here are the terms:

> ***CPU-bound work*** *= slow mainly because the* ***CPU is busy computing*** *(like Program A: big math loop).*

> ***I/O-bound work*** *= slow mainly because it’s* ***waiting on Input/Output*** *(disk, network, database, etc.) — like Program B with* `requests.get(...)`*.*

So:

- Long pure-calculation loop → **CPU-bound** 🧠
- Lots of file reads / HTTP calls / DB queries → **I/O-bound** 🌐

Quick check, no tricks:  
  
If you had to label them, would you say:

- Program A is **CPU-bound** and Program B is **I/O-bound**?

Yes, that makes sense

Perfect. Now let’s connect that to **when overlapping waiting can help** ⏱️

Key idea in plain language:

- If the work is **CPU-bound** (CPU busy nonstop), overlapping doesn’t make the CPU faster. It still has to do the same amount of work.
- If the work is **I/O-bound** (mostly waiting on network/disk), sometimes you *can* overlap those waits so total wall time goes down — because while one request is waiting, you let others wait too.

So:

- Big math loop (CPU-bound) → overlapping doesn’t really help.
- Lots of independent HTTP calls (I/O-bound) → overlapping *might* help.

Let’s try a small “which one could benefit from overlapping?” question using that idea next.

ok

What do you think? Pick the answer that best matches the “waiting vs computing” idea 👇

**You have two slow programs:**

**Program C (file processing):**

**python**

```
for name in filenames:
    with open(name) as f:
        data = f.read()
    results.append(len(data))
```

**Program D (heavy calculation):**

**python**

```
for x in big_list:
    score += complex_formula(x)
```

**Assume:**

- **Files are on a slow disk.**
- `complex_formula(x)` **is pure CPU work and very heavy.**

**Which statement is most accurate about overlapping work to make things faster?**

A.

Overlapping would mainly help Program C (file processing), not Program D (heavy calculation).

B.

Overlapping would mainly help Program D (heavy calculation), not Program C (file processing).

C.

Overlapping would make both programs much faster for the same reason.

D.

Overlapping would not help either program at all.

Nice work, Wayne — that was exactly the right call 🎯

Your pick:  
  
**“Overlapping would mainly help Program C (file processing), not Program D (heavy calculation).”**

Why that’s right, in plain language:

- **Program C (files):**

  ```
  for name in filenames:
      with open(name) as f:
          data = f.read()
      results.append(len(data))
  ```

  - Slow disk → lots of **waiting** for file data.
  - While one file read is waiting on disk, you *could* also be waiting on other files.
  - So this is **I/O-bound** and **overlapping waits can help**.
- **Program D (heavy calculation):**

  ```
  for x in big_list:
      score += complex_formula(x)
  ```

  - CPU is grinding on `complex_formula(x)` almost all the time.
  - There isn’t much “dead time” to overlap; the **CPU is the bottleneck**.
  - Overlapping doesn’t make the CPU itself faster → **CPU-bound**, overlap doesn’t help much.

So you just used:

- waiting vs computing
- I/O-bound vs CPU-bound
- and reasoned correctly about when overlapping helps 🚀

Next step: I want to give you one last mixed pair of programs and have you tell me **which one could be sped up by overlapping** and **which one couldn’t**, with a short reason. Ready for that?

Ready—show me the pair

What do you think? Focus on:

- Which one is mostly **waiting on the API**,
- Which one is mostly **CPU grinding** 👇

**You’re comparing two slow programs. Assume all HTTP calls go to the *same* external API, and** `heavy_math` **is pure CPU work.**

**Program E:**

**python**

```
for i in range(3):
    response = requests.get("https://api.example.com/user")
    users.append(response.json())
```

**Program F:**

**python**

```
for x in big_list:
    result += heavy_math(x)
```

**Which option best describes where overlapping waiting could realistically make things faster *overall* — and where it probably would not help much?**

A.

Overlapping could help Program E a lot (multiple waits on the API), but not help Program F much (pure CPU work).

B.

Overlapping could help Program F a lot (heavy CPU work), but not help Program E much (HTTP calls).

C.

Overlapping would make both Program E and F much faster for the same reason.

D.

Overlapping would not help either Program E or Program F at all.

You’re on a roll, Wayne 🔥

You answered:  
  
**“Overlapping could help Program E a lot (multiple waits on the API), but not help Program F much (pure CPU work).”**  
  
That’s exactly right.

- **Program E**

  ```
  for i in range(3):
      response = requests.get("https://api.example.com/user")
      users.append(response.json())
  ```

  Each `requests.get` mostly **waits on the API** (network + remote server). Those waits could, in theory, be overlapped — while one call is waiting, others can be waiting too. This is classic **I/O-bound** behavior.
- **Program F**

  ```
  for x in big_list:
      result += heavy_math(x)
  ```

  Here the CPU is doing **heavy\_math** almost nonstop. That’s **CPU-bound**. Overlapping doesn’t make the CPU do math faster; it still has to crunch through all of it.

So you just:

- Identified waiting vs computing,
- Labeled I/O-bound vs CPU-bound correctly,
- And chose where overlapping waiting actually helps. That’s the core of this lesson 💯

At this point, you’ve hit all the targets for this lesson.  
  
Want a quick, high-level recap of:

- blocking vs non-blocking,
- I/O-bound vs CPU-bound,
- and how to look at a new snippet and spot where it’s waiting vs computing?

**Lesson 2 · Time three calls in a row**

BE105 • Week 3 • Lesson 2 • Study guide

Quick recap

One slow call took 1.0069 s. Three in a row took 3.0433 s, about 3.02× as long. Eggs finished before milk started, and milk finished before bread started. Each wait counted toward the total.

1. Terms to remember

Synchronous GET — client.get() blocks this flow until it returns or raises an error.

Sequential — one operation finishes before the next begins. A normal loop of blocking GETs is still sequential.

I/O-bound — most of the time here goes to waiting for the service. Little CPU work is needed on the client.

Wall time — elapsed time including waits. time.perf\_counter() measures intervals in seconds. Subtract start from end. time.process\_time() misses the time spent waiting for I/O.

Baseline — a measured starting point for comparing later versions fairly.

2. How to predict the total

Sequential time ≈ sum of individual delays + overhead. For N similar requests of d seconds each, estimate N × d. The service reported took\_seconds = 1.0 for eggs. Client timing also includes sending the request and receiving the response.

Example — 0.5 s + 1 s + 2 s = about 3.5 s in sequence. With independent requests and a server able to process them together, full overlap could bring it close to 2 s. That is a prediction. This lab measured only synchronous calls.

3. Reproduce the lab

Keep the slow service running on 127.0.0.1 port 5001. /health should return status ok quickly. /nutrition/eggs should take about one second.

From \~/recipe-box-api run /usr/bin/python3 async\_lab/sync\_baseline.py. This interpreter has HTTPX 0.28.1. The project .venv312 lacked HTTPX during the lab.

import time

import httpx

with httpx.Client(base\_url="[http://127.0.0.1:5001](http://127.0.0.1:5001)", timeout=5.0) as client:

start = time.perf\_counter()

client.get("/nutrition/eggs").raise\_for\_status()

client.get("/nutrition/milk").raise\_for\_status()

client.get("/nutrition/bread").raise\_for\_status()

end = time.perf\_counter()

print(f"Elapsed for 3 calls: {end - start:.4f} seconds")

4. Test checklist

• Start the timer once before the first GET. Stop after the last. Resetting start inside a loop can leave only the final call timed.

• Check responses with raise\_for\_status(). A fast error would spoil the comparison.

• Use the same ingredients, service delay, request count and timer boundaries when comparing async later. Repeat runs to check variation.

• Speedup = baseline time ÷ new time. Compare three calls against three. The 3.02× above compares workload sizes.

5. Quick practice

Five one-second calls in sequence? About five seconds plus overhead.

Why was the empty timer near zero? It measured just the gap between timer reads.

Why can overlapping help? While one independent request waits, another can be in progress. If the next request needs the first result, that dependency limits overlap.

Lesson transcript and tutor feedback

Welcome to your next lesson: Time three calls in a row.

I’m preparing your personalized lesson based on what you’ve learned, what’s next, and how best to reinforce your knowledge.

Step by step, you’re moving forward.

Generated your personalized lesson

Wayne, in this lesson we’re going to measure how long real HTTP calls take when you do them one after another — no async yet, just a clean baseline. ⏱️

By the end, you should be able to:

Run a small sync script that calls the slow service several times.

See how total time grows as you add more sequential calls.

Explain why having this measured baseline matters before we try to make anything “faster”.

First tiny step: we just need the slow service running locally.

On your Mac, in a new terminal, follow this (if you haven’t already):

Bash

git clone [https://github.com/Maestro-College-AI-Software-Engineering/slow-service](https://github.com/Maestro-College-AI-Software-Engineering/slow-service)

cd slow-service

python -m venv venv

source venv/bin/activate \# on Mac

pip install -r requirements.txt

python app.py

It should serve on [http://127.0.0.1:5001](http://127.0.0.1:5001).

Can you do that part now and then tell me:

Is python app.py running with no errors?

When you open [http://127.0.0.1:5001/health](http://127.0.0.1:5001/health) in your browser, do you see a quick JSON response?

Are we doing any code work? Should I do this in VS Code or is it fine in the terminal because I don't want to have to switch in this lesson? That would be a pain.

Good call asking this up front 👍

We are doing code work this lesson, but you do not need to switch tools constantly.

Here’s a simple setup that will work well on your Mac:

Use Terminal for:

Running the slow service (python app.py)

Running your timing script (python your\_script.py)

Use VS Code (or any editor you like) just to edit the Python file(s).

You don’t need to touch any browser tools inside Maestro for coding.

If you really want to avoid VS Code for this lesson, you can:

Edit the file using a terminal editor (nano, vim) and

Run everything from the terminal.

Totally fine either way — the key is just:

You can edit a .py file locally.

You can run python \<file\>.py in a terminal.

Tell me which you prefer for editing the code this lesson:

Just terminal (e.g., nano + python …)

Or terminal + VS Code (edit in VS Code, run in terminal)

\~ v3.9.6

➜ git clone [https://github.com/Maestro-College-AI-Software-Engineering/slow-service](https://github.com/Maestro-College-AI-Software-Engineering/slow-service)

cd slow-service

python -m venv venv

source venv/bin/activate \# on Mac

pip install -r requirements.txt

python app.py

Cloning into 'slow-service'...

remote: Enumerating objects: 7, done.

remote: Counting objects: 100% (7/7), done.

remote: Compressing objects: 100% (5/5), done.

remote: Total 7 (delta 0), reused 7 (delta 0), pack-reused 0 (from 0)

Receiving objects: 100% (7/7), done.

zsh: command not found: python

source: no such file or directory: venv/bin/activate

zsh: /Users/wayne\_dellmyer/.local/python-shim/pip: bad interpreter: /opt/homebrew/opt/python@3.13/bin/python3.13: no such file or directory

zsh: command not found: python

slow-service on main v3.9.6

✗

Perfect, thanks for pasting the output — this is exactly the kind of thing we want to clean up step by step 💪

Right now you have two separate problems mixed together:

zsh: command not found: python → your python command isn’t pointing to a real Python.

pip is pointing to a removed Homebrew Python (python3.13).

Let’s fix this cleanly on your Mac and keep it simple.

Step 1: Check what Python you do have

In your terminal (outside any venv), run these three commands and paste the full output:

Bash

which python

which python3

python3 --version

This will tell me:

Where python3 lives

Whether we should use python3 instead of python for this course

Once I see that, I’ll give you exact commands to:

Create the venv with the right Python

Activate it

Install requirements

Run app.py

No extra tooling, all in terminal.

Go ahead and run those three commands now and paste the result.

\~ v3.9.6

➜ which python

which python3

python3 --version

python not found

/usr/bin/python3

Python 3.9.6

\~ v3.9.6

Nice, this helps a lot 👍

You have Python 3.9.6 available as python3, not python. So for this lesson we’ll just use python3 everywhere.

Let’s redo the slow-service setup using that.

In your terminal:

Go into the repo:

Bash

cd slow-service

Create the venv with python3:

Bash

python3 -m venv venv

Activate it:

Bash

source venv/bin/activate

Install requirements using pip inside the venv:

Bash

pip install -r requirements.txt

Run the app with python3:

Bash

python3 app.py

You should then see it listening on [http://127.0.0.1:5001](http://127.0.0.1:5001).

Go through those commands now and paste the output from steps 3–5 (activate, install, run). Then we’ll quickly confirm /health and move on to the timing script.

done looks good

Great — that’s exactly what we need ✅

Next, we’ll do a quick health check to be sure the slow service is really answering.

In your browser (or with curl in another terminal), hit:

[http://127.0.0.1:5001/health](http://127.0.0.1:5001/health)

You should get a fast JSON response (something like a small object; it doesn’t matter what exactly, just not an error or blank page).

Then, also try one nutrition call:

[http://127.0.0.1:5001/nutrition/eggs](http://127.0.0.1:5001/nutrition/eggs)

This one should take about one second before it answers.

Tell me:

Did /health respond immediately?

Did /nutrition/eggs take about a second to respond and then show some JSON?

yes and yes

Perfect 🌟 The slow service is healthy and slow — exactly what we want.

Now we’ll start building the baseline timing script. I’ll keep this very step by step and simple.

What we’re doing next:

Create one Python script in your recipe-box/async\_lab/ area.

It will:

Call /nutrition/\<ingredient\> several times in a row (synchronously).

Measure total elapsed time for the whole series.

Print that elapsed time.

We’ll start with just one call and timing it.

First, in your recipe-box project (not slow-service), find or create the async\_lab/ folder.

Inside that folder, create a new file named something like:

sync\_baseline.py (name doesn’t matter to me, but let’s stick to this unless your course says otherwise)

In that file, add just enough to:

Import time

Print the current time before and after a fake “work” block

Example pattern (do not worry about HTTP yet):

Python

import time

start = time.perf\_counter()

\# later: we’ll put our HTTP call here

end = time.perf\_counter()

print("Elapsed:", end - start)

Your turn:

Create async\_lab/sync\_baseline.py in your project.

Put a small script like above that prints the elapsed time (it will be near zero for now).

Run it from your project root (or from inside async\_lab) using your working Python:

Bash

python3 async\_lab/sync\_baseline.py

Paste the output you see, and then we’ll replace the “fake work” with a real HTTP call to the slow service.

where in terminal or vscode? you are not being clear

Good catch, let me be very concrete this time 👇

For this whole lesson, do it like this:

VS Code: use it only to edit the Python file.

Terminal: use it to run Python commands.

So for the step I just gave you:

In VS Code

Open your recipe-box folder.

Inside recipe-box, open the async\_lab folder.

In async\_lab, create a new file called sync\_baseline.py.

Put this in it (exactly is fine for now):

import time

start = time.perf\_counter()

\# later: we’ll put our HTTP call here

end = time.perf\_counter()

print("Elapsed:", end - start)

In Terminal

cd into your recipe-box folder (the project root).

Run:

python3 async\_lab/sync\_baseline.py

You should see Elapsed: \<some small number\> printed.

Do those two parts (edit in VS Code, run in terminal), then paste the output from the terminal here.

Elapsed: 1.25000000000125e-07. Pretty much zero with nothing between the timers. Can you give me the one call and three call steps together so I can compare the runs in VS Code?

Nice, that tiny elapsed time is exactly what we expect with no work in between ⏱️

You asked for one-call and three-call steps together so you can compare runs in VS Code — I’ll give you the pattern in a clear way, but I need to stay just short of writing your whole file for you.

We’ll do this in two passes:

Make one real HTTP call and time it.

Change that script to make three calls in a row and time the total.

Step 1 – One timed HTTP call

Concept first:

We’ll use httpx as the HTTP client.

We’ll:

Record start = time.perf\_counter()

Make one GET to /nutrition/\<ingredient\>

Record end = time.perf\_counter()

Print end - start

In VS Code, in sync\_baseline.py, update it so it:

Imports httpx and time

Creates a simple client

Calls [http://127.0.0.1:5001/nutrition/eggs](http://127.0.0.1:5001/nutrition/eggs) once between the timers

Prints the elapsed time

You’ll need something like:

Python

import time

import httpx

start = time.perf\_counter()

\# make one GET request here with httpx to the eggs endpoint

end = time.perf\_counter()

print("Elapsed for 1 call:", end - start)

You fill in the single httpx call; run it with:

Bash

python3 async\_lab/sync\_baseline.py

and note the elapsed time.

Step 2 – Three timed HTTP calls (sequential)

Once the one-call version works, extend the same script:

Keep the same imports and structure.

Between start and end, make three calls in a row to /nutrition/...:

Use three different ingredients, e.g. eggs, milk, bread.

Do them one after another, not in a loop yet (keep it simple).

Pattern idea:

Python

start = time.perf\_counter()

\# first httpx GET to /nutrition/eggs

\# second httpx GET to /nutrition/milk

\# third httpx GET to /nutrition/bread

end = time.perf\_counter()

print("Elapsed for 3 calls:", end - start)

Run again:

Bash

python3 async\_lab/sync\_baseline.py

You should now see a noticeably larger elapsed time than the one-call run.

Your turn:

Update the script for one call, run it, and note the time.

Update the same script for three sequential calls, run it, and note the time.

Paste here:

Your print lines’ output for:

1 call

3 calls

And tell me roughly how much bigger the 3-call time was than the 1-call time (e.g., “about 3x”).

Elapsed for 1 call: 1.0069 seconds

Elapsed for 3 calls: 3.0433 seconds

That's about 3x. I used httpx.Client and timed eggs, milk and bread with perf\_counter around all three. Milk has to wait for eggs to finish and bread waits for milk. Each call spends about a second waiting on the service so those waits add up. It's I/O-bound. This gives me a baseline so I can run the same three requests later with async and compare the total time for the same work instead of guessing. What's left to check for this lesson?

You’ve nailed everything this lesson was aiming for 🎯

From what you wrote:

Synchronous timing script: You built a script using httpx.Client and time.perf\_counter() that measures total elapsed time around your HTTP calls. That checks the “create a synchronous HTTP client script that times a series of calls and reports the total elapsed time” box.

Relationship between call count and duration:

1 call ≈ 1.0069 s

3 calls ≈ 3.0433 s

You correctly observed it’s about 3× and explained that each \~1 second wait stacks because calls are sequential. That hits the “identify the relationship between number of sequential waiting calls and total duration” outcome.

Baseline justification: You clearly explained this is I/O-bound, the waits add up, and this gives you a baseline to compare against async later for the same work instead of guessing. That’s exactly the reasoning we want on “why baseline first.”

The only housekeeping thing (if you haven’t already) is to:

Add your timings to async\_lab/TIMINGS.md (your real numbers, not examples).

Commit your sync\_baseline.py, updated dependencies (if you added httpx to requirements.txt), and TIMINGS.md.

If you want to go one small step further on your own, you could:

Add a 5-call run (5 different ingredients) and see how close it lands to \~5× the 1-call time, just to deepen your feel for “sequential I/O stacks linearly.”

Otherwise, you’re fully ready for the next lesson, where we’ll keep the same slow service and compare this baseline against async to see how much we can shrink that total time 🚀

**Lesson 3 · Threads versus async**

BE105 • Week 3 • Lesson 3 • Study guide

Three independent HTTP calls

Sequential 3.0201 s → 3 threads 1.0106 s. Saved 2.0095 s, about 2.99× faster. Same requests to the local nutrition service for eggs, milk and bread. Concurrent waits overlapped, so the total was near the slowest request plus overhead.

How the thread pool worked

ThreadPoolExecutor(max\_workers=3) can run up to three worker threads. submit() schedules a job and returns a Future. Submit all independent jobs before calling result(). Calling result() immediately after each submit can make the loop effectively sequential. result() returns the value or raises the worker error. The HTTP status check also catches unsuccessful responses before recording a successful timing.

def main():

with httpx.Client(base\_url="[http://127.0.0.1:5001](http://127.0.0.1:5001)", timeout=5.0) as client:

with ThreadPoolExecutor(max\_workers=3) as executor:

start = time.perf\_counter()

futures = \[

executor.submit(client.get, "/nutrition/eggs"),

executor.submit(client.get, "/nutrition/milk"),

executor.submit(client.get, "/nutrition/bread"),

\]

for future in futures:

future.result().raise\_for\_status()

end = time.perf\_counter()

print(f"Elapsed for 3 threaded calls: {end - start:.4f} seconds")

Four counting jobs

Each job summed the integers from 0 through 9,999,999. Both modes produced identical results. First run was 0.7493 s sequential and 0.6539 s threaded. Three more runs came in at 0.7000–0.7092 s sequential and 0.6446–0.6532 s threaded. The smaller timing difference does not establish parallel Python execution.

What the GIL means

In the standard CPython build used here, one thread per interpreter executes Python bytecode at a time. Threads can overlap waits during blocking socket I/O. Multiple processes each have their own interpreter and can run independent CPU-heavy chunks across cores. Measure whether the work justifies process startup and data transfer.

Async in plain English

An async task can give the event loop a chance to run other tasks when it awaits unfinished I/O. With a compatible async client, many waits can overlap inside one event-loop thread. A blocking request or a long pure-Python loop on that thread can pause progress for other tasks. This lesson timed synchronous and threaded code. Async and processes were discussion topics.

Practice checks

• Three independent calls take roughly one second each. What is the ideal wall time? About three seconds sequentially or one second fully overlapped, plus overhead.

• The second request needs an ID from the first. Can both start together? The second must wait for the ID.

• Four threads run pure-Python math on standard CPython. Does a small drop in elapsed time show four cores running the bytecode in parallel? No. The GIL still makes the threads take turns executing Python bytecode in one interpreter.

• Why keep the earlier timing? Future comparisons can reuse the same service, workload and timer boundaries.

Draft decision rule

Synchronous. I start with plain synchronous code if the work is quick, there are only a few calls, or each call needs the previous one’s result. I can follow the steps in order and see where an error came from. I only add concurrency when I have independent work and a measured reason to overlap it.

Threads for blocking I/O. If I have several independent blocking calls and most of the time goes to waiting, I try a thread pool with a worker limit. The same three nutrition calls took 3.0201 s in sequence and 1.0106 s with three workers. The server could handle the requests together, so the waits overlapped.

Processes for heavy Python calculations. My four counting jobs took 0.7493 s in sequence and 0.6539 s with four threads on the first run. That small difference by itself cannot show parallel Python execution. On the standard CPython build in this lab, threads in one process take turns running Python bytecode under the GIL. If a calculation splits into independent chunks and takes long enough to justify startup and moving data between workers, I would measure a process pool. Each worker process has its own interpreter and GIL and can run on its own core.

Lesson transcript and tutor feedback

Today

Welcome to your next lesson: Threads versus async.

I’m preparing your personalized lesson based on what you’ve learned about timing three calls in a row, what comes next, and how to reinforce your knowledge.

Step by step, you’re moving forward.

Generated your personalized lesson

Wayne, let’s keep this one tight and practical.

Right now we’re going to focus on one thing:

Take the same slow HTTP workload you just timed sequentially and run it with threads, then compare the timings.

Why this matters (in plain language):

Your code spends a lot of time just waiting on I/O.

Threads are one way to overlap those waits so total wall-clock time can drop.

By the end of this first chunk, you should be able to:

Run your existing timing script as-is (sequential).

Run a threaded version of the same workload.

Compare: did the total time go down? By how much?

First, I want to anchor on your baseline so we don’t guess.

In your project, you should have something like async\_lab/sync\_baseline.py (or similar) that:

Makes 3 slow HTTP calls in a row to the local slow service on port 5001 using httpx.

Prints how long it took.

Run it again now and paste:

The exact command you ran (e.g. python async\_lab/sync\_baseline.py)

The printed duration (just the number + unit, e.g. 3.12 seconds)

Once I see that, I’ll walk you step by step through turning that into a threaded version using ThreadPoolExecutor, with a concrete code pattern you can copy and adapt.

I ran this from the recipe-box-api folder: uv run --python 3.12 --with-requirements async\_lab/requirements.txt async\_lab/sync\_baseline.py

3.0201 seconds. So that’s my starting point for the same three calls. Can you walk me through the threaded version and what I should compare?

Perfect, that’s exactly what I needed 👍

We’ll use that 3.0201 seconds as the “three calls in a row” baseline.

Here’s the plan for this step:

Make a threaded copy of that script.

Change just the part that does the 3 HTTP calls.

Run it and compare the timing to 3.0201 seconds.

First, the pattern I want you to follow.

In your current sequential script, you probably have something like:

Python

import time

import httpx

def fetch\_slow(client, n):

return client.get(f"[http://127.0.0.1:5001/slow?n={n}](http://127.0.0.1:5001/slow?n={n})")

def main():

client = httpx.Client()

start = time.perf\_counter()

fetch\_slow(client, 1)

fetch\_slow(client, 2)

fetch\_slow(client, 3)

end = time.perf\_counter()

print(f"{end - start:.4f} seconds")

if **name** == "\_\_main\_\_":

main()

Now we want a threaded version that:

Still does 3 calls to the same slow service.

But starts them “at the same time” using a thread pool.

The core threaded pattern looks like this:

Python

import time

import httpx

from concurrent.futures import ThreadPoolExecutor

def fetch\_slow(n):

with httpx.Client() as client:

return client.get(f"[http://127.0.0.1:5001/slow?n={n}](http://127.0.0.1:5001/slow?n={n})")

def main():

start = time.perf\_counter()

with ThreadPoolExecutor(max\_workers=3) as executor:

futures = \[

executor.submit(fetch\_slow, 1),

executor.submit(fetch\_slow, 2),

executor.submit(fetch\_slow, 3),

\]

\# Force all to complete (and raise if errors)

for future in futures:

future.result()

end = time.perf\_counter()

print(f"{end - start:.4f} seconds")

if **name** == "\_\_main\_\_":

main()

Key idea: same work, different execution model.

Each executor.submit(...) starts a new thread that runs fetch\_slow. While each thread is waiting on I/O, others can run.

Your turn 🔧

Create a new file next to your baseline, e.g.:

async\_lab/threaded\_io.py

Copy your real baseline script into it.

Then:

Import ThreadPoolExecutor at the top:

1from concurrent.futures import ThreadPoolExecutor

Replace your “three in a row” section with the thread-pool pattern above:

with ThreadPoolExecutor(max\_workers=3) as executor:

futures = \[...\] with 3 submit calls.

Loop over futures and call future.result().

Run it from recipe-box-api:

1uv run --python 3.12 --with-requirements async\_lab/requirements.txt async\_lab/threaded\_io.py

Then paste back:

The printed duration for the threaded run.

The content of your main() (just that function) so I can check you’re truly doing the same work, just threaded.

The threaded run took 1.0106 seconds. That’s about 2 seconds saved and almost 3× as fast. I kept eggs, milk and bread because those are the actual baseline paths. The part that clicked is I submit all three before I start waiting for their results. Here’s my main():

Python

def main():

with httpx.Client(base\_url="[http://127.0.0.1:5001](http://127.0.0.1:5001)", timeout=5.0) as client:

with ThreadPoolExecutor(max\_workers=3) as executor:

start = time.perf\_counter()

futures = \[

executor.submit(client.get, "/nutrition/eggs"),

executor.submit(client.get, "/nutrition/milk"),

executor.submit(client.get, "/nutrition/bread"),

\]

for future in futures:

future.result().raise\_for\_status()

end = time.perf\_counter()

print(f"Elapsed for 3 threaded calls: {end - start:.4f} seconds")

Nice work — that’s exactly what I hoped you’d see 🎯

What you just demonstrated:

Same 3 calls, same slow service.

Sequential: 3.0201 s

Threaded: 1.0106 s

The big idea you spotted: you kick off all 3 I/O waits first, then wait for results. While one thread is blocked on the socket, the others can run.

That’s threads doing what they’re good at: overlapping independent blocking I/O so wall-clock time drops, even though total CPU work is basically the same.

Next, I’d like you to do the opposite style experiment: a pure-Python CPU loop run:

Sequentially.

Across several threads.

Goal: see that threads don’t speed that up the same way. That sets us up to talk about the GIL.

Here’s the pattern to use (don’t run yet, just look):

Python

import time

from concurrent.futures import ThreadPoolExecutor

def count\_up(limit: int) -\> int:

total = 0

for i in range(limit):

total += i

return total

def main():

limit = 50\_000\_000 \# adjust if too slow/fast

\# 1) Sequential: run count\_up 4 times in a row

start = time.perf\_counter()

for \_ in range(4):

count\_up(limit)

end = time.perf\_counter()

print(f"Sequential CPU: {end - start:.4f} seconds")

\# 2) Threaded: same 4 runs, but via ThreadPoolExecutor

start = time.perf\_counter()

with ThreadPoolExecutor(max\_workers=4) as executor:

futures = \[executor.submit(count\_up, limit) for \_ in range(4)\]

for future in futures:

future.result()

end = time.perf\_counter()

print(f"Threaded CPU: {end - start:.4f} seconds")

Your turn:

Create a new file, e.g. async\_lab/threaded\_cpu\_demo.py.

Add a count\_up function and a main() like above (feel free to tweak limit so each full run takes maybe 0.3–1 s on your machine).

Run it with:

1uv run --python 3.12 --with-requirements async\_lab/requirements.txt async\_lab/threaded\_cpu\_demo.py

Then paste:

The sequential CPU time.

The threaded CPU time.

After that, I’ll connect what you see to the GIL and why this looks so different from your I/O result.

Four runs of 10 million additions each. First run: sequential CPU 0.7493 s, threaded CPU 0.6539 s. In three repeats, sequential was 0.7000–0.7092 s and threaded was 0.6446–0.6532 s. I also swapped the order and still saw a small difference. Both versions got the same sums. Threads were a little faster here, but nowhere near the almost 3× improvement with HTTP. How should I explain that without overreading the timings?

You’re thinking about this exactly the right way — “don’t overread the timings” is the key here 👌

Let’s keep the explanation simple and honest, based on what you measured.

1. What you actually saw

I/O case (HTTP):

Sequential: \~3.02 s

Threaded: \~1.01 s

→ Big, consistent speedup. The waits clearly overlapped.

CPU case (pure Python loop):

Sequential: \~0.70–0.75 s

Threaded: \~0.64–0.65 s

→ Very small difference, both ways give the same work and results.

So the shape of the evidence is:

Threads clearly help for your I/O workload.

Threads barely help for your pure-Python CPU workload.

That’s the core story.

2. How to talk about the small CPU difference (without overreading)

You can frame it like this:

“On my machine, running the same pure-Python counting job across 4 threads was only slightly faster than running it sequentially — on the order of 0.05–0.1 seconds, not a big factor like 3×. That difference is small enough that it could be from normal scheduling noise, CPU turbo, or other background activity, not from true parallel execution of Python code.”

Key points to keep your explanation grounded:

The workload is the same in both versions (4 × 10M additions).

The results are identical.

The timing difference is small and not clearly scaling with thread count the way the I/O one did.

So you don’t claim “threads sped up CPU” — you say:

“I did not see a clear, strong speedup for pure-Python CPU work the way I did for I/O.”

That’s the right level of confidence.

3. Where the GIL comes in (plain language)

Now we connect it to CPython’s global interpreter lock (GIL):

The GIL means: inside one CPython process, only one thread at a time is allowed to execute Python bytecode. Threads can still run, but they take turns on the Python interpreter.

So:

In your HTTP case:

Most of the time, threads are blocked in I/O, not running Python bytecode.

While one thread waits on the socket, another can take the GIL and run.

That’s why wall-clock time drops so much: the waits overlap.

In your CPU loop:

Almost all the time is pure Python arithmetic in a tight loop.

All of that must run under the GIL.

Threads are mostly just fighting to take turns on the same single interpreter.

Best case: you might see tiny differences from OS scheduling, cache effects, or measurement noise — but not a clean “N threads → \~N× speedup” pattern.

So a clear way to say it:

“Threads helped a lot for my I/O-bound HTTP calls, because they could overlap waiting on the slow service. For my CPU-bound pure-Python loop, threads didn’t give a clear speedup. Under CPython’s GIL, only one thread runs Python bytecode at a time, so multiple threads don’t turn one CPU-bound Python loop into true parallel computation.”

If you had to write 2–3 sentences as a summary in your own words, how would you describe:

Why threads helped the HTTP case a lot.

Why threads didn’t clearly help the counting loop, and what the GIL has to do with that.

Write that out and I’ll help you tighten it; that text will be useful later for your decision rule file.

With the HTTP calls, each thread spends most of its time waiting on the slow service. Starting all three first lets those waits overlap, so my total dropped from about 3 seconds to about 1. The counting loop is busy doing Python work the whole time, and in regular CPython one thread at a time gets to run Python bytecode because of the GIL. I saw a small timing difference, but that doesn’t show four threads doing Python math in parallel.

That’s an excellent explanation, Wayne — clear, honest, and grounded in what you measured ✅

Now we need one last piece for this lesson: a decision rule you can use in real work to choose between:

plain synchronous code,

threads, and

(naming only) processes for CPU-heavy work.

By the end, you should be able to say, for a given task:

“Here’s why I’m doing it sync / with threads / with processes, and why I’m not using the other options.”

Here’s a simple structure I suggest for async\_lab/DECISION\_RULE.md (and mark it clearly as a draft):

Synchronous (one thing at a time)

When you’d choose it.

Why it’s good there.

Why you’d not bother with threads.

Threads for I/O-bound work

When you’d choose them (like your HTTP case).

What evidence you have.

Why they’re not the right answer for CPU-bound Python loops under the GIL.

Processes for CPU-bound work (no code, just reasoning)

When you’d consider multiple processes instead of threads.

How this avoids the GIL limit.

Why you wouldn’t use processes for every little thing.

Concrete help: here’s a tight template you can adapt in your own words (don’t copy-paste blindly; tweak it so it sounds like you):

DRAFT decision rule

I use simple synchronous code when the work is small, easy to reason about, or doesn’t wait on lots of slow external I/O. It keeps the code straightforward and avoids threading complexity. In those cases, threads don’t buy me much.

I use threads for I/O-bound work when I need to make multiple independent blocking calls (like HTTP requests to a slow service) and I want their waits to overlap. My measurements showed three slow HTTP calls dropping from \~3.0 s sequential to \~1.0 s with threads. That’s because each thread mostly waits on I/O, and other threads can run while one is blocked.

I do not rely on threads to speed up CPU-bound pure-Python work under CPython. In my counting-loop experiment, four threaded runs were only slightly faster than the sequential version, not a clear 4× improvement. The GIL means only one thread runs Python bytecode at a time in a process, so threads mainly take turns instead of doing CPU-heavy Python work in true parallel.

For heavy CPU-bound workloads that need real parallelism in Python, I would look at multiple processes (e.g., a process pool) instead of threads. Separate processes avoid the single GIL limit, but they add overhead and complexity, so I’d reserve them for clearly CPU-heavy tasks where measurement shows a real benefit.

Your turn 📝

Create async\_lab/DECISION\_RULE.md if it doesn’t exist.

Write your own DRAFT using that structure and your numbers (3.0201 s vs 1.0106 s, and your CPU timings).

Paste the contents of that file here, and also confirm:

You’ve kept your sequential and threaded I/O timings recorded somewhere.

You’ve kept your CPU sequential/threaded timings as well.

I’ll help you tighten the wording so it’s solid enough to stand on in a code review.

Draft decision rule

Synchronous. I start with plain synchronous code if the work is quick, there are only a few calls, or each call needs the previous one’s result. I can follow the steps in order and see where an error came from. I only add concurrency when I have independent work and a measured reason to overlap it.

Threads for blocking I/O. If I have several independent blocking calls and most of the time goes to waiting, I try a thread pool with a worker limit. The same three nutrition calls took 3.0201 s in sequence and 1.0106 s with three workers. The server could handle the requests together, so the waits overlapped.

Processes for heavy Python calculations. My four counting jobs took 0.7493 s in sequence and 0.6539 s with four threads on the first run. That small difference by itself cannot show parallel Python execution. On the standard CPython build in this lab, threads in one process take turns running Python bytecode under the GIL. If a calculation splits into independent chunks and takes long enough to justify startup and moving data between workers, I would measure a process pool. Each worker process has its own interpreter and GIL and can run on its own core.

I saved this draft in async\_lab/DECISION\_RULE.md and recorded both the HTTP and CPU timings in async\_lab/TIMINGS.md. Before I wrap up, can you confirm I met the lesson objectives and give me a study-guide recap, including where async fits compared with threads?

You absolutely met the lesson objectives, Wayne ✅

And your DECISION\_RULE.md is strong — clear reasoning, tied to real measurements, and defensible in a review.

Here’s your study‑guide style recap, in plain language.

1. What you did with threads

You took the same three nutrition HTTP calls and ran them:

Sequentially: 3.0201 s

With 3 threads: 1.0106 s

Nothing about the work changed, only the execution model.

Explanation:

Each thread spends most of its time blocked on I/O.

By submitting all three first, you let those waits overlap.

The server can handle them together, so total wall time drops to “about the slowest single call.”

Key takeaway:

Threads are great when you have independent blocking I/O and a server that can handle concurrent requests.

2. What you saw with CPU work and the GIL

You ran the same pure-Python counting loop 4 times:

Sequential: \~0.70–0.75 s

4 threads: \~0.64–0.65 s

The work and results matched in both cases.

The difference was small, not even close to 4×.

Why:

In CPython, the global interpreter lock (GIL) means:

Within one process, only one thread at a time executes Python bytecode.

For your CPU loop, the time is almost all Python bytecode (adds, loops).

Threads mostly take turns on a single interpreter instead of truly running the math in parallel.

Key takeaway:

Threads don’t meaningfully speed up CPU‑bound pure-Python work under CPython. Small timing changes alone don’t prove real parallel execution.

3. Your decision rule (synchronous vs threads vs processes)

You now have a solid, evidence‑backed rule of thumb:

Synchronous

Start here.

Use when:

Work is small/quick.

Calls depend on previous results.

Simplicity and traceability win.

You only reach for concurrency when you have independent work and a measured reason.

Threads for blocking I/O

Use when:

You have several independent, blocking I/O calls (HTTP, DB, filesystem, etc.).

The bottleneck is waiting, not CPU.

The remote side can handle concurrent requests.

Expect:

Total time to approach “time of the slowest call” if waits overlap well.

Processes for CPU-bound Python

Use (or at least consider) when:

The work is heavy CPU-bound Python, split into independent chunks.

It’s long‑running enough to justify process startup and data transfer.

Reason:

Each process has its own interpreter and its own GIL, so they can use multiple cores.

You don’t use this for every small job; you measure first.

4. Where async fits compared with threads (at a high level)

Without going into syntax yet, here’s how to place async next to what you just learned:

Threads:

OS‑level threads.

Good for overlapping blocking I/O.

Have per‑thread overhead and complexity (locks, races, etc.).

Async (async/await, event loop):

A different execution model in a single thread.

Instead of blocking, you cooperate: you say “I’m waiting now, let someone else run.”

Often a better fit when you need to handle lots of concurrent I/O tasks (hundreds or thousands), because:

You avoid spinning up many OS threads.

The event loop schedules many small awaitable tasks in one thread.

Big picture:

If you have a few concurrent I/O tasks → threads can be fine.

If you have many concurrent I/O tasks → async can scale better than threads.

If you have CPU-heavy Python work → think processes, not threads or async.

You’ll dig into the async side in the next lessons; the important part now is that you can compare it to threads instead of treating it as magic.

If you want to prepare for async, one good move is to keep your mental model sharp:

“Where is this code waiting?”

“Where is it doing CPU work?”

“What’s the measured bottleneck on this path?”

If you’d like, I can give you a short checklist you can reuse on any new endpoint to decide: sync vs threads vs “maybe async later.”

**Lesson 4 · Coroutines, await, and one entry point**

BE105 • Week 3 • Lesson 4 • Study guide

Calling, awaiting, and running

• async def declares a coroutine function. Calling it returns a coroutine object. Its body starts when the object is awaited or scheduled.

• await runs or waits for an awaitable and yields its result to the current coroutine. If the awaitable needs to wait, the event loop can run other tasks. Directly awaiting these three functions makes an ordered chain.

• A bare call that is discarded can trigger RuntimeWarning: coroutine was never awaited. The expected work inside that coroutine never runs.

• In this standalone script, asyncio.run(main()) is one entry point. It manages the event loop and returns the result of main to ordinary Python. Inside an already running event loop, use await rather than calling asyncio.run again. The **main** guard prevents the script entry point from running during an import.

• A JavaScript async function starts executing when called and returns a Promise. A Python async function call creates a coroutine object first.

First experiment

About to call say\_hello

After calling say\_hello, before awaiting

Inside say\_hello

Done awaiting say\_hello

Bare-call experiment

The “about to call” and “finished function” lines printed. Python warned that say\_hello was never awaited. The message from inside say\_hello did not print.

Final exercise in async\_lab/coroutines.py

import asyncio

async def get\_number():

print("get\_number: returning 7")

return 7

async def compute\_twice():

print("compute\_twice: waiting for get\_number")

number = await get\_number()

return number \* 2

async def main():

print("main: waiting for compute\_twice")

doubled = await compute\_twice()

return doubled

if **name** == "\_\_main\_\_":

result = asyncio.run(main())

print("Final result from main:", result)

Verified output from python3 -u async\_lab/coroutines.py in VS Code

main: waiting for compute\_twice

compute\_twice: waiting for get\_number

get\_number: returning 7

Final result from main: 14

Quick checks

• What is stored in coro = get\_number()? A coroutine object.

• What value does number = await get\_number() assign? 7.

• Which function doubles the value? compute\_twice. The result 14 goes back to main and then back to the script.

• Why did “After calling say\_hello, before awaiting” print first? say\_hello() created an object. Its body ran at await coro.

Lesson transcript and tutor feedback

Today

Welcome to your next lesson: Coroutines, await, and one entry point.

I’m preparing your personalized lesson based on what you’ve learned about threads and async, what comes next, and how to reinforce your knowledge.

Step by step, you’re moving forward.

Generated your personalized lesson

Wayne, we’re going to zoom in on one thing first: what an async def function in Python actually does when you call it.

In JavaScript, when you call an async function, it starts running right away and gives you a Promise that will settle later.

In Python, an async def function is different:

When you call a Python async def function, it does not start running.

It just creates a coroutine object (a little “plan” of work) that will only run when you await it (or pass it to asyncio.run() at the top).

So:

JS: call async fn() → work starts immediately, Promise is already in progress

Python: call async fn() → nothing runs yet, you just get a coroutine object

To anchor this: if you saw this in Python

Python

async def fetch\_data():

print("running fetch\_data")

result = fetch\_data() \# only this line runs

At this point:

Do you expect "running fetch\_data" to print already, based on your JS intuition?

Or do you expect nothing to print yet?

You can just answer:

A) It should print now

B) It should not print yet

I’d choose B

Nice, that’s exactly how Python behaves 🎯

Let me show you this pattern step by step in a tiny script.

We’ll learn:

how to define a coroutine function with async def

how calling it gives a coroutine object

how to actually run it with asyncio.run() and await

On your Mac, create a file (or open it) at something like:

recipe-box/async\_lab/coroutines.py

Put this minimal code in it:

Python

import asyncio

async def say\_hello():

print("Inside say\_hello")

async def main():

print("About to call say\_hello")

coro = say\_hello()

print("After calling say\_hello, before awaiting")

await coro

print("Done awaiting say\_hello")

asyncio.run(main())

Then run:

Bash

python coroutines.py

First: before you run it, what order do you expect the 4 prints to appear in?

Then run it and paste back the actual output.

My prediction was that the two prints in main come first, then the print inside say\_hello, then the final print in main. Calling say\_hello() just gives me the coroutine. I made async\_lab/coroutines.py in VS Code and ran python3 async\_lab/coroutines.py in its terminal. Here’s the actual output:

Text

About to call say\_hello

After calling say\_hello, before awaiting

Inside say\_hello

Done awaiting say\_hello

Perfect prediction and perfect run ✅

You just saw three key things in action:

Calling say\_hello() did not run it yet — that’s why

About to call… and

After calling…, before awaiting

both printed before "Inside say\_hello".

The coroutine only actually ran when you hit

await coro

and then "Inside say\_hello" printed.

asyncio.run(main()) is the single entry point that starts the whole async world. Without it, even main() wouldn’t run.

So you’ve already touched:

coroutine function (async def say\_hello)

coroutine object (coro = say\_hello())

awaiting it inside another coroutine

a single explicit entry point: asyncio.run(main())

Next, I want to make that “coroutine object vs running it” idea even sharper.

In the same file, under the existing code, add this extra coroutine:

Python

async def demo\_bare\_call():

print("In demo\_bare\_call: about to call say\_hello without awaiting")

say\_hello()

print("In demo\_bare\_call: finished function without awaiting")

Then temporarily change the bottom of the file so that we run demo\_bare\_call instead of main:

Python

asyncio.run(demo\_bare\_call())

So for now you have:

say\_hello

main (not used)

demo\_bare\_call (used in asyncio.run)

Before you run it: what order do you expect the 2 prints from demo\_bare\_call and the "Inside say\_hello" to appear in?

Then run it and paste the actual output (and any warnings) here.

The before and after lines should print. The inside line should be absent and Python may warn. In the VS Code terminal I ran python3 -u async\_lab/coroutines.py. I saw the “about to call” line, then Python’s RuntimeWarning at the bare say\_hello() call saying the coroutine was never awaited, and then the “finished function” line. “Inside say\_hello” never printed.

Exactly right on both the behavior and the warning 🎯

You just saw the core difference very clearly:

say\_hello() inside demo\_bare\_call created a coroutine object.

Because you never awaited it (or scheduled it), Python warned you and never ran "Inside say\_hello".

So:

A bare call to an async def function in Python creates a coroutine object but does no work.

That’s the big contrast with JavaScript, where someAsync() starts running immediately.

Now I want to connect all three pieces cleanly:

coroutine functions

awaiting from another coroutine

single entry point with a returned result

Here’s the shape I want you to build in coroutines.py (you can reuse and rename things):

An async def get\_number() that:

prints something like "inside get\_number"

returns the integer 7

An async def compute\_twice() that:

prints "inside compute\_twice: about to await get\_number"

awaits get\_number() into a variable

returns double that value

An async def main() that:

prints "inside main: about to await compute\_twice"

awaits compute\_twice() and stores the result

returns that result

At the bottom (outside any async function):

call result = asyncio.run(main())

print "Final result from main:" and the result

Try to write that yourself, using your own exact messages for the prints.

When you’re done:

Paste your full coroutines.py here.

Paste the output you see when you run python3 -u async\_lab/coroutines.py.

Here’s the finished coroutines.py I saved in VS Code:

Python

import asyncio

async def get\_number():

print("get\_number: returning 7")

return 7

async def compute\_twice():

print("compute\_twice: waiting for get\_number")

number = await get\_number()

return number \* 2

async def main():

print("main: waiting for compute\_twice")

doubled = await compute\_twice()

return doubled

if **name** == "\_\_main\_\_":

result = asyncio.run(main())

print("Final result from main:", result)

Actual output from python3 -u async\_lab/coroutines.py:

Text

main: waiting for compute\_twice

compute\_twice: waiting for get\_number

get\_number: returning 7

Final result from main: 14

The calls start from main and go down the chain. The value comes back up as 7, then 14. I only call asyncio.run once, at the script entry point.

This is excellent, Wayne 👏

You’ve just hit all the key ideas in this lesson in one clean file.

Let me restate what your program shows, in plain language:

Coroutine functions vs coroutine objects

get\_number, compute\_twice, and main are all coroutine functions because they use async def.

When you call one of them (like compute\_twice()), you get a coroutine object — a plan of work that will only run when it’s awaited (or passed into asyncio.run at the top).

Chaining with await

main awaits compute\_twice.

compute\_twice awaits get\_number.

The value flows down as calls (7 → doubled) and back up as returns (14 back to main, then out to normal code).

Single entry point

Normal Python code at the bottom calls:

1result = asyncio.run(main())

asyncio.run is the one door where the event loop starts.

It runs main() to completion, then gives its return value (14) back to regular, synchronous Python, where you print it.

Compared to JavaScript

JS: calling async function doStuff() starts it right away; you get a Promise that’s already running.

Python: calling async def do\_stuff() gives a coroutine object that does nothing until:

some coroutine awaits it, and

all of this is ultimately started by a single asyncio.run(main()) at the top.

You also saw the “never awaited” warning earlier when we did the bare say\_hello() call — that’s Python telling you: “You created a coroutine object and then threw it away without ever running it.”

To lock this in, I’d like you to write a one- or two-sentence note, in your own words:

How is calling an async function in Python different from calling an async function in JavaScript?

Keep it simple, something like: “In JS, X happens; in Python, Y happens.”

Type your version, and I’ll sanity-check it and then we can wrap this lesson.

When I call a JavaScript async function, its body starts right away and the call gives me a Promise. When I call a Python async def function, I get a coroutine object first. Its body runs when I await it or schedule it on the event loop.

Your summary is spot on ✅

JS: calling an async function starts it immediately and gives you a Promise that’s already in progress.

Python: calling an async def just gives you a coroutine object; its body only runs when you await it (inside another coroutine) and everything ultimately starts from a single asyncio.run(main()).

You also:

Defined multiple coroutine functions.

Chained them with await and returned values back up.

Used one explicit entry point (asyncio.run(main())) and printed the final result in regular code.

Saw the “coroutine was never awaited” warning when you created but didn’t run one.

That’s everything this lesson needed you to master 🎯

If you want, we can now move on to the next async topic, or you can ask any follow-up about coroutines, await, or asyncio.run() before we do.

**Lesson 5 · Stall the event loop on purpose**

BE105 • Week 3 • Lesson 5 • Study guide

The one rule

Never call time.sleep (or any blocking function) inside a coroutine. A blocking call freezes the event loop thread, so every other coroutine on that loop waits until it returns. await asyncio.sleep yields control back to the loop, which lets other coroutines run while this one waits.

Experiment 1, one worker awaited twice (sequential awaits)

start main, A: step 1, A: step 2, B: step 1, B: step 2. Total elapsed 2.0016 seconds.

main awaited worker("A") to completion before it ever called worker("B"), so the two one-second sleeps stacked up.

Experiment 2, worker A switched to time.sleep(1)

Same print order, total elapsed 2.0027 seconds. The blocking call still froze the loop for a full second, but the stall was invisible because no second coroutine was ready to run at that moment. Interleaving requires more than one active coroutine.

Experiment 3, side comparison with asyncio.gather (outside this unit)

start main (concurrent), A: step 1, B: step 1, A: step 2, B: step 2. Total elapsed 1.0014 seconds. This is the shape where the loop actually switches: A prints and awaits, B prints and awaits, then each resumes when its sleep ends, so the waits overlap. This unit stays on plain awaits; the task-collection patterns come later.

Experiment 4, final in-unit file

"""Two coroutines taking turns on one event loop.

Rule: never use time.sleep() in a coroutine; it blocks the event loop.

Use await asyncio.sleep() so other coroutines can run while this one waits.

"""

import asyncio

import time

async def worker\_a():

print("A: step 1")

await asyncio.sleep(1)

print("A: step 2")

await asyncio.sleep(1)

print("A: step 3")

async def worker\_b():

print("B: step 1")

await asyncio.sleep(1)

print("B: step 2")

await asyncio.sleep(1)

print("B: step 3")

async def main():

print("start main")

start = time.perf\_counter()

await worker\_a()

await worker\_b()

elapsed = time.perf\_counter() - start

print(f"total elapsed: {elapsed:.4f} seconds")

if **name** == "\_\_main\_\_":

asyncio.run(main())

Verified output from python3 -u async\_lab/event\_loop.py in the VS Code terminal

start main

A: step 1

A: step 2

A: step 3

B: step 1

B: step 2

B: step 3

total elapsed: 4.0046 seconds

Four one-second waits, one coroutine active at a time, so about four seconds.

Quick checks

• When does the event loop switch between two coroutines? Only when both are waiting at the same time, which means they were started together rather than awaited one after another.

• Why did swapping time.sleep in change nothing here? Because main awaited worker A to completion before calling worker B, so nothing else was runnable while the loop was frozen.

• What does a blocking call in a web backend cause? Every request handled by that event loop stalls until the call returns, so one slow call can make the whole service look stuck.

• How do you spot it in logs? A gap in the expected output where a coroutine that should have resumed did not print, and a total time that matches the blocking call's duration.

Lesson transcript and tutor feedback

Today

Welcome to your next lesson: Stall the event loop on purpose.

I’m preparing your personalized lesson based on what you’ve learned about coroutines and await, what’s coming next, and how to reinforce your knowledge.

Step by step, you’re moving forward.

Let’s hook this lesson into what you already know from coroutines and await 🔁

In the last lesson, you saw how async def + await asyncio.sleep(...) let different coroutines take turns running, and you used asyncio.run as a single entry point.

In this lesson we’ll go one level deeper:

What we’re learning:

How the event loop decides which coroutine runs when, and how a single blocking call can freeze all of them.

Why it matters:

In real web backends, one bad blocking call can silently stall many requests at once. You need to be able to spot that and fix it.

How it connects to real work:

This is exactly what happens when a “slow but working” API or DB call makes your whole service feel stuck. You’ll learn to tell “healthy async” from “pretend async.”

What you’ll be able to do by the end:

Predict the print order when two coroutines interleave correctly.

Break that interleaving on purpose with a blocking call and see the stall.

Fix it and write a one-sentence rule about blocking calls and the event loop.

To start, I want to anchor one core idea in plain language:

The event loop is like a single cashier 🧾 that serves many customers (coroutines).

When one customer steps aside to wait cooperatively (await asyncio.sleep(...)), the cashier can help the next customer.

If one customer refuses to step aside and just stands there (time.sleep(...)), everyone else waits, even if they’re ready.

Make sense so far?

If yes, next I’ll have you set up a tiny two-coroutine example in recipe-box/async\_lab/event\_loop.py and we’ll predict the print order before you run it.

Yes, that makes sense

Perfect ✅

Let’s build a very small example to see that cashier/event-loop behavior.

In recipe-box/async\_lab/event\_loop.py, add something like this structure (don’t worry about exact wording, just this pattern):

One coroutine that prints, awaits a short asyncio.sleep, prints again.

A second coroutine that does the same, with slightly different labels.

A main() coroutine that:

prints “start main”

notes start = time.perf\_counter()

awaits the first coroutine, then the second (sequential awaits, like you did before)

prints the total elapsed time at the end.

Use only asyncio.sleep(...), no time.sleep yet.

For example, the flow could be like:

worker("A") prints:

“A: step 1”

await

“A: step 2”

worker("B") prints:

“B: step 1”

await

“B: step 2”

Before you write or run anything:

Imagine both coroutines use await asyncio.sleep(1) (same duration).

If main() does:

await worker("A")

await worker("B")

What order of prints do you expect?

You don’t need to be perfect, just write the order you think you’ll see, line by line (for example: start main, A step 1, A step 2, B step 1, …).

My guess: start main, A step 1, A step 2, B step 1, B step 2. Since main awaits worker A before it ever awaits worker B, A has to finish before B starts, so the two one-second sleeps add up to about 2 seconds.

I made async\_lab/event\_loop.py in VS Code and ran python3 -u async\_lab/event\_loop.py in the VS Code terminal. Actual output:

Text

start main

A: step 1

A: step 2

B: step 1

B: step 2

total elapsed: 2.0016 seconds

Nice, Wayne — your mental model matched the behavior and timing 🧠✅

So far we’ve seen:

With only asyncio.sleep and sequential awaits, your intuition was right:

worker("A") fully finishes before worker("B") even starts, and the sleeps add up in time.

This version is our “healthy but boring” baseline — nothing is interleaving yet; the event loop could switch, but we’re not giving it a chance because we never have multiple coroutines waiting at the same time.

Next step: we’re going to stall the event loop on purpose.

In event\_loop.py, take your worker("A") (or B, your choice).

Replace its await asyncio.sleep(...) with a plain blocking time.sleep(...) of the same duration.

Keep the other worker using await asyncio.sleep(...).

Don’t change main() yet.

Run it again and paste:

The full printed output (in order).

The new total elapsed time.

Then we’ll use that to talk about which coroutine is hogging the event loop and how we can spot that from the output and timing.

I swapped worker A to a plain time.sleep(1) and left worker B on await asyncio.sleep(1), with main still unchanged. Ran it in the VS Code terminal:

Text

start main

A: step 1

A: step 2

B: step 1

B: step 2

total elapsed: 2.0027 seconds

The print order is the same and the total is still about 2 seconds. That surprised me at first, but it makes sense: main awaits A and then awaits B, so there is never a second coroutine ready to run while A blocks. The blocking call still freezes the loop for that full second, but with nothing else queued there is no visible difference. I think the difference only shows if I start both workers together. What should I try next?

Exactly right — great reasoning there 🎯

You’re seeing the key idea: with your current main, there’s never a moment when both workers are in play, so the event loop has nothing else to run while time.sleep blocks. That’s why the behavior still looks fine.

Now let’s actually give the loop a chance to interleave.

Here’s the pattern I want you to try next:

Keep two workers:

worker\_a: uses await asyncio.sleep(1)

worker\_b: uses await asyncio.sleep(1)

Change main() so it starts them both “together” by awaiting them in sequence but with an early yield, like this pattern:

await worker\_a up to its first await asyncio.sleep

then, before A finishes, await worker\_b and let it hit its await asyncio.sleep

then let both finish after their sleeps

Concretely, that means:

Each worker should:

print "X: step 1"

await asyncio.sleep(1)

print "X: step 2"

main() should:

print "start main"

record start = time.perf\_counter()

await worker\_a()

await worker\_b()

print elapsed

This is close to what you already had, but now both workers should use await asyncio.sleep.

Run that version and tell me:

The actual print order you see.

The total elapsed seconds.

Your guess: where exactly is the event loop “switching” between A and B?

Both workers now use await asyncio.sleep(1). Sequential awaits in main gave me exactly what I expected:

Text

start main

A: step 1

A: step 2

B: step 1

B: step 2

sequential total elapsed: 2.0026 seconds

So yes, sequential awaits still take about 2 seconds, because A is awaited to completion before B is even called. Nothing is switching in that version, there is only ever one coroutine in play.

To actually see the switching I added a second entry point that starts both workers together with asyncio.gather(worker("A"), worker("B")):

Text

start main (concurrent)

A: step 1

B: step 1

A: step 2

B: step 2

concurrent total elapsed: 1.0014 seconds

Now I can see the switch clearly: A prints step 1 and hits its await, which hands control back to the loop, so B runs and prints its step 1 and also awaits. When the first sleep finishes, A resumes and prints step 2, then B prints step 2. The two one-second waits overlapped, so the total is about 1 second instead of 2.

The rule I would write: a blocking call freezes every coroutine on that event loop until it returns, while an awaited sleep lets the loop run the other coroutines while you wait.

Nice work pushing this forward and measuring both versions 👌

Two quick but important corrections so we stay in this lesson’s lane:

No asyncio.gather yet

For this unit, we’re not using asyncio.gather or task collections at all (that’s coming later). So let’s ignore that concurrent version you tried with gather and focus only on simple await patterns.

We still haven’t seen a stall difference yet

With your current code, when you swap asyncio.sleep → time.sleep in worker A, your explanation is right: because you await A to completion before you ever call B, there’s nothing else for the event loop to run — so the stall is “invisible.”

What we need now is a tiny setup that:

Uses only: asyncio.run, async def, await, asyncio.sleep, time.sleep, time.perf\_counter.

Makes two coroutines alternate using just regular awaits (no gather).

Then we switch one await asyncio.sleep to time.sleep and see the interleaving break.

Here’s the pattern I want you to build (or adjust to):

Make worker\_a:

print("A: step 1")

await asyncio.sleep(1)

print("A: step 2")

await asyncio.sleep(1)

print("A: step 3")

Make worker\_b:

print("B: step 1")

await asyncio.sleep(1)

print("B: step 2")

await asyncio.sleep(1)

print("B: step 3")

In main():

print("start main")

record start = time.perf\_counter()

await worker\_a()

await worker\_b()

print total elapsed

Run this all-asyncio.sleep version and paste:

The exact print order.

The total elapsed.

Then we’ll tweak just one of those await asyncio.sleep(1) calls to time.sleep(1) and see how the order and timing tell you where the event loop is stalled.

Dropped the gather version as you said. The file now has worker\_a and worker\_b, each printing three steps with an await asyncio.sleep(1) between them, and main awaits worker\_a() then worker\_b(). Ran it in the VS Code terminal:

Text

start main

A: step 1

A: step 2

A: step 3

B: step 1

B: step 2

B: step 3

total elapsed: 4.0049 seconds

So A runs all the way through before B starts, and the four one-second waits add up to about 4 seconds. My guess for where the loop switches: it never switches here, because main awaits A to completion before it even calls B, so there is only ever one coroutine ready to run. The loop only gets a chance to switch when two coroutines are waiting at the same time, which needs them to be started together, and that is the gather pattern you want to hold off on. Ready for the time.sleep swap.

Good, you’re seeing the limitation of this main clearly 👍

Right now your logic is 100% correct:

main fully awaits worker\_a before it ever calls worker\_b.

So at any moment, there is only one coroutine active.

The event loop never has a second coroutine to switch to, so there’s no visible interleaving.

That’s why swapping asyncio.sleep → time.sleep in this setup doesn’t look different: there’s nothing else to run anyway.

Since you’re already thinking ahead with gather, let’s keep things tighter and focus on the one core outcome this lesson cares about:

You can state and use the rule:

One blocking operation in the event-loop thread pauses all coroutines managed by that loop until it returns.

You already basically wrote that rule in your own words earlier:

“A blocking call freezes every coroutine on that event loop until it returns, while an awaited sleep lets the loop run the other coroutines while you wait.”

That is the mastery statement I need from you ✅

To close this out cleanly, I just want you to answer this directly in your own words, tied to this file:

If your async\_lab/event\_loop.py accidentally used time.sleep(1) inside one of the workers instead of await asyncio.sleep(1), and you did have other coroutines started on the same loop, what would your one-sentence rule be to explain what goes wrong?

Keep it to one clear sentence, as if you were leaving a comment in that file for your future self.

Rule for async\_lab/event\_loop.py: never call time.sleep (or any blocking call) inside a coroutine, because it freezes the event loop thread and every other coroutine on that loop has to wait until it returns, while await asyncio.sleep yields control so the loop can keep running other coroutines meanwhile.

That rule is exactly what I wanted you to land on 💪

Rule for this file: never call time.sleep (or any blocking call) inside a coroutine, because it freezes the event loop thread and every other coroutine on that loop has to wait until it returns; await asyncio.sleep yields control so the loop can keep running other coroutines meanwhile.

You’ve hit the key outcomes for this lesson:

You can reason about when interleaving can even happen (you need more than one active coroutine).

You understand that a blocking call in the event-loop thread stalls all coroutines on that loop.

You can explain the difference between time.sleep vs await asyncio.sleep in practical, backend terms.

🎯 If you haven’t yet, I’d add a short comment near the top of async\_lab/event\_loop.py like:

1\# Rule: never use time.sleep() in a coroutine; it blocks the event loop.

2\# Use await asyncio.sleep() so other coroutines can run while this one waits.

That way future-you doesn’t forget.

You’re ready to move on to the next lesson. When you’re set, go ahead and click into the next one in Learn and we’ll keep building on this.

**Lesson 6 · Tasks and asyncio.gather**

BE105 • Week 3 • Lesson 6 • Study guide

The three pieces

• Coroutine object — calling an async def function creates a plan. It does not run until something hands it to the event loop.

• Task — asyncio.create\_task(coro) schedules that plan and hands the loop a handle it can drive.

• gather — await asyncio.gather(...) waits for several awaitables at once and returns their results in input order. It also accepts bare coroutines and schedules them for you.

Measured in the VS Code terminal

"""Run several slow coroutines at the same time with asyncio.gather."""

import asyncio

import time

async def do\_thing(name, delay):

await asyncio.sleep(delay)

return f"{name} done after {delay}s"

async def main():

start = time.perf\_counter()

\# The three sleeps all start together, so the waits overlap and the total

\# time is about the longest sleep (3s), not the sum of all three (6s).

task\_a = asyncio.create\_task(do\_thing("A", 1))

task\_b = asyncio.create\_task(do\_thing("B", 2))

task\_c = asyncio.create\_task(do\_thing("C", 3))

\# gather waits for all three and returns the results in input order,

\# not in the order the tasks happened to finish.

results = await asyncio.gather(task\_a, task\_b, task\_c)

end = time.perf\_counter()

print(results)

\# Slightly more than 3 seconds because of runtime overhead, but it still

\# tracks the longest wait instead of the sum of the waits.

print(f"Took {end - start:.4f} seconds")

if **name** == "\_\_main\_\_":

asyncio.run(main())

Output of python3 -u async\_lab/gather\_demo.py

\['A done after 1s', 'B done after 2s', 'C done after 3s'\]

Took 3.0013 seconds

The three waits are 1s, 2s and 3s. Running them one after another would take about 6 seconds. With gather they overlap, so the total tracks the slowest wait, about 3 seconds, roughly half. The small extra beyond 3 seconds is runtime overhead.

Order of results

Results come back in the order the awaitables were passed in, not the order they finished. Here C finished last but still came back third.

What I verified in the terminal

• asyncio.gather(f(0.1), f(0.2)) printed \[0.1, 0.2\], so create\_task is not strictly required. gather schedules plain coroutines itself.

• A task created with create\_task does run its body, but only once the loop gets a chance, which happens when main awaits something. If the loop shuts down first the task is cancelled and its result is lost.

Python versus JavaScript

• JavaScript: calling an async function starts the work immediately and returns a Promise. The Promise is both the handle and already scheduled. Promise.all collects work that is already running.

• Python: calling an async def function starts nothing. You get a plan. Something must hand it to the loop, either await, create\_task, or gather.

• That is where the mapping breaks. In JavaScript there is no separate plan object.

Quick checks

• Three independent calls take about 1 second each. Total with gather? About 1 second, not 3.

• A second call needs an ID from the first. Can both run together? No, the second has to wait for the value.

• gather returns results in the order you passed the tasks, or in completion order? Input order.

• You write create\_task(coro) and never await the task. Does the work happen? It may run when the loop next yields, but you lose the result, and it can be cancelled at shutdown.

Lesson transcript and tutor feedback

Today

Welcome to your next lesson: Tasks and asyncio.gather.

I’m preparing a personalized lesson based on what you’ve learned, what’s next, and how best to reinforce it.

Step by step, you’re moving forward.

Generated your personalized lesson

Wayne, we’re going to make your async code actually run things at the same time instead of one after another — using tasks and asyncio.gather() 🧵⚙️

In this lesson, I’ll keep everything clear and practical:

What we’re learning:

How to turn coroutines into tasks so their waiting overlaps, and how to use asyncio.gather() to wait for many tasks at once and get their results in a predictable order.

Why it matters:

This is how you stop wasting time when your code is just waiting. It’s the core pattern behind “make these 3 slow things finish about as fast as the slowest one.”

How it connects to real work:

In real backend work, you’ll often call multiple services or do several I/O waits. This pattern is what lets you keep total response time down instead of adding every wait on top of the others.

By the end, you should be able to:

Use asyncio.create\_task() to schedule several coroutines.

Use asyncio.gather() to await them all and get their results in input order.

Predict how long the whole thing should take and check it with a timing measurement.

Compare this to JavaScript Promise.all() and know exactly where they differ.

To start very concrete: we’ll build a tiny script (e.g. async\_lab/gather\_demo.py) that runs 2–3 async functions with different asyncio.sleep() times and then measure how long the whole run takes.

Before we touch code, one quick check:

Have you already used asyncio.gather() anywhere before this course (for example from a blog or another project), or is it basically new for you?

It is basically new to me. I have seen the name but never used it. Can you show me the pattern with create\_task and gather, and then I will build the demo script in VS Code?

Perfect, that’s exactly what we’ll do 👍

First I’ll show you the core pattern in plain language, with a small code sketch. Then you’ll build your own gather\_demo.py in VS Code using that pattern.

Here’s the pattern step by step:

You have some async functions that each await something slow (here: asyncio.sleep()).

In your main coroutine, you:

create tasks with asyncio.create\_task(...)

then use asyncio.gather(...) to await all of them at once and get their results.

Very small example just to see the shape (don’t copy-paste this as your final file, just use it as a reference):

Python

import asyncio

async def do\_thing(name, delay):

await asyncio.sleep(delay)

return f"{name} done after {delay}s"

async def main():

\# 1) create tasks (this schedules them)

task1 = asyncio.create\_task(do\_thing("A", 1))

task2 = asyncio.create\_task(do\_thing("B", 2))

\# 2) wait for both together and get results in input order

results = await asyncio.gather(task1, task2)

print(results) \# \['A done after 1s', 'B done after 2s'\]

asyncio.run(main())

Key ideas here:

asyncio.create\_task(do\_thing(...)) → turns the coroutine into a task and schedules it.

asyncio.gather(task1, task2) → awaits both and returns results in the same order you passed them in, not in “who finished first” order.

Next step:

Open VS Code and create async\_lab/gather\_demo.py.

In that file, I want you to:

define one async function like do\_thing(name, delay) (similar to above),

and a main() where you:

create at least 3 tasks with different delays (like 1, 2, and 3 seconds),

await asyncio.gather(...) on them,

print the list of results.

Don’t worry about timing yet; we’ll add measurement after this works.

Once you’ve written that first version, paste your code here (or describe what you wrote), and we’ll tune it together 💻

Made async\_lab/gather\_demo.py in VS Code with one do\_thing(name, delay) that sleeps and returns a string, three create\_task calls for A=1s, B=2s, C=3s, then await asyncio.gather on all three and print the results. Ran python3 -u async\_lab/gather\_demo.py in the VS Code terminal and got:

Text

\['A done after 1s', 'B done after 2s', 'C done after 3s'\]

The order is A, B, C even though C finished last. So gather hands back the results in the order I passed the tasks in, not the order they completed. Ready for the timing step.

Nice work, Wayne — you just nailed the core behavior of asyncio.gather() 🎯

You’ve already seen the key idea: completion order and result order are not the same thing.

Now let’s add timing so you can see the overlap.

Here’s the pattern I want you to follow, step by step:

At the start of main(), record the current time.

At the end of main(), record the time again.

Print how long the whole thing took.

In plain Python, this usually looks like:

Python

import time

start = time.perf\_counter()

\# ... do async work ...

end = time.perf\_counter()

print("Took", end - start, "seconds")

For your gather\_demo.py:

Put that start = time.perf\_counter() near the top of main().

Put the end = time.perf\_counter() and a print after the await asyncio.gather(...).

Before you change the file:

You have three waits: 1s, 2s, 3s.

If they’re running concurrently (overlapping), what do you expect the total time to be roughly?

Just say your prediction in words or a number (e.g. “about X seconds, not 1+2+3”). Then add the timing code, run it, and tell me what you measured.

My prediction was about 3 seconds, not 6. The three sleeps all start together, so they run at the same time, and the whole thing can only finish when the slowest one finishes. That is the 3 second wait.

I added the perf\_counter timing around the gather in VS Code and ran it again:

Text

\['A done after 1s', 'B done after 2s', 'C done after 3s'\]

Took 3.0013 seconds

So it measured 3.0013 seconds, which matches my prediction and is about half of the 6 seconds the same three waits would take one after another. The waits overlap because each task hands control back to the event loop while it sleeps, so all three are pending at the same time.

Exactly right on all of that 👌

You’ve just demonstrated:

Overlapping waits: total time tracks the slowest wait (\~3s), not the sum (1+2+3).

Why they overlap: each await asyncio.sleep(...) yields control back to the event loop, so all three tasks can be “in flight” at once.

gather() behavior: results come back in input order, not “who finished first” order.

Now I want to connect this to something you might know from JS.

In JavaScript, this pattern:

Js

const results = await Promise.all(\[

doThing("A", 1),

doThing("B", 2),

doThing("C", 3),

\]);

feels a lot like:

Python

results = await asyncio.gather(task\_a, task\_b, task\_c)

But there is an important difference between Python coroutines and JS promises.

Very specific question: in your own words, where do you think the mapping breaks between Promise.all(\[...\]) and asyncio.gather(...) + coroutines/tasks?

The mapping breaks at the moment of the call. In JavaScript, calling doThing("A", 1) starts the work immediately and hands you a Promise, so Promise.all just collects work that is already running. In Python, calling do\_thing("A", 1) starts nothing. It only builds a coroutine object, a plan, and nothing runs until the event loop is given that plan, either by asyncio.create\_task or by handing it to gather.

I checked two things in the VS Code terminal. First, gather accepts plain coroutines and schedules them for you: asyncio.gather(f(0.1), f(0.2)) printed \[0.1, 0.2\], so create\_task is not strictly required. Second, a task created with create\_task is scheduled, so its body does run, but only once the loop gets a chance, which is when main awaits something. If the loop shuts down first, the task is cancelled and you lose its result.

So the three Python pieces map like this: a coroutine is the plan, a Task is the scheduled handle the loop drives, and gather is the wait that returns results in input order. JavaScript has no separate plan object, the Promise is the only handle, and that is the difference I think is behind your question.

That’s an excellent explanation, and you’ve hit the exact distinction I was aiming for 🎯

Let me restate your mapping in a slightly compressed way, just to lock it in:

Python

Coroutine object (do\_thing("A", 1)) → plan only, not running.

Task (asyncio.create\_task(...)) → scheduled unit the event loop drives.

asyncio.gather(...) → waits for several awaitables (tasks or coroutines) and returns results in input order. If you pass raw coroutines, gather will schedule them for you.

JavaScript

Calling doThing("A", 1) → work starts immediately, returns a Promise.

Promise is both the handle and implies “already scheduled”; there’s no separate “plan but not running” object.

Promise.all(\[...\]) collects those already-started promises and waits for them, returning results in input order.

So the “break” is: in Python, calling the coroutine does not start it. Something (await, create\_task, or gather) must hand it to the loop.

Last step for this lesson’s goal is mostly bookkeeping and clarity:

In your async\_lab/gather\_demo.py, I’d like you to add two short comments, in your own words:

Near where you build the tasks / call gather, a comment that explains:

why the total time is about the longest sleep, not the sum.

Near your timing code, a comment that notes:

that the measured time may be a bit more than 3 seconds because of runtime overhead, but still tracks the longest wait.

Once you’ve added those comments and saved the file, tell me:

✅ that gather\_demo.py now has:

3 different waits,

create\_task (or at least gather on multiple coroutines),

timing with perf\_counter,

your explanation comments.

✅ that you’ve run it once more and confirmed the timing still looks like \~3 seconds on your machine.

After that, we can wrap this lesson and move you on to the next one.

Done. async\_lab/gather\_demo.py now has three different waits (1s, 2s, 3s), three create\_task calls, asyncio.gather over them, perf\_counter timing around the whole thing, and my comments. The comment above the tasks explains that the waits overlap so the total tracks the longest sleep instead of the sum, and the comment above the print explains that the measured value is slightly above 3 seconds because of runtime overhead but still tracks the longest wait.

Ran it again in the VS Code terminal:

Text

\['A done after 1s', 'B done after 2s', 'C done after 3s'\]

Took 3.0013 seconds

Still about 3 seconds on my machine. Ready for the next one.

You’re in a great place to move on, Wayne 🎯

Here’s what you’ve just mastered:

You can take coroutines, turn them into tasks with asyncio.create\_task(), and let their waits overlap instead of running one after another.

You’ve used asyncio.gather() to wait for several tasks at once and seen that:

completion order can be different,

but results always come back in input order.

You correctly predicted and then measured that the total time is about the longest wait (\~3s), not the sum, and you understand that a little extra time is just runtime overhead.

You mapped this pattern to JavaScript Promise.all(), and you can explain exactly where it breaks:

Python coroutines are just plans until they’re scheduled/awaited; JS promises start work as soon as the function is called.

That’s the core async concurrency pattern you’ll reuse everywhere in backend work 🧠⚙️

You can hit Next Lesson in the Learn tab whenever you’re ready, and I’ll be there to walk you through the next step.

**Lesson 7 · Concurrent HTTP with httpx**

BE105 • Week 3 • Lesson 7 • Study guide

Four timings, same three slow calls (eggs, milk, bread, about one second each)

• Sequential sync httpx: 3.0203 s

• Sequential async httpx, one await after another: 3.1344 s

• Threaded, ThreadPoolExecutor with 3 workers: 1.0117 s

• Async httpx, concurrent via asyncio.gather: 1.0514 s

Async by itself changes nothing. Awaiting the three requests one after another cost the same as the synchronous version, because the wait is still paid one call at a time. Handing the requests to gather is what overlaps them, and the total drops to about the slowest call.

The async client

• httpx.AsyncClient is the async counterpart of httpx.Client. Use it inside an async with block so the connection pool is opened and closed properly.

• Await client.get(url) instead of calling it. The await hands control back to the event loop while the response is on the way.

• async with httpx.AsyncClient() as client: creates the client, runs the block, then closes the client and its connections.

The concurrent version

async def main():

start = time.perf\_counter()

async with httpx.AsyncClient() as client:

\# The three requests are handed to gather together, so their waits

\# overlap and the total time is about the slowest call, not the sum.

responses = await asyncio.gather(

client.get("[http://127.0.0.1:5001/nutrition/eggs](http://127.0.0.1:5001/nutrition/eggs)"),

client.get("[http://127.0.0.1:5001/nutrition/milk](http://127.0.0.1:5001/nutrition/milk)"),

client.get("[http://127.0.0.1:5001/nutrition/bread](http://127.0.0.1:5001/nutrition/bread)"),

)

elapsed = time.perf\_counter() - start

print("elapsed\_seconds:", f"{elapsed:.4f}")

print("statuses:", \*(r.status\_code for r in responses))

Output of python3 -m async\_lab.async\_http

elapsed\_seconds: 1.0514

statuses: 200 200 200

Endpoint note

Our copy of the slow service serves /, /health and /nutrition/\<ingredient\>. The path /slow/ingredient/1 returns 404, so these calls use [http://127.0.0.1:5001/nutrition/\<ingredient\>](http://127.0.0.1:5001/nutrition/<ingredient>), the same endpoint as the earlier baselines.

Decision rule, now based on numbers

• Sync when the work is small, when each call needs the previous result, or when the total wait is short. 3.0 s for three calls.

• Threads for a few independent blocking calls when the surrounding code is synchronous. 1.0117 s, but threads cost per thread overhead and make shared state harder to reason about.

• Async with httpx.AsyncClient and gather for many independent slow calls, especially inside an async web handler. 1.0514 s, the same win as threads, but it stays on one thread so it scales further, and gather returns results in input order.

• Processes for real CPU work. My four counting jobs went 0.7493 s to 0.6539 s with threads, which is not a real speedup, since the GIL lets one thread at a time run Python bytecode.

Quick checks

• A service call takes 1 second and three of them run concurrently. Total? About 1 second, not 3.

• Swap httpx.Client for httpx.AsyncClient but keep one await after another. Faster? No, 3.1344 s.

• One call needs a token from another. Can they overlap? Not fully, the second depends on the first.

• Async with gather or threads, for hundreds of calls without a thread per call? Async, it stays on one thread.

The full transcript for this lesson is saved in the repo at async\_lab/LESSON\_NOTES.md.
