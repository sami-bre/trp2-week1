# Experiments

Each entry: hypothesis → change → result → decision. Evidence lives in the files each entry names.

## E4. Does a stronger A (GPT-6.1 Terra) pass more tuning tasks than Haiku 5.5? (2026-12-09)

**Hypothesis.** GPT-6.1 Terra scores about twice Haiku 5.5 on Terminal-Bench 4.1 (42.9% vs 22.7%), so it passes more of the tuning tasks. It costs about $0.031 per task (estimated in `docs/research/model-pool.md` from Haiku's tokens).

**Change.** Same setup as E3 (Pi 1.8.0, Harbor 0.28.0, default effort, the same 3 tasks, one sample each), with `openrouter/openai/gpt-6.1-terra`. Run folder: `runs-tuning/tune-Terra`.

**Result.**

| Task | Passed | LLM calls | Uncached in | Cache read | Cache write | Output | Hit rate | Cost |
|---|---|---|---|---|---|---|---|---|
| moto-9727 | yes | 17 | 51 | 239,060 | 43,021 | 3,287 | 0.85 | $0.0822 |
| sunpy-8316 | yes | 13 | 39 | 151,519 | 19,583 | 3,014 | 0.89 | $0.0472 |
| sqlglot-6389 | no | 18 | 54 | 147,933 | 13,789 | 2,772 | 0.91 | $0.0385 |

| Model | Passed | Cost per task | Cost per passed task |
|---|---|---|---|
| GPT-6.1 Terra | 2 / 3 | $0.0560 | $0.0840 |
| Claude Haiku 5.5 (E3) | 2 / 3 | $0.0034 | $0.0052 |
| Qwen 3.7 Flash (E2, E3) | 2 / 3 | $0.0044 | $0.0067 |

- **The hypothesis was wrong on these 3 tasks.** All three models passed moto and sunpy and failed sqlglot. These tasks do not separate the models.
- **Terra cost 1.8× our estimate.** It used more calls (13–18 vs 9–11) and far more cache writes (14–43k vs about 9k) than Haiku. Its cost per passed task was 16× Haiku's.
- OpenAI's automatic caching shows up in Pi's usage as `cacheRead`, with cache writes billed separately.

**Caveat.** Three tasks, one sample each. The tasks are too easy (2 of 3) or too hard (1 of 3) for every model to show a gap.

**Decision.** Open, for the user. To find tasks where the stronger model wins, run more tuning tasks on Haiku and Terra. If none show up, the honest result is "pin Haiku", which the brief allows.

**Next tuning set (drawn, not run yet).** Seed `20261210`, the first 6 not already used: `zarr-developers__zarr-python-3015`, `pydata__sparse-870`, `google__flax-5171`, `openatx__adbutils-188`, `omni-us__jsonargparse-667`, `ej2__python-quickbooks-381`. Paused on 2026-12-09 to work on the interim.

## E3. Is A (Haiku 5.5) better than B (Qwen 3.7 Flash) on SWE-rebench? (2026-12-09)

**Hypothesis.** A passes more tuning tasks than B. B costs about a third as much per task, as the per-token prices suggest.

**Change.** Pi 1.8.0 through Harbor 0.28.0, default effort, default OpenRouter routing (no host pinning). Three tuning tasks drawn at random with seed `20261209` from `swe-rebench/swe-rebench-leaderboard`. One sample each. Run folders: `runs-tuning/smoke-B-moto-9727-r3`, `tune-B`, `tune-A`, `tune-A-moto-r2`.

**Result.** Costs are what Pi reported from OpenRouter's usage. Tokens are summed from each Pi session file.

| Task | Config | Passed | LLM calls | Uncached in | Cache read | Cache write | Output | Hit rate | Cost |
|---|---|---|---|---|---|---|---|---|---|
| moto-9727 | B | yes | 33 | 78,541 | 556,544 | 0 | 6,922 | 0.88 | $0.00900 |
| moto-9727 | A | yes | 11 | 24 | 60,437 | 8,630 | 3,458 | 0.88 | $0.00341 |
| sunpy-8316 | B | yes | 15 | 30,919 | 131,072 | 0 | 3,468 | 0.81 | $0.00216 |
| sunpy-8316 | A | yes | 9 | 20 | 52,510 | 8,541 | 2,884 | 0.86 | $0.00304 |
| sqlglot-6389 | B | no | 21 | 23,272 | 159,744 | 0 | 3,697 | 0.87 | $0.00214 |
| sqlglot-6389 | A | no | 11 | 24 | 69,898 | 9,774 | 3,900 | 0.88 | $0.00387 |

| Config | Passed | Total cost | Cost per passed task |
|---|---|---|---|
| A | 2 / 3 | $0.0103 | $0.0052 |
| B | 2 / 3 | $0.0133 | $0.0067 |

- **Both halves of the hypothesis were wrong on these 3 tasks.** A and B passed and failed the same tasks. A was cheaper per passed task, because it needed a third as many calls.
- **Haiku's cache works through Pi and OpenRouter.** Pi's breakpoints give real cache writes (8.5–9.8k tokens per task) and an 86–88% hit rate. Almost no input is billed at the full price.
- **A's first moto run failed in setup** (`AgentSetupTimeoutError`, 360 s while installing Pi on a slow network), not in the model. The rerun used `--agent-setup-timeout-multiplier 3`. Wall-clock time includes setup, so it is not a fair speed measure; the number of calls is.

**Caveat.** Three tasks, one sample each. This cannot show a difference in pass rate. It does show that per-token price is a poor guide to per-task cost.

**Decision.** Open, for the user: with this pool, the honest result may be "pin A". Routing down to B saves nothing per task and makes runs longer. A stronger A would give the router room to save money on easy steps. At about $0.004 per task, the budget allows an A up to about 10× Haiku's price.

## E2. First Pi run through Harbor: does it work, and what does the cache do? (2026-12-09)

**Hypothesis.** Pi 1.8.0 on `qwen/qwen3.7-flash` through Harbor 0.28.0 can finish a SWE-rebench task and report per-call usage. Without Pi's cache breakpoints (it adds them only for `anthropic/` models), Qwen gets little or no caching.

**Change.** One task, `getmoto__moto-9727`, one sample. Run folder: `runs-tuning/smoke-B-moto-9727-r3`.

**Result.**

| Passed | Wall clock | LLM calls | Input (uncached) | Cache read | Cache write | Output | Cache hit rate | Cost (as Pi reported) |
|---|---|---|---|---|---|---|---|---|
| Yes (reward 1.0) | 10 min 13 s | 33 | 78,541 | 556,544 | 0 | 6,922 | 87.6% | $0.0090 |

- The second half of the hypothesis was wrong. Alibaba cached the repeated prefix on its own, with no breakpoints and no cache-write charge.
- **A cache miss with no model switch.** The last call read 0 tokens from the cache and paid full price for 32,738 input tokens. It cost $0.0034, which is 38% of the whole task. The call before it had read 30,080 tokens from the cache. We do not know the cause yet: cache eviction, a different Alibaba server, or a change near the front of the prompt. (Session file: `runs-tuning/smoke-B-moto-9727-r3/*/agent/pi/sessions/*.jsonl`.)
- Pi's session records `provider: openrouter` only, not which upstream host served each call. Still to check: does the OpenRouter response carry the host, and can we log it?

**Caveat.** One task, one run.

**Decision.** B costs about $0.01 per task, well under our estimate. Run A and B on the 3 tuning tasks next (jobs `tune-A`, `tune-B`; B's moto result is this run).

## E1. Can a `claude setup-token` token call the Anthropic API from our own code? (2026-12-09)

**Hypothesis.** A subscription OAuth token from `claude setup-token`, sent as a Bearer token with the `oauth-2025-04-20` beta header, can call the Messages API reliably. If so, Claude models could join the pool at no per-token cost.

**Change.** `probes/setup_token_probe.py` made 9 small calls in a row: 5 plain calls to `claude-haiku-5-5`, then a ~5,000-token cached system prompt sent to Haiku twice, then to `claude-sonnet-5-5`, then back to Haiku. Records are in `probes/setup-token-probe.jsonl`.

**Result.** All 9 calls failed at once (0.5–0.9 s) with HTTP 429, `rate_limit_error`, and the message `"Error"`. No `anthropic-ratelimit-*` or `retry-after` headers came back. The same subscription was serving this Claude Code session at the same time.

**Cause (likely, not proven).** A real rate limit normally carries rate-limit headers and a retry time. A bare 429 on the very first call, with no headers, while Claude Code itself still works, looks like the API refusing subscription tokens from clients other than Claude Code. We did not try to make our requests look like Claude Code; that would get around Anthropic's access rules.

**Caveat.** One run of 9 calls a few seconds apart. We did not retry later in the day.

**Decision.** Claude models are out of the pool. The pool comes from OpenRouter, within the $5 budget.
