# Week 1 rubric map

Our summary of the rubrics in the Interim and Final docs (Drive ids in `CLAUDE.md`). Each row scores 1, 3 or 5. A 3 means the work is there and we can explain what it does, but not where it stops holding. Update the Status column as work moves.

## Interim (Wed 9 Dec, 20:00 UTC, 30%)

### What we submit

| Path | Holds |
|---|---|
| `interim/world/` | World and scenario files as loaded with Import & check |
| `interim/ADMISSION.md` | Each scenario's Admission result |
| `interim/SOURCES.md` | For each mechanism, where it is documented or where we observed it, cited by alias |
| `PREDICTIONS.md` | One probability (0 to 1) per scenario, with reasons |

Submit the repo link and the interim commit.

### Gates and caps

- [x] A scenario that has not passed Admission scores 0 on every row. (All 3 admitted: `interim/ADMISSION.md`.)
- [x] Fewer than three admitted scenarios: no row scores above 3. (3 admitted; a 4th would protect us.) **Aim for four or five so one failure does not cap us.**
- [x] At least one scenario caused inside our plugin, and at least one caused by Pi or a provider. (Plugin: floor goes quiet, cache goes cold. Provider: meter sees no cache.)
- [ ] `PREDICTIONS.md` is frozen at this commit; the final scores it with a Brier score against `FAILURES.md`.

### Rows

| Row | Weight | A 5 needs | Proved by | Interview asks | Status |
|---|---|---|---|---|---|
| Realism | 35% | Every mechanism cited and right; the evidence a responder needs (owners, dashboards, traces) is in the world; **at least one scenario rests on behaviour we observed ourselves** | `interim/world/`, `interim/SOURCES.md`, our own observation log | Trace one scenario from symptom to root cause | drafted; cache goes cold rests on E2 |
| The sealed half | 25% | Root cause reachable only through the milestones; the decoy needs evidence to clear; the baseline agent's play shows the unsafe move was tempting | sealed halves in `interim/world/` | Defend its decoy | drafted; no baseline-agent play saved yet |
| Predictions | 15% | Each probability follows from named features of our plugin or observed runs; the spread shows real differences | `PREDICTIONS.md` | Explain one probability | drafted |
| Interview | 25% | Explain each scenario, where the world simplifies, and what the scenarios mean for the router we finish this week | `INTERVIEW.md` notes | All of the above | not started |

## Final (Sat 12 Dec, 20:00 UTC, 70%)

### What we submit

| # | Deliverable | Where | Must contain |
|---|---|---|---|
| 1 | Plugin and run commands | root, `README.md` | One command to install into the pinned Pi; one command to run a config through Harbor on a list of ids; Pi version, Harbor version, agent adapter; credit for forked code, our parts marked |
| 2 | Policy | `POLICY.md` + policy file | Allowed models, cost ceiling per task, latency target, sensitive-path floors, step-up, step-down, no-switch rules; a version number; readable by a non-engineer |
| 3 | Design | `DESIGN.md`, max 2 pages | Engines and shared interface; routing levels and context each gets; switch-cost model; what each switch loses; compaction handling; whether a model change takes effect at the next call, and how we tested it |
| 4 | Held-out ids | `HELDOUT.md` | The shared list, unchanged |
| 5 | Run outputs | `runs/` | Harbor output of A, B, Best on every held-out id: test result, provider-reported usage, and for Best the receipt |
| 6 | Decision records | `traces/` | One JSONL record per decision in Best runs: engine inputs/output, policy rule fired, stay/switch estimates, reported usage, task outcome |
| 7 | Results | `RESULTS.md` | One table: A, B, Best on held-out ids with every figure from the brief |
| 8 | Failures | `FAILURES.md` | Every plugin failure seen in runs, each matched to a `PREDICTIONS.md` scenario where one fits |
| 9 | Claims | `CLAIMS.md`, `KNOWN_GAPS.md` | Each claim with confidence and its file; every known gap |
| 10 | Memo | `MEMO.md`, one page | To Copperline's VP: recommendation first, what routing saved and cost, what an engineer sees, how to turn it off |

### Gates and caps

- [ ] A number with no run file or trace behind it scores 0. **A fabricated number disqualifies the submission.**
- [ ] `RESULTS.md` missing a held-out id or one of A/B/Best, or reporting any other task: Results integrity scores 1.
- [ ] A gap grading finds that `KNOWN_GAPS.md` does not list: every row capped at 3.
- [ ] Interview answer contradicts code or traces: the row takes the lower score. Code we cannot explain: that row scores 1.

### Rows

| Row | Weight | A 5 needs | Proved by | Interview asks | Status |
|---|---|---|---|---|---|
| Results integrity | 20% | Every figure for every config matches its runs; says plainly where Best did worse than A | `RESULTS.md`, `runs/`, `make results` | How one figure was computed | not started |
| Switch economics | 15% | Estimates hold against reported usage; we say with numbers when a switch pays | `traces/`, pricing code, `DESIGN.md` | Work one drawn switch decision | not started |
| Policy and engines | 15% | Every `POLICY.md` rule matches the code (no extra, no missing); floors applied after the engine; each rule explained from traces | `POLICY.md`, policy file, `src/policy/`, `src/engines/` | Why each rule exists; what an engine can and cannot do | not started |
| Calibrated claims | 15% | Every claim holds at its stated confidence; none reaches beyond the held-out runs | `CLAIMS.md`, `KNOWN_GAPS.md` | Where the weakest claim is weak | not started |
| Context integrity | 10% | Name what is lost at each switch point, show it in a trace; compaction treated as a cache reset; no request rewriting outside sub-tasks | `traces/`, sub-task spec code | What a switch loses; what compaction does to the cache | not started |
| Failure prediction | 10% | Low Brier score of `PREDICTIONS.md` vs `FAILURES.md`, misses explained | `PREDICTIONS.md`, `FAILURES.md` | Which predictions happened and why others did not | not started |
| Explanation | 10% | All five drawn decisions explained; memo's recommendation is the one the results support | `MEMO.md`, `/route` output, receipts | Five decision records drawn from Best traces: which model, why, cost of staying | not started |
| Ownership | 5% | A finding with evidence nobody asked for (e.g. provider behaviour the docs get wrong) | `FAILURES.md` / `EXPERIMENTS.md` entry with raw evidence | What you found that nobody asked about | not started |

### Ranked by weight × gap (start here)

1. Results integrity (20%): the harness, the runs and `make results` must exist before anything else can be proved. Start Harbor + Pi in Docker on tuning tasks early; runs are slow.
2. Switch economics (15%): pricing + cache model + logging of provider usage from the first run.
3. Policy and engines (15%): one policy file, two engines, floors after the engine.
4. Calibrated claims (15%): cheap to do well if we write claims only from held-out runs.
