# Week 1: The Routed Harness

Read the top-level `../CLAUDE.md` and `../playbooks/` first. This file adds what is specific to week 1.

## What we build

A plugin for the Pi coding agent that picks, call by call and sub-task by sub-task, which model and how much reasoning effort does the next piece of work. Then we prove on held-out SWE-rebench tasks what it saves in money and time, what it costs in accuracy, and that the engineer can see what it did and why.

The client is **Copperline**, a payments company (220 engineers, all on Pi). Their VP wants a router they can read and switch off, that explains itself, and that proves its savings on their kind of work. **"Routing does not pay for us" is an allowed answer** if the data says so.

## Source documents (Google Drive)

The full text lives in Drive. Re-read the source when a detail matters; `RUBRIC.md` is our summary, not a replacement.

| Doc | Drive file id |
|---|---|
| Brief: The Routed Harness | `1jN0K7cnK_Dl5Hf1Frg0Z6ULxT2phZUtd-Wlo1GI7Dxg` |
| Interim: A World Where Routing Fails | `146QrjFYbXO2lkjyM84nEe7hzN2JbUxOl1VpiKQpd7t8` |
| Final: Codebase Submission and Rubric | `1oVZg6Ht9IUQW7t57pdPRaD3J2yZXUogVxVaNzrAe1e8` |

Folder: <https://drive.google.com/drive/folders/1X5Fzdp9NZV9vFcyuu4xM7cnUlmUWGAtX>

## Deadlines

| What | UTC | EAT (local) | Weight |
|---|---|---|---|
| Interim: Sim Hours world + 3 scenarios + PREDICTIONS.md | Wed 9 Dec, 20:00 | Wed 9 Dec, 23:00 | 30% |
| Held-out task ids shared by the program | by Fri 11 Dec | | |
| Final: plugin repo with A, B, Best on held-out ids | Sat 12 Dec, 20:00 | Sat 12 Dec, 23:00 | 70% |

Each submission is followed by an interview with Parrot. See `PLAN.md` for the day-by-day plan and `RUBRIC.md` for every scored row.

## The nine requirements (each one is checked)

1. **Policy separate from engine.** Engine suggests model + effort + confidence. Policy decides, from one file a non-engineer can read: allowed models, cost ceiling per task, latency target, minimum tiers for sensitive paths (e.g. `payments/`, `auth/`), step-up, step-down, no-switch rules. Nothing in the task text can push below a floor.
2. **Two engines, swappable without touching the policy.** At least one uses no LLM (rules, session features, or a small trained model). One may call a hosted model such as Jev.
3. **Every switch priced before it happens.** Estimate next-call cost if we stay vs switch, from prefix size, cache warmth (time since last call vs cache lifetime) and prices, including the cache-write premium. Log the estimate; after the call log the cached and uncached tokens the provider reported.
4. **Two levels of routing.** Between LLM calls in a session, and for sub-tasks handed to a fresh context with a written spec. State what context each level gets and what it costs.
5. **Context integrity.** Know what a switch loses (Pi drops another model's thinking blocks; tool and reasoning formats differ by provider). Treat Pi's compaction as a cache reset. Only assemble context for sub-task specs; leave Pi's context alone elsewhere.
6. **Signals from the run.** At least two (failed command, failing tests, same region edited again, turns without progress) to step up. An explicit rule to step back down.
7. **Engineer can see and stop it.** A short record per decision; a `/route` command explaining recent decisions in plain words; a receipt per task (model mix, cost, cache hit rate, estimated cost of staying pinned to config A's model, labelled as an estimate); one command to switch routing off and pin one model.
8. **Traces.** One JSONL record per decision: engine inputs and output, the policy rule that fired, stay and switch estimates, actual usage, task outcome.
9. **Pinned platform.** Name the Pi version (`@earendil-works/pi-coding-agent`). Test and record whether a model change during a run takes effect at the next LLM call. Name the Harbor version and agent adapter; show in a trace that the plugin loaded in a Harbor run.

## How we prove it

- SWE-rebench through Harbor (Pi is a pre-integrated Harbor agent). **Not** SWE-bench Verified.
- `HELDOUT.md` = the shared id list, committed **unchanged**. `RESULTS.md` reports only those ids.
- Tune on other SWE-rebench tasks. Tuning runs never appear in `RESULTS.md`; keep them in a separate folder.
- Model pool: at least two models from at least two providers; the dearest at least 3× the cheapest per token.
- Configurations on every held-out id: **A** = strongest model, default effort, pinned. **B** = cheapest model, pinned. **Best** = our plugin with our best engine.
- Figures per configuration: passed / total; cost per passed task split into cached input, uncached input, output; cache hit rate; median latency per LLM call; wall-clock per task; number of switches.
- One task takes 10 to 30 minutes, needs Docker with 4 GB+ memory and about 30 GB of disk. Budget the runs early.

## Key fact to keep in mind: when a switch pays

60,000-token prefix on a frontier model. Cache read = 0.05 × base input price, cache write = 1.25 ×. Staying costs 60,000 × 0.05 = 3,000 token-equivalents. Switching to a model at 1/5 the price costs 60,000 × 1.25 ÷ 5 = 15,000. The switch makes the next call 5× dearer and pays back only over later calls. Cheap moments to switch: cache already cold (idle gap past the cache lifetime, after a compaction, at a sub-task start). Check the current price sheets; the ratios differ by provider and change.

## Safety

- **Pi runs only in a container.** It has no permission prompts and plugins get full machine access. Never run Pi where our real keys or credentials sit; pass only the provider keys it needs, scoped and with spend limits.
- Review any third-party package before installing it. Credit forked code (e.g. pi-jev-router) in the README and mark which parts are ours.

## Planned layout

```
week1/                     its own git repo; this is the submission
├── HELDOUT.md             shared ids, unchanged
├── POLICY.md + policy file
├── DESIGN.md              at most two pages
├── RESULTS.md  FAILURES.md  CLAIMS.md  KNOWN_GAPS.md  MEMO.md (one page)
├── PREDICTIONS.md         committed at the interim; read as committed
├── interim/world/  interim/ADMISSION.md  interim/SOURCES.md
├── src/ (plugin)          engines/, policy/, pricing, traces, /route, receipt
├── runs/ {A,B,best}/      Harbor outputs on held-out ids
├── runs-tuning/           tuning runs, never in RESULTS.md
└── traces/                one JSONL record per decision (Best runs)
```

## Setup decisions (9 Dec)

- **Budget: $5 total for the week.** Every model must be very cheap. Count the cost of every tuning run against it, and estimate before each batch of runs (see `../playbooks/02-evidence-and-numbers.md`).
- **Model pool (via OpenRouter):** A = `anthropic/claude-haiku-5.5` pinned to the Anthropic host, B = `qwen/qwen3.7-flash` (Alibaba). A costs 3.3× B on input and 3.8× on output. Reasons, prices, cost estimate and risks are in `docs/research/model-pool.md`. A `claude setup-token` token did not work (EXPERIMENTS.md E1).
- **Engines:** engine 1 = rules (no LLM); engine 2 = Jev (we have access).
- **Sim Hours authoring:** MCP server `swan-author` at `https://swan.10academy.org/api/mcp/author`, added in local scope for the top-level folder. It needs a one-time sign-in through `/mcp` in a terminal `claude` session.
- **Docker:** on this machine. 12 CPUs, 31 GB of memory (about 11 GB free while the desktop is in use), 126 GB of free disk. Run at most 2 SWE-rebench tasks at once.
