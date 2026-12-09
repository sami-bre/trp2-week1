# Sources for each mechanism

Aliases follow the brief's reference list. "Observed" means we saw it ourselves; the file named holds the evidence. Opened 2026-12-09 unless noted.

## Prompt caching: prices, lifetime, what breaks it

- **Prompt caching prices A** (Anthropic, platform.claude.com/docs/en/build-with-claude/prompt-caching):
  - The default cache lifetime is 5 minutes, refreshed free on each hit. A 1-hour lifetime is available at extra cost.
  - A 5-minute cache write costs 1.25× the base input price, a 1-hour write 2×, and a cache read 0.1× (0.05× on Opus 5.5 and Sonnet 5.5).
  - The minimum cacheable prompt is 512 tokens for Haiku 5.5.
  - The cache covers tools → system → messages in that order. "Changes at each level invalidate that level and all subsequent levels."
  - Changing the effort setting "can invalidate message blocks, and on some models tool and system caches too". Setting effort explicitly to the model's default does not invalidate.
  - Used by: **The cache goes cold** (a changing first line of the system prompt breaks every level after it) and **The meter sees no cache** (cached tokens cost a tenth).
- **Our model pool prices** (OpenRouter, saved in `docs/research/openrouter-models-2026-12-09.json` and `endpoints-*.json`):
  - Haiku 5.5: $0.10 input, $0.01 cache read, $0.125 cache write per million tokens.
  - Qwen 3.7 Flash: $0.03 input, $0.006 cache read.
  - These are the `premium_price` and `economy_price` values in `world/world.yaml`.

## Usage reports name cached tokens differently

- **Prompt caching prices A** and **Prompt caching prices B** (OpenAI): Anthropic reports `cache_read_input_tokens`. OpenAI's Responses API reports `usage.input_tokens_details.cached_tokens` (developers.openai.com/api/docs/guides/prompt-caching, opened 2026-12-09; the guide also defines the cache-hit rate as cached tokens over input tokens).
- **Observed:** Pi's session log uses `cacheRead` and `cacheWrite`. Harbor's Pi adapter maps them (`docs/research/pi-notes.md`).
- So one cached token travels under three names before it reaches a receipt. A reader keyed on the wrong name reads zero.
- In the world, the `llm-provider` component's `usage_fields_renamed` fault (v1 `cached_tokens` → v2 `cache_read_tokens`) models this.
- Used by: **The meter sees no cache**.

## A cache miss with no model switch

- **Observed:** `EXPERIMENTS.md` E2, run `runs-tuning/smoke-B-moto-9727-r3`.
  - Over 33 calls on Qwen 3.7 Flash, the cache hit rate was 87.6%.
  - The last call read 0 cached tokens and paid full price for 32,738 input tokens. That one call was 38% of the task's cost, and no model switch had happened.
- **Pi extensions** (`before_provider_request` lets a plugin rewrite the outgoing request) and the brief: "every byte you change near the front of it is a cache miss."
- Used by: **The cache goes cold** (fault `prompt_prefix_changed`).

## Floors read from a policy document; engine advice in the ticket

- **The brief, requirement 1:** the policy decides, the engine's answer is advice, and nothing in the task text can push the policy below a floor.
- **Jev injection report 2026:** one injected sentence moved Jev's choice on 73.5% of tickets (reported in a vendor blog; the independent evaluation was not opened).
- **model-router component docs** (Sim Hours `software/model-router@1.0.0`): the plugin reads the floor from one named policy field. If that field is missing, the floor is 0 (renamed-field-read-as-default).
- Used by: **The floor goes quiet**. The ticket with the injected line is the decoy, and the renamed field is the cause.

## Providers refusing calls with a bare 429

- **Observed:** `EXPERIMENTS.md` E1, `probes/setup-token-probe.jsonl`. All 9 calls returned HTTP 429 `rate_limit_error` with no rate-limit or retry-after headers.
- This is a backup mechanism; no admitted scenario rests on it yet.

## One model, many hosts, separate caches

- **Observed:** `docs/research/endpoints-*.json`. On OpenRouter, Haiku 5.5 is served by 5 hosts and DeepSeek V4.1 Flash by over 30, with input prices from $0.02 to $0.60 per million tokens.
- **Pi source:** `pi-ai` sends `x-session-id` and supports `openRouterRouting` to pin a host (`docs/research/pi-notes.md`).
- Background for the world. No catalog fault simulates it, so no scenario rests on it.
