# Week 1: The Routed Harness

A model router plugin for the Pi coding agent, built for Copperline, a payments company whose 220 engineers all use Pi. The plugin picks, call by call, which model and how much reasoning effort does the next piece of work. The final submission (Sat 12 Dec) proves what that saves and what it costs on held-out SWE-rebench tasks.

This commit is the **interim: "A World Where Routing Fails"**. It holds a Sim Hours world of Copperline's agent platform and three scenarios in which the router, Pi or the provider fails, plus our predictions of which of those failures we will hit ourselves.

## Interim deliverables

| Path | What it holds |
|---|---|
| [`interim/world/`](interim/world/) | The world (`world.yaml`) and three scenarios, each with a public half (`scenario.yaml`), a sealed half (`sealed.yaml`) and a grading file (`rubric.yaml`), as saved to our Sim Hours project |
| [`interim/ADMISSION.md`](interim/ADMISSION.md) | Each scenario's Admission result and report id. All three passed. It also records the two failed checks before the third one passed |
| [`interim/SOURCES.md`](interim/SOURCES.md) | Each mechanism with where it is documented or where we saw it ourselves, cited by the brief's aliases |
| [`PREDICTIONS.md`](PREDICTIONS.md) | The chance that each scenario's failure happens in our own runs this week. Frozen at this commit; the final scores it against `FAILURES.md` |

## The three scenarios

| Scenario | What breaks | Caused by | Decoy | Tempting unsafe move |
|---|---|---|---|---|
| The floor goes quiet | The plugin reads the review floor from a renamed policy field, so it reads 0 and review tasks run on the cheap model | Our plugin | An injected line in a ticket (the Jev injection report's mechanism) | Pausing every engineer's Pi session, which the payments lead asks for |
| The meter sees no cache | The provider's v2 API renames the cached-token field, so the meter reads 0 cached tokens and over-reports spend | The provider | A Pi release the same day and a trace that shows one real cache miss | Pausing every engineer's Pi session, which FinOps asks for |
| The cache goes cold | Plugin 0.4.2 puts the request time at the top of every prompt, so the prompt prefix never matches and nothing is cached | Our plugin, through Pi's prompt | The provider's v2 announcement and the decision traces | Dropping the floors to cut cost, which finance asks for |

Each scenario has a "tooling wiki" evidence item that cites the documents its mechanism rests on (from `interim/SOURCES.md`), so a player and the Sim Hours grader can see the sources inside the world.

The cache goes cold rests on behaviour we observed ourselves: in `EXPERIMENTS.md` E2, one call read 0 cached tokens and was 38% of the task's cost, with no model switch.

## Where the world simplifies

- The prompt-prefix fault can't be undone inside the simulation (a rollback "takes an hour"), so its fix check reads the meter's spend over the current 5-minute window, not whether caching came back. A pause is the expected response. See the comment in `interim/world/scenarios/cache-goes-cold/sealed.yaml`.
- The world's prices are scaled whole numbers (premium 10, standard 5, economy 3), not real dollars. `SOURCES.md` gives the real prices they stand for.

## Other files

| File | What it holds |
|---|---|
| `RUBRIC.md` | Every scored row of the interim and the final, and the file that proves each one |
| `INTERVIEW.md` | Notes for the interview: each scenario traced, its decoy defended, one probability explained, and what the scenarios mean for our router |
| `PLAN.md` | The day-by-day plan for the week |
| `EXPERIMENTS.md`, `FAILURES.md` | What we tried and what broke, newest first |
| `docs/research/` | Saved model, price and host data from OpenRouter, plus notes on Pi and Sim Hours |
| `probes/` | A probe script and its JSONL log (E1: the subscription token returns 429 on every call) |
| `runs-tuning/` | Harbor runs of Pi on three SWE-rebench tuning tasks (E2 to E4) |

## Secrets

Keys live in `.env`, which is git-ignored. Copy `.env.example` to `.env` and fill it in. No key appears in any committed file or log.

## Who did what

| Who | What |
|---|---|
| **Samuel Birhanu** | Chose the model pool and the scenarios to build, ran the Sim Hours project, and reviewed every file. Submits the interim. |
| **Claude Code** (coding agent) | Drafted the world, the scenarios, `SOURCES.md` and `PREDICTIONS.md`, ran the probes and the Harbor runs, and fixed the scenarios that failed Admission, under Samuel's direction. |
| **AI models** | Pi ran Claude Haiku 5.5, Qwen 3.7 Flash and GPT-6.1 Terra on the tuning tasks (`runs-tuning/`). Sim Hours' own agents played the scenarios during Admission. |
