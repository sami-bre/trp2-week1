# Model pool

Chosen 2026-12-09 from OpenRouter's public model list. Raw data saved next to this file: `openrouter-models-2026-12-09.json` and `endpoints-*.json`. Prices are per million tokens, as OpenRouter listed them on that day.

## The pool

| Role | Model (OpenRouter id) | Upstream host, pinned | Input | Cache read | Cache write | Output |
|---|---|---|---|---|---|---|
| **A** (strongest) | `anthropic/claude-haiku-5.5` | Anthropic | $0.100 | $0.010 | $0.125 | $0.50 |
| **B** (cheapest) | `qwen/qwen3.7-flash` | Alibaba (the only host) | $0.030 | $0.006 | $0.038 | $0.13 |

- **Two providers:** Anthropic and Alibaba. ✔
- **Price ratio:** A costs 3.3× B on input and 3.8× on output. The brief needs at least 3×. ✔ (Cache reads are only 1.7× apart. Keep that in mind when routing: on a warm session the gap is small.)
- **Both bill cache writes explicitly, at about 1.25× input.** So the brief's switch-cost example applies directly: a switch on a warm session pays a full cache write on the new model.

## Why these two

- Every model has to be very cheap ($5 for the whole week).
- Haiku 5.5 is very likely the stronger coder of the two. That's a guess, not measured; the first tuning runs check it. If B passes almost as many tasks as A, routing has little room to help, and that's a fair result to report.
- Each model is pinned to one upstream host (see the risks below).

## Is A really stronger than B? OpenRouter's scores (checked 2026-12-09)

**Qwen 3.7 Flash has no scores on OpenRouter.** Its model page has no benchmark section, and it is missing from OpenRouter's own τ²-Bench Airline and GPQA Diamond tables. So OpenRouter cannot confirm that Haiku 5.5 is the stronger of our two models.

What OpenRouter does show, for Haiku 5.5 and its cheap peers:

| Model | τ²-Bench Airline (tool calls, multi-turn) | GPQA Diamond (science reasoning) | τ² cost per run / time / output tokens |
|---|---|---|---|
| `anthropic/claude-haiku-5.5` | 72.8% ±4.1 | 86.6% ±0.5 | $0.012 / 86 s / 10.7k |
| `deepseek/deepseek-v4.1-flash` | 75.1% ±2.8 | 89.1% ±0.8 | $0.033 / 3.7 min / 35.2k |
| `deepseek/deepseek-v4.1-flash-1017` | 73.3% ±1.6 | 90.1% ±0.7 | $0.024 / 2.5 min / 28.9k |
| `qwen/qwen3.8-flash` | 71.3% | 88.6% | $0.017 / 5.5 min / 17.2k |
| `openai/gpt-6-luna` | 67.3% | 87.4% | $0.009 / 2.0 min / 8.9k |

Sources: <https://openrouter.ai/benchmarks/tau2-bench-airline> (last run 2026-11-20), <https://openrouter.ai/benchmarks/gpqa-diamond> (last run 2026-11-20), and the Haiku 5.5 model page. Haiku 5.5 also lists Terminal-Bench 4.1 at 22.7% (high effort) from Artificial Analysis. None of these is a coding benchmark like SWE-rebench.

**What this tells us:**
- In this price range the models are close. Haiku 5.5 is not clearly stronger than the cheap DeepSeek and Qwen models. On τ², the gaps are inside the error bars.
- **Price per token is not price per task.** Haiku 5.5 was the cheapest and fastest per τ² run, because it wrote 3× fewer output tokens than DeepSeek V4.1 Flash. A cheap model that thinks longer can cost more per task. Our routing has to count tokens per task, not just the price list.
- If A and B pass about the same number of SWE-rebench tasks, routing has little to gain on quality, and "routing does not pay for us" may be the honest answer. The brief allows that answer.

**Still open:** run a few tuning tasks on A and B before the held-out runs, and compare pass rates and cost per task.

## Shortlist v2: a stronger A or a weaker B (2026-12-09, after E3)

E3 showed Haiku 5.5 and Qwen 3.7 Flash passed the same tuning tasks, and Haiku was cheaper per task. A router needs a real quality gap between its models, so we looked for a stronger A or a clearly weaker B.

Scores: Terminal-Bench 4.1 and FrontierCode-AA 2.0 are Artificial Analysis numbers shown on each OpenRouter model page (the effort level they used is in brackets). τ²-Bench is OpenRouter's own table (last run 2026-11-20). "Est. cost per task" assumes the model uses Haiku's measured tokens from E3 (mean: 61k cache read, 9k cache write, 3.4k output). It is a rough guide only: E3 showed token use differs a lot by model.

### Stronger A (B would be Haiku 5.5)

| Model | In / cache read / out ($ per 1M) | × Haiku input | Terminal-Bench 4.1 | FrontierCode 2.0 | τ²-Bench | Est. cost per task |
|---|---|---|---|---|---|---|
| **`openai/gpt-6.1-terra`** | 1.00 / 0.05 / 5.00 | 10× | 42.9% (high) | 37.5% (high) | 68.4%, 61 s | $0.031 |
| `anthropic/claude-sonnet-5.5` | 2.00 / 0.10 / 10.00 | 20× | 43.9% | 25.5% | **78.8%**, 71 s | $0.063 |
| `minimax/minimax-m4` | 0.80 / 0.05 / 3.10 | 8× | **56.1% (max)** | 32.9% (max) | not listed | $0.021 |
| `z-ai/glm-5.3` | 0.07 / 0.069 / 1.40 | 0.7× | 34.8% (low) – 40.9% (max) | 21.6% (max) | 76.9% | $0.010 |
| *Haiku 5.5, for comparison* | 0.10 / 0.01 / 0.50 | 1× | 22.7% (high) | 23.2% (high) | 72.8%, 86 s | $0.0034 (measured) |

