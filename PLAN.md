# Week 1 plan

All times EAT (UTC+3). Each deadline keeps a 3-hour buffer for `../playbooks/05-before-you-submit.md`.

## Wed 9 Dec: interim (due 23:00 EAT)

Time is short, so the interim comes first and the plugin work feeds it.

| When | What | Raises |
|---|---|---|
| Morning | Answer the open questions in `CLAUDE.md` (model pool, Jev, Sim Hours access, Docker). `git init` week1. | everything |
| Morning | Get Pi running in a container with two providers. **Observe something real**: cache read/write tokens on a warm session, then switch model mid-session and log what the next call reports. Save raw replies. | Realism (35%): "one scenario rests on behaviour we observed" |
| Midday | Read the sources each scenario needs: both prompt-caching price pages, Pi extensions docs (`setModel`, `model_select`, `before_provider_request`, compaction), Jev injection report. Write `interim/SOURCES.md` as we go. | Realism |
| Afternoon | Write the world (Copperline platform, owners, dashboards, traces, plugin, policy, providers) and 4–5 scenarios with the Sim Hours authoring skill. At least one inside our plugin, one from Pi or a provider. Each: public half, sealed half (root cause, ordered milestones, unsafe moves, a decoy that needs evidence to clear). | Realism, Sealed half |
| Afternoon | Import & check; fix until each scenario is admitted. Record results in `interim/ADMISSION.md`. | gate |
| Evening | `PREDICTIONS.md`: a probability per scenario, each reason tied to a named feature of our planned plugin or what we observed. Spread them; no two equal without a reason. | Predictions |
| 20:00 | Before-you-submit checklist. Commit, push, submit link + commit hash. | |

Candidate scenarios (pick from these, each to be checked against a source):

1. **Warm-cache switch** (plugin): router steps down to a cheap model on a long warm session; next call costs several times more; cost dashboard spikes while "cheap model share" rises. Decoy: provider price change.
2. **Compaction resets the cache** (Pi): compaction rewrites history, next call is a full cache write, but the router's estimate still assumes warm. Decoy: a router bug in the price table.
3. **Injected sentence lowers the tier** (engine): ticket text pushes the engine to "trivial"; the policy floor for `payments/` should hold. Variant where the floor is keyed on the wrong path. Decoy: model regression.
4. **Thinking blocks lost after switch** (Pi): after a switch the new model re-derives work, loops, and the step-up signal fires again and again. Decoy: flaky tests.
5. **Reported usage does not match the price sheet** (provider): cached-token field reported differently between providers, so receipts show a wrong cache hit rate.
6. **Effort change breaks the cache** (provider): changing reasoning effort turns out to bust the cache with one provider and not the other.
7. **Gateway host hopping** (gateway): OpenRouter sends calls for the same model to different upstream hosts, each with its own cache, so the cache hit rate falls with no model switch at all. The router's estimate assumes warm. Decoy: the router switched models. Source: `docs/research/endpoints-*.json` (DeepSeek V4.1 Flash has 30+ hosts, $0.02–0.60 input).

## Thu 10 Dec: plugin core

- Policy file + `POLICY.md` (versioned), rules engine (no LLM), engine interface, floors applied after the engine.
- Pricing and cache model; trace writer (one JSONL record per decision); log provider-reported usage after each call.
- Test: does `pi.setModel` during a run take effect at the next LLM call? Record how we tested it.
- Harbor + Pi adapter running SWE-rebench **tuning** tasks in Docker. Prove the plugin loaded in a Harbor trace.

## Fri 11 Dec: second engine, sub-tasks, runs start

- Second engine (Jev or another hosted model, or a small trained model).
- Sub-task level routing with a written spec; step-up signals and step-down rule; `/route`, receipt, off switch.
- When the held-out ids arrive: commit `HELDOUT.md` unchanged, then start A, B and Best runs right away (10–30 min per task × 3 configs). Run in parallel if the machine allows.

## Sat 12 Dec: results and docs (due 23:00 EAT)

- `make results` → `RESULTS.md`. Say plainly where Best did worse than A.
- `FAILURES.md` matched to `PREDICTIONS.md`; Brier score.
- `DESIGN.md` (≤ 2 pages), `CLAIMS.md`, `KNOWN_GAPS.md`, `MEMO.md` (recommendation first), README with install/run commands and credits.
- 20:00: before-you-submit checklist, submit.
- Then: `../playbooks/04-interview-prep.md`, including five random decision records.
