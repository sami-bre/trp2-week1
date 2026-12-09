# Pi and Harbor: what the source says

Read on 2026-12-09 from the published packages (not run yet unless a line says so). Versions: `@earendil-works/pi-coding-agent@1.8.0`, `@earendil-works/pi-ai@1.8.0`, `harbor` 0.28.0.

## Prompt caching through OpenRouter (`pi-ai/dist/api/openai-completions.js`)

- Pi sets `cacheControlFormat = "anthropic"` only when `provider === "openrouter"` and the model id starts with `anthropic/` (line ~1229). Then it adds `cache_control: {type: "ephemeral"}` to the system prompt, the last tool, and the last conversation message (`applyAnthropicCacheControl`, lines ~741–802).
- **So Haiku 5.5 (A) gets explicit cache breakpoints. Qwen 3.7 Flash (B) does not.** B gets only whatever caching Alibaba does on its own (its page lists a cheaper "cache read 5m" price for explicit caching, which Pi will not trigger). Check B's `cacheRead` in the smoke run.
- `cacheRetention === "none"` turns the markers off. `"long"` asks for a 1-hour TTL where supported.

## Keeping calls on one upstream host

- `model.compat.openRouterRouting` is copied into the request as OpenRouter's `provider` field (line ~671). This is how to pin a host, for example `{"order": ["anthropic"], "allow_fallbacks": false}`. It is set per model in Pi's `models.json`.
- For OpenRouter, Pi sends `x-session-id: <session id>` when `compat.sendSessionAffinityHeaders` is on (line ~483). That asks OpenRouter to keep a session on one host. Still to check: is it on by default, and does OpenRouter honour it?

## Harbor's Pi adapter (`harbor/agents/installed/pi.py`)

- Installs Pi with `npm install -g @earendil-works/pi-coding-agent@<version>` inside the task container. We pin `--ak version=1.8.0`.
- Runs `pi --print --mode json --session-dir ... --provider <p> --model <m> [--extension ...]`. A model name `openrouter/qwen/qwen3.7-flash` becomes provider `openrouter`, model `qwen/qwen3.7-flash`.
- Extensions are passed with `--extension <path>`. Harbor itself uses this for `max_turns`. This is where our plugin gets loaded.
- After the run, it reads Pi's session events and sums per-call usage: `input`, `output`, `cacheRead`, `cacheWrite`, `reasoning`, `cost.total`. These are the provider-reported numbers that `runs/` and `traces/` need.
- API key: we pass `--env-file .env --ae 'OPENROUTER_API_KEY=${OPENROUTER_API_KEY}'`. Harbor fills the `${...}` template from the env file when the run starts (`harbor/utils/env.py: resolve_env_vars`), so the job config holds the template, not the key. Checked after each run with a grep for the key value.
