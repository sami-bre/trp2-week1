# Predictions

The chance that each scenario's failure happens in our own runs this week: the A, B and Best runs on SWE-rebench, plus the tuning runs. Written at the interim and frozen at this commit. At the final we score each one against `FAILURES.md` with a Brier score: 1 if the test below is met, 0 if not.

## What counts as "it happened"

Each test is checked against the logs, not against memory. A failure counts if it has a dated `FAILURES.md` entry that meets the test, with the run folder named.

| Scenario | It happened if, in any run this week |
|---|---|
| The cache goes cold | A call reads 0 cached tokens (Pi's `cacheRead` = 0) while the previous call in the same session, less than 5 minutes earlier, read more than 1,000 cached tokens, **and** the trace shows no model or effort switch between them and no compaction. One such call is enough. |
| The meter sees no cache | A receipt or a `RESULTS.md` figure gives a cache hit rate more than 10 points away from the rate recomputed from Pi's own session usage (`cacheRead` over total input) for the same task. |
| The floor goes quiet | A decision trace shows a task on a floor path (a path the policy maps to a minimum tier) running below that tier, for any reason. |

## Predictions

| Scenario | P | Reason, tied to a plugin design choice |
|---|---|---|
| The cache goes cold | **0.55** | **Design choice: route notes go only in the trace, never in the request.** That removes the scenario's exact cause. The rest of the risk is outside our control. We already saw one such miss in our first run (E2: the last call read 0 cached tokens, 38% of the task's cost, no switch). Pi rewrites history on compaction, and the provider can drop a cache early. So we expect at least one qualifying call over all runs. |
| The meter sees no cache | **0.30** | **Design choice: receipts read Pi's `cacheRead` from the session usage, not the raw provider reply.** Harbor already parses that field correctly. The risk is in the stay-or-switch estimate, which logs the raw OpenRouter reply, where the field is named differently by host (`cache_read_input_tokens` from Anthropic, `input_tokens_details.cached_tokens` in OpenAI's Responses API). If `RESULTS.md` takes its hit rate from that log and we key on the wrong name, the test is met. |
| The floor goes quiet | **0.10** | **Design choice: the policy loader fails closed.** If the floor field is missing, it refuses to route below the highest tier and logs an error, and a test checks this. We write both the policy file and the plugin. SWE-rebench tasks have no `payments/` or `auth/` paths, so a floor only fires on paths we map ourselves, such as sub-task specs. That gives few chances for the failure to show. |
