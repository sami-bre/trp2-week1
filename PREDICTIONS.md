# Predictions

The probability that each scenario's failure happens in our own runs this week, the A, B and Best runs on SWE-rebench. Written at the interim and scored against `FAILURES.md` with a Brier score at the final.

| Scenario | P | Reason |
|---|---|---|
| The cache goes cold: something near the front of the prompt changes between calls, and cache hits drop with no model switch | **0.55** | We already saw one such miss in our first run (E2: the last call read 0 cached tokens, 38% of the task's cost). Our plugin will add routing information to requests. Unless it stays out of the system prompt, it changes the prefix. Pi's own compaction also rewrites history, which looks the same in the usage data. |
| The meter sees no cache: our receipts or cost estimate read the wrong cached-token field and report a cache hit rate that is wrong | **0.30** | Three field names are in play: `cache_read_input_tokens` (Anthropic), `cached_tokens` (OpenAI-style via OpenRouter) and `cacheRead` (Pi). Our receipt code will read Pi's session usage, which Harbor already parses correctly, so the risk comes mainly from reading the raw OpenRouter responses we plan to log. A provider changing its default API version during the week is unlikely. |
| The floor goes quiet: a floor-path task runs below its tier floor because the plugin reads the floor from the wrong place | **0.10** | We write both the policy file and the plugin, so a rename is in our own hands. We will add a test that fails if the floor field is missing. SWE-rebench tasks have no `payments/` or `auth/` paths, so a floor only fires on paths we map ourselves, such as sub-task specs. That gives few chances for the failure to show. |