- **GPT-6.1 Terra:** about twice Haiku's score on Terminal-Bench, the best FrontierCode score in the list, and fast. It comes from a different provider from Haiku (OpenAI), and OpenAI caches the repeated prefix automatically, so Pi needs no breakpoints. Its cache write costs 1.25×, so the brief's switch-cost example applies directly.
- **Sonnet 5.5:** the best τ²-Bench score, and the same cache rules as Haiku. But it costs twice as much as Terra, and A and B would both come from Anthropic. The pool would then need a third model to cover two providers.
- **MiniMax M4:** the best Terminal-Bench score, but only measured at max effort, and the brief's A runs at default effort. There is no τ²-Bench score, and we don't know how its cache behaves.
- **GLM 5.3:** strong for its price, but its input is cheaper than Haiku's and its cache reads get almost no discount. It does not meet the "A costs ≥3× B" rule against Haiku.

### Weaker B (A stays Haiku 5.5)

| Model | In / cache read / out | τ²-Bench | Terminal-Bench 4.1 | Problem |
|---|---|---|---|---|
| `openai/gpt-oss-20b` | 0.03 / 0.03 / 0.13 | 53.1%, 11 min, 23.5k out | 0.0% (high) | No cache discount: on a warm session its cache read costs 3× Haiku's |
| `openai/gpt-5-nano` | 0.05 / 0.005 / 0.40 | 44.7%, 12 min, 96.9k out | not listed | Thinks for a long time: its τ² run cost $0.041, 3× Haiku's $0.012 |
| `mistralai/mistral-small-2603` | 0.15 / 0.015 / 0.60 | 42.0% (Small 4) | 0.0% | Dearer than Haiku per token |
| `qwen/qwen3.7-flash` (current B) | 0.03 / 0.006 / 0.13 | not listed | not listed | Passed the same tasks as Haiku in E3 |

**The weak-B route does not work.** The clearly weaker cheap models are either not discounted on cache reads or write so many tokens that they cost more per task than Haiku. That would make the router's step-down a loss.

### Recommendation

**A = `openai/gpt-6.1-terra`, B = `anthropic/claude-haiku-5.5`.** That gives two providers, a 10× price gap and about a 2× gap on coding scores. Haiku as B is already measured: about $0.0034 per task, with working cache breakpoints. Rough budget for 20 held-out tasks: A ≈ $0.63, B ≈ $0.07, Best ≈ $0.30, about $1.00 in total, plus about $0.10 to check Terra on the 3 tuning tasks first.

Still to check: Terra's real token use and pass rate on the tuning tasks; whether OpenRouter's automatic caching for OpenAI shows up as `cacheRead` in Pi's usage; and whether effort changes keep the cache.

## Rejected

| Model | Why not |
|---|---|
| `openai/gpt-6.1-terra`, `deepseek/deepseek-v4-pro`, `google/gemini-3.8-flash` | About $0.50 or more per task at our estimate. A alone would use the budget. |
| `deepseek/deepseek-v4.1-flash` (+ `-1017`) | Good price, but 30–60 upstream hosts with prices from $0.02 to $0.60 input. Without pinning, calls hop between hosts and lose the cache. Kept as a backup B, pinned to one host. |
| `openai/gpt-6-luna` | Same price as Haiku 5.5. A fine backup A if Haiku's caching does not work through Pi. |
| `moonshotai/kimi-k3` | Cheap input but $15.90 per million output. Reasoning-heavy runs would be costly. |

## Rough cost per task (estimate, not measured)

Assumes 1M input tokens per task (about 40 calls with a growing prefix), 85–90% cache hits, about 15% of input written to cache, and 30k output tokens.

| Config | Per task | Notes |
|---|---|---|
| A (Haiku 5.5) | ~$0.06 | About $0.12 if caching does not work through Pi |
| B (Qwen 3.7 Flash) | ~$0.015 | |
| Best | ~$0.03–0.06 | Depends on the mix and the switches |

All three configs together: about $0.12 per held-out task. Keeping $1 for tuning and probes, $4 covers about 30 held-out tasks. Replace this table with measured numbers after the first Pi run.

## Risks to check first

1. **Host hopping breaks the cache.** OpenRouter can send calls for the same model to different upstream hosts, and each host has its own cache. Pin with `provider: {order: [...], allow_fallbacks: false}`, and check in the logs that every call reports the same host.
2. **Does Pi send `cache_control` for Anthropic models through OpenRouter?** Anthropic only caches when the request marks breakpoints. If Pi does not add them on its OpenRouter path, A gets no cache hits and costs about twice our estimate. Check this in Pi's source and in the first run's usage.
3. **Does changing reasoning effort keep the cache?** The brief asks this. Check on both models from the logs.
4. **Free-tier and rate limits** on OpenRouter may slow parallel runs.
