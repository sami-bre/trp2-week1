# Sim Hours: what the authoring server told us

Read 2026-12-09 through the `swan-author` MCP server (`https://swan.10academy.org/api/mcp/author`).

## Our project (`project_status`)

- Assignment "Week 1 Interim: A World Where Routing Fails", domain `software`, due `2026-12-09T20:00:00Z`.
- **`project_submit` counts against our attempts: 2 submissions left.** Checks do not count.
- Checklist to go green: world compiles, is in the `software` domain, has observability, has at least 6 components; at least 3 scenarios admitted (max 10); every admitted scenario has a complete sealed half.
- Requests are limited to 64 KB.
- Order: `world_validate` → `world_save_draft` (or `project_save_package`) → `scenario_save_draft` per scenario → `project_scenario_check` + `project_scenario_check_status` → `project_status` → `project_submit`.
- `scenario_check` is "Import & check": it previews files and runs the six admission checks. Only `project_scenario_check` on a stored scenario counts toward the project. Re-checking identical files that already failed is refused at once.

## File format

A package is `world.yaml` plus, per scenario, `scenarios/<id>/scenario.yaml` (public half), `sealed.yaml` and `rubric.yaml`. `scenario_sealed_template` gives a worked example:

- `sealed.yaml`: `faults` (id `flt-<hex>`, target component, a catalog `mechanism`, params, `inject_at`), `answer_key` (root causes as component + mechanism, milestones with evidence ids, diagnostic evidence, **decoy evidence**, **unsafe action ids**, containment and fix checks), `oracle.actions`.
- `rubric.yaml`: weights (milestone, root, root_close, contained, fixed, unsafe), penalties for decoy / restraint / unsafe, tiers, near misses, and an `oracle_trajectory` of tool calls that must match `oracle.actions`.
- Score per play: milestones found + root cause (or close) + contained + fixed − unsafe actions.

## We cannot author components (`can_author: false`)

Worlds must use published components and built-in units, and **every fault must be one of their listed mechanisms**. Published components made for this week (all `software/*@1.0.0`, published 2026-12-07):

| Component | Faults it can plant | Observables |
|---|---|---|
| `model-router` | `fallback_ignores_floor`, `per_process_budgets`, `policy_field_renamed` (floor read as default) | `routing` dashboard, `router_log`, `router_429_log`, `below_floor`, `fallbacks`, `provider_429s` |
| `llm-provider` | `model_retired`, `overloaded`, `rate_limit_cut`, `slow_responses`, `usage_fields_renamed` | `provider_log`, `provider_errors`, `rate_limited`, `requests_ok`, `server_errors`, `spend_minor`, `status` dashboard |
| `task-runner` | retry-storm, backlog-from-traffic-spike (3 faults) | 4 observables |
| `usage-meter` | renamed-field-read-as-default, duplicates-on-retry (2 faults) | 4 observables |

`model-router` props include `floor_paths`, `floor_tier`, `fallback_respects_floor`, `budget_scope`, `policy_field`, three model tiers. `llm-provider` props include tier prices, `cached_price_bp` (cached input as a share of the input price, default 1000 = 10%), `rpm_per_key`, `api_version`.

Useful built-in units: `cache` (`evicted-under-memory-pressure`, `cached-result-outlives-recompute`, `injected-text-persisted`, ...), `gateway` (`slow-upstream`, `upstream-5xx-burst`), `gate` (`gate-bypassed-by-mislabelled-source`), `external_api` (`provider-rate-limit`, `credential-revoked`, ...), `dashboard`, `chat`, `knowledge_base` (`outdated-runbook`), `audit_log`.

**No mechanism simulates the cost of a switch on a warm prompt cache, host hopping, or compaction.** Our planned S1, S2 and S4 must be re-cast onto the mechanisms above, or kept as the real-world story behind a listed mechanism.

## Not yet known (server returned timeouts, then 502)

- Where to get the authoring skill. `world_agent_pack` returns "the authoring skills and AGENTS.md" but needs an existing world id.
- The full `task-runner` and `usage-meter` interfaces.
- The text of the six admission checks.
