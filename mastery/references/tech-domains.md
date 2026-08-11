# Tech domains

Concept ladders, canonical from-scratch builds, and the quantities experts carry — for software engineering, systems, and AI/ML.

Use this to build `map.md` faster and to pick production tasks that actually prove mastery. It is a starting scaffold, not a syllabus to march through: always cut it against the learner's diagnosed level and stated target.

## Contents

- [The universal move: build it badly, then read the real one](#the-universal-move-build-it-badly-then-read-the-real-one)
- [Software engineering fundamentals](#software-engineering-fundamentals)
- [Systems and performance](#systems-and-performance)
- [Distributed systems and backend](#distributed-systems-and-backend)
- [Machine learning and deep learning](#machine-learning-and-deep-learning)
- [LLMs and AI engineering](#llms-and-ai-engineering)
- [Frontend and product engineering](#frontend-and-product-engineering)
- [Cross-cutting expert habits](#cross-cutting-expert-habits)

## The universal move: build it badly, then read the real one

In every technical domain, the highest-leverage exercise available is the same:

> Implement a stripped-down, wrong-in-known-ways version from scratch in 50–300 lines. Then read the production implementation and account for **every** difference.

Why it works better than anything else here: reading an implementation gives you no way to know whether you understood it, because comprehension of code is the most overestimated skill in the field. Writing one forces every hidden decision into the open — you cannot write a scheduler without deciding what happens on the empty queue. And the diff against the real thing is a *personalized* curriculum: each difference is a question you now genuinely want the answer to, which is the ideal state for learning anything.

Run it as: they build the toy → they predict what the real one does differently → they read the real one → they explain each difference and *why*. That last step is the lesson. Skipping it wastes most of the exercise.

Toys that repay the effort, by domain, are listed below.

## Software engineering fundamentals

**Concept ladder.** Data representation and memory model → control flow and functions → data structures (arrays/hash/tree/graph) and their real cost → algorithmic complexity as a *predictive* tool → recursion and stack behavior → abstraction and interface design → modularity and coupling → concurrency and shared state → error handling and failure design → testing as design pressure → version control mental model.

**Where people are actually weak.** Complexity analysis they can recite but not apply to their own code. Concurrency understood as syntax (`async`/`await`) with no model of what's actually interleaving. Abstraction as file-splitting rather than information hiding. Tests written after, as coverage theater.

**From-scratch builds.** A dynamic array with amortized growth (then measure the resize). A hash map with open addressing, and watch it degrade under a bad hash. An LRU cache. A recursive descent parser for arithmetic. A toy garbage collector (mark-sweep). A `git` that stores blobs and commits by content hash — this one, done properly, converts Git from ritual into obvious.

**Prediction questions.** "Hash map lookup is O(1) — when is it not, and what's the constant hiding in there?" "This function is called 10M times a second. Where does the time go?" "You have 8 threads and a shared counter. Predict the value after 1M increments each."

**Signature misconceptions.** Big-O compares algorithms at scale, not implementations at n=1000 — constants and cache behavior usually dominate at real sizes. `async` is not parallelism. Immutability is not free but is usually cheaper than the bug. A linked list is almost always slower than an array despite what the complexity table says, and understanding *why* is a real L3→L4 step.

## Systems and performance

**Concept ladder.** Memory hierarchy and cache lines → virtual memory and page faults → processes vs threads → syscalls and the user/kernel boundary → scheduling → I/O models (blocking, non-blocking, io_uring/epoll) → file systems and durability (`fsync`, write barriers) → networking stack → profiling and measurement → the compiler and what it's allowed to do to your code.

**The quantities to memorize.** This is the domain where memorized magnitudes most directly produce expert judgment, because they let you rule out designs before building them. Approximate, current-hardware, order-of-magnitude:

| Operation | Time |
| --- | --- |
| L1 cache reference | ~1 ns |
| Branch mispredict | ~3 ns |
| L2 cache reference | ~4 ns |
| Mutex lock/unlock, uncontended | ~20 ns |
| Main memory reference | ~100 ns |
| Read 1 MB sequentially from RAM | ~5–20 µs |
| NVMe SSD random read | ~20–100 µs |
| Round trip within a datacenter | ~0.5 ms |
| Read 1 MB from SSD | ~100–300 µs |
| Disk seek (spinning) | ~5–10 ms |
| Round trip CA→Netherlands | ~150 ms |

The *ratios* are the point, and they're stable even as absolute numbers improve: memory is ~100× slower than L1, network is ~1000× slower than memory, cross-continent is ~10^6× slower than memory. Have the learner estimate before measuring, every time — that habit is most of what performance expertise is.

**From-scratch builds.** A bump allocator, then a free-list allocator. A single-threaded event loop over `epoll`/`kqueue`. A thread pool with a work-stealing queue. A profiler using sampling signals. A benchmark that demonstrates cache-line false sharing — the resulting number is more persuasive than any explanation of it.

**Signature misconceptions.** That code executes in source order (compilers and CPUs reorder aggressively). That "it's O(n) either way" means equal (traversal order versus cache lines can be 10×). That adding threads adds throughput. That `write()` returning means the data is durable.

## Distributed systems and backend

**Concept ladder.** Why networks fail and what "partition" really means → consistency models (linearizable → sequential → causal → eventual) → CAP as a statement about partitions specifically, not a menu → replication and consensus (Raft/Paxos) → time, clocks, and ordering (Lamport, vector clocks, why wall clocks betray you) → idempotency and exactly-once as a fiction → transactions and isolation levels → sharding and rebalancing → queues and backpressure → caching and invalidation → observability.

**Where people are actually weak.** Isolation levels — enormous numbers of engineers ship at READ COMMITTED believing they have serializability, and the resulting bugs are silent. "Exactly-once delivery" believed to exist. Retries added without idempotency, which converts a transient failure into duplicated state. Clock skew ignored entirely.

**From-scratch builds.** Raft leader election plus log replication (the canonical build in this field — nothing else teaches consensus). A vector-clock causal store. A write-ahead log with crash recovery, tested by actually killing the process mid-write. A token-bucket rate limiter, then make it distributed and watch the problem transform. A consistent-hashing ring, then measure rebalance movement when a node leaves.

**Prediction questions.** "Two clients read balance 100, both write 90. What did you lose and which isolation level prevents it?" "Your retry policy is 3 attempts with backoff. The service is at 95% capacity. Predict what happens." "Node A's clock is 200ms ahead. Which of your invariants breaks first?"

**Signature misconceptions.** CAP means "pick two" (you don't pick P — partitions happen to you; you pick what to do during one). Eventual consistency means eventually correct (it means eventually *converged*, which may converge on the wrong thing). A distributed transaction across two services is fine. Retries are safe by default.

## Machine learning and deep learning

**Concept ladder.** Linear algebra as data transformation (not as symbol manipulation) → probability and the actual meaning of a likelihood → the learning problem: loss, optimization, generalization → gradient descent and backprop as mechanical chain rule → bias/variance and why more capacity can help → regularization → the neural network as composed differentiable functions → architecture families (MLP, CNN, RNN, attention/transformer) → training dynamics (initialization, normalization, learning-rate schedules) → evaluation and leakage → the data-centric reality of what actually moves metrics.

**Where people are actually weak.** Backprop understood as a formula rather than as a computation graph — the tell is inability to debug a vanishing gradient. Evaluation: leakage, distribution shift, and picking a metric that doesn't match the decision the model informs. Debugging training: no systematic procedure when loss won't go down. Almost everyone is weaker on data than on models, and data is where the wins are.

**From-scratch builds, in this order.** Linear regression with hand-derived gradients, no framework. A 2-layer MLP with manual backprop on MNIST. **A tiny autograd engine** (scalar-valued, ~150 lines, with a `backward()` that walks a topologically-sorted graph) — this single exercise converts backprop from mystery to obvious more reliably than anything else in ML education. Then: single-head attention from scratch, then multi-head, then a small GPT you actually train on a text file. A training loop with no framework: batching, LR schedule, checkpointing, early stopping.

**The quantities.** Parameter count → memory (fp32: 4 bytes/param for weights, ×~4 total with Adam optimizer states and gradients — so a 7B model needs ~112 GB to train in fp32 and ~14 GB to *infer* in fp16). Rough FLOPs for a forward pass ≈ 2 × params × tokens; training ≈ 6 × params × tokens. Typical batch sizes, LR magnitudes (~1e-3 Adam for small nets, ~1e-4 and lower for fine-tuning), and what a "normal" loss curve looks like. These let a learner predict OOMs and training times instead of discovering them.

**A debugging protocol worth teaching explicitly** — loss isn't decreasing: (1) can you overfit a single batch to ~zero loss? If not, the bug is in the model or the loss, not the data. (2) Check shapes and the loss reduction axis. (3) Check LR by orders of magnitude. (4) Check data: labels aligned, normalization applied, actually shuffled. (5) Check gradient norms for vanishing/exploding. Teaching this ladder is worth more than three architectures.

**Signature misconceptions.** More data always helps (not if it's the wrong distribution). Deep learning needs no feature engineering (it needs different feature engineering). A high validation score means it works (leakage, and the val set drifting into a test set through repeated selection). Confusing correlation-driven metrics with the decision being made.

## LLMs and AI engineering

Fast-moving — always verify against current docs and version-pin what you teach (see `references/research.md`).

**Concept ladder.** Tokenization and why it causes the weird failures → the transformer forward pass → autoregressive sampling and decoding params (temperature, top-p) → the context window as a real, hard resource → prompting as specification → structured output and tool use → evaluation of nondeterministic systems → retrieval (chunking, embeddings, the reasons naive RAG underperforms) → agents and control flow → fine-tuning versus prompting versus retrieval as a decision → inference economics (latency, cost, caching, batching) → failure modes and safety.

**Where people are actually weak.** Evaluation, overwhelmingly — most people building on LLMs have no eval set and are steering on vibes, and this is the single highest-value gap to close. Also: RAG built as a pipeline with no measurement of retrieval quality separately from generation quality. Cost and latency modeling. Not knowing what tokenization does to numbers, code, and non-English text.

**From-scratch builds.** A BPE tokenizer (then explain why "strawberry" has the letter-counting problem). A minimal GPT with KV-cache, and measure the speedup. A RAG pipeline where retrieval is evaluated *independently* (recall@k) before generation is touched. An eval harness with a fixed set, deterministic scoring where possible, an LLM-judge with a rubric where not — and a check on judge-human agreement. An agent loop with tool calls, then deliberately break it and study the failure taxonomy.

**Signature misconceptions.** That the model "knows" what it was trained on in a retrievable way. That bigger context replaces retrieval (attention dilution and cost say otherwise). That prompt engineering is phrasing tricks rather than specification. That an LLM judge is objective. That temperature 0 is deterministic in practice.

## Frontend and product engineering

**Concept ladder.** The browser rendering pipeline (parse → style → layout → paint → composite) → the event loop, tasks, and microtasks → the DOM as a mutable tree and why it's slow → declarative UI and the reconciliation model → state: local, server, derived, and why conflating them causes most bugs → data fetching, caching, invalidation → performance (Core Web Vitals, bundles, hydration) → accessibility as semantics → the type system as a design tool.

**Where people are actually weak.** State management, where nearly every hard bug lives — specifically failing to distinguish server cache from client state. The event loop, which explains a whole class of "why does this run in that order" confusion. Accessibility treated as an audit rather than as structure. Perf treated as a score rather than as the loading waterfall.

**From-scratch builds.** A tiny virtual DOM with diffing and patching. A signals/observable system with automatic dependency tracking. A `useState`/`useEffect` implementation with a hook-index array — this makes the "rules of hooks" self-evident rather than arbitrary. A data-fetching cache with stale-while-revalidate. A router with history and nested routes.

**Signature misconceptions.** That the virtual DOM is fast (it's a means of making declarative code *fast enough*, not fast). That memoization is free. That `useEffect` is a lifecycle hook rather than a synchronization primitive. That a lighthouse score is user experience.

## Cross-cutting expert habits

Regardless of domain, an L4 has these, and they're teachable as explicit practices — weave them into the loop rather than teaching them as a topic:

- **Estimate before measuring.** Predict the number, then measure. The error is the lesson, and this single habit builds the quantity intuition that everything else rests on.
- **Read the source.** Reflexively, when behavior surprises them. The habit of dropping a level is what stops the abstraction from being a wall.
- **Reproduce before fixing.** A bug you can't reproduce on demand isn't a bug you've fixed.
- **Bisect.** Halve the search space rather than guessing. Applies to git history, config, and code.
- **Know the version.** Behavior is version-specific; expertise expressed without a version is often wrong.
- **Read the errata and the issue tracker.** Where the real edges are documented.
- **Look for the thing that already exists.** Novel problems are rarer than they feel.
