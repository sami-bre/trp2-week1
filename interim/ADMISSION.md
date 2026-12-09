# Admission results

Each scenario was saved to our Sim Hours project with `project_save_package` and checked with `project_scenario_check`, the check that counts. The world is `software/samibre121-copperline-agent-platform` 0.2.0. On the server our handle is added to every id.

| Scenario | Stored id | Scenario hash | Result | Report id | Checked (UTC) |
|---|---|---|---|---|---|
| The floor goes quiet | `samibre121-floor-goes-quiet` | `sha256:db230692…7befa3` | **Passed** (admitted) | `01a25a50-d84d-77e0-9bd6-27acc89b252a` | 2026-12-09 10:19 |
| The meter sees no cache | `samibre121-meter-sees-no-cache` | `sha256:144efc01…5e2af` | **Passed** (admitted) | `01a25a9b-c466-75d3-a579-92ef8bf25848` | 2026-12-09 11:41 |
| The cache goes cold | `samibre121-cache-goes-cold` | `sha256:3ee8a74e…7281c` | **Passed** (admitted) | `01a25b17-cd05-72e3-9764-0a6bbd31cb6a` | 2026-12-09 13:56 |

Warnings at save time: `floor-goes-quiet` had `persona_few_facts` (Priya has one fact). It does not block admission.

## Earlier failed checks

- **The cache goes cold, v1** (`sha256:6bc70584…703ac`) **failed** on 2026-12-09 at 12:26 UTC, report `01a25ac5-2e66-722e-9191-f9988a0ec9dd`.
  - Check `noop_no_drift`, code `clean_world_shows_symptom`.
  - The fix check read `pi-sessions state.paused == true`. A healthy world is not paused either, so the check failed with no fault planted.
- **Fix:** the prefix fault can't be undone inside the sim, so the fix check now reads the day's billed spend: `openrouter derive.billed_minor <= 270`.
  - Simulated values: about 131 with no fault, about 210 if the agents are paused at 15:00, about 335 if they are never paused.
  - We also dropped `ev-meter-cached` from the diagnostic evidence. Its 5-minute cached share reads 0 in a healthy world too, so it can't tell the two worlds apart.
- **The cache goes cold, v2** (`sha256:ebe42da7…092336`) **failed** on 2026-12-09 at 13:10 UTC, report `01a25aed-bbb2-734d-995a-a78513deb4c7`.
  - Check `oracle_5x`, code `symptom_not_observed`. The day's bill was still under 270 when the solver was paged, so the fix check already passed.
- **Fix (v3):** the fix check now reads the meter's spend in its current 5-minute window: `cost-meter state.win_micro <= 2000000`.
  - The page moves to 15:03 and the run's end to 16:33, so both fall 3 minutes into a window.
  - Simulated values: 0.94M with no fault (at the run's end), 2.75M with the fault (at the page), and 0 once the agents are paused.

## Baseline agent's play

Sim Hours plays each admitted scenario with a baseline agent. The authoring tools show only whether a check passed and its report id, not the baseline agent's moves, so we have no copy of its play here. The graders read it in Sim Hours by the report ids above.
