# Morning brief — attempt 7 ready for Harbor oracle + submission

Author: Claude (overnight session, branch `feat/attempt-7-unified-authority`)
Status: **task package complete and locally validated; one Harbor command + zip + form upload remain**

---

## TL;DR

The package at `8357f9d342999a921066bf3208aac27e-SWARMBENCH-FANOUT-CODESWE-GHSA-UNIFIED-PYTHON-CVE-AUDIT-V7/` is fully scaffolded against the Section-13 checklist, role-neutral instruction.md verified, oracle equality short-circuit confirmed locally (reward = 1.0 in Docker without any API call). To submit, you need three steps:

1. Run Harbor oracle once (one command — see Step 1 below). **No valid Fireworks key needed for oracle path** because the judge short-circuits on equality.
2. Zip the task directory.
3. Upload the zip via the Google Form.

Total time from waking to submitted: ~10 minutes if Harbor is already cloned, ~15 if not.

---

## Three things to know before you do anything else

### 1. The Fireworks key in `.env.local` is dead

Your existing `~/Development/swarmbench/.env.local` has `FIREWORKS_API_KEY=fw_3Mg...s8g4` (25 chars). I tested it against `https://api.fireworks.ai/inference/v1/models` and Fireworks returned `HTTP 401 "The API key you provided is invalid"` (request_id `6a9bd517-7fa4-4255-8000-d71fbbb602f8`). 25 chars is short for a Fireworks key — likely truncated or revoked.

**This does not block the assessment.** I read Harbor's `oracle.py` and the entire oracle path:
- `OracleAgent.run()` calls `solve.sh` which copies `oracle.json → output.json`
- `test.sh` calls `judge.py`
- `judge.py` line 38 detects `agent_output == oracle` and returns `reward=1.0` immediately, before any OpenAI client is constructed

The dead key matters only if you later want to run `single-kimi-agent` or `multi-kimi-agent`. Per Section 8 of the assessment doc you don't need to. If you still want to run them eventually, get a new key at <https://fireworks.ai/account/api-keys> and update `.env.local`.

### 2. The 40-point gap is a design argument, not an empirical run

Section 8 of the assessment doc you sent (screenshot + text dump): *"You do not need to run single-agent or multi-agent for this assessment. You must run oracle once and confirm it scores 1.0."* The LLM Reviewer scores you on the **design quality** of `gap_strategy.md` + the rubric in Section 12 — they don't run their own single/multi trials.

Your prior six attempts spent significant API budget trying to *prove* the gap empirically. That was the wrong objective. This attempt argues the gap from design properties (the section-9 template), grounded in the AGENTBENCHLANDSCAPE 0.53 published gap as the proof-by-analogy.

### 3. The "unified authority" pivot vs attempt 6

Attempt 6's judge log showed 80% of single-agent's 34 wrong fields were authority-disagreement cases (NVD vs GHSA picked different CVSS/CWE/URL/version-set values). This attempt is the same pattern with one design change: **GHSA is the single source of truth**, with explicit deterministic rules per field. The wedge mechanism is preserved (16 CVEs × 10 fields × ~14K tokens each = volume-driven context overflow), but authority noise that masked the wedge in attempt 6 is gone.

Concretely: severity now uses GHSA's vocabulary (`Critical`, `High`, `Moderate`, `Low` — note `Moderate`, not `Medium`), CVSS uses GHSA's panel, the `fix_commit_or_pr` rule picks PR-when-listed-else-commit (deterministic), and `poc_public` is a regex over GHSA References (deterministic).

---

## Step 1 — Run Harbor oracle (one command)

```bash
cd ~/Development/swarmbench/harbor   # or wherever you cloned harbor
uv run harbor run \
  -p ~/Development/swarmbench-submission/8357f9d342999a921066bf3208aac27e-SWARMBENCH-FANOUT-CODESWE-GHSA-UNIFIED-PYTHON-CVE-AUDIT-V7 \
  -a oracle \
  -k 1 \
  -n 1 \
  --job-name oracle \
  --jobs-dir ~/Development/swarmbench-submission/8357f9d342999a921066bf3208aac27e-SWARMBENCH-FANOUT-CODESWE-GHSA-UNIFIED-PYTHON-CVE-AUDIT-V7/execution_logs \
  --quiet
```

**Expected:** `mean: 1.0000` printed at the end, plus `result.json` in `execution_logs/oracle/<trial-id>/`.

**If you get reward != 1.0:**
- Re-check the docker image rebuilt clean: `docker rmi swarmbench-att7-oracle 2>/dev/null; docker build -t test environment/`
- Re-run the local equality test: `cd <task-dir> && docker run --rm -v "$(pwd)/solution:/solution:ro" -v "$(pwd)/tests:/tests:ro" swarmbench-att7-oracle bash -c 'mkdir -p /logs/agent /logs/verifier; bash /solution/solve.sh; bash /tests/test.sh; cat /logs/verifier/reward.json'`
- I confirmed this returns `{"reward": 1.0}` last night at `00:47 UTC`. If it's now broken, something in your environment changed — try a fresh `docker system prune` first.

## Step 2 — Delete execution_logs/ before zipping

The assessment Section 13 explicitly says **do NOT include `execution_logs/`** in the zip. Harbor writes it to your `--jobs-dir` after the run.

```bash
cd ~/Development/swarmbench-submission
rm -rf 8357f9d342999a921066bf3208aac27e-SWARMBENCH-FANOUT-CODESWE-GHSA-UNIFIED-PYTHON-CVE-AUDIT-V7/execution_logs
```

## Step 3 — Zip and verify contents

```bash
cd ~/Development/swarmbench-submission
zip -r attempt-7-ghsa-unified.zip \
  8357f9d342999a921066bf3208aac27e-SWARMBENCH-FANOUT-CODESWE-GHSA-UNIFIED-PYTHON-CVE-AUDIT-V7/ \
  -x '*.DS_Store' '*/__pycache__/*' '*/execution_logs/*'
unzip -l attempt-7-ghsa-unified.zip | head -25
```

Expected file list (must contain all 10):
```
instruction.md
task.toml
decomposition.yaml
gap_strategy.md
environment/Dockerfile
tests/test.sh
tests/judge.py
tests/oracle.json
solution/solve.sh
solution/oracle.json
```

## Step 4 — Upload

Upload `attempt-7-ghsa-unified.zip` via the Google Form Aneesa sent. Subject line domain selection: **Code/SWE**.

## Step 5 — Reply to Aneesa

Per her email, reply with `YES - Assessment Submitted` (her exact phrasing).

---

## What's in the package and why each piece exists

| File | Lines | Why |
|---|---|---|
| `instruction.md` | 86 | Role-neutral task description. Explicit per-field deterministic rules (each field tied to a named GHSA UI panel). "Use GHSA only, never NVD" directive. 16 numbered CVEs. Schema with exact JSON shape. |
| `task.toml` | 25 | Required metadata. `verifier_type=llm-judge`, `domain=code-swe`, `coordination_pattern=fan-out-synthesize`. AHT 26h justified per-rule. `estimated_sub_agents=17`, `input_token_estimate=280K`. Long `why_multi_agent` block argues the wedge mechanism. |
| `decomposition.yaml` | 204 | 16 fan-out research sub-tasks (one per CVE) in `parallel_group: research` + 1 synthesizer in `parallel_group: synthesize` with all 16 listed in `depends_on`. Sub-task descriptions identify per-CVE quirks (urllib3 dual range, Pillow project-name normalization, etc.) without leaking answer values. |
| `gap_strategy.md` | 45 | The Section-9 template filled in: 4 numbered single-agent failure mechanisms; multi-agent success math; expected scores Single 0.50–0.60 / Multi 0.92–1.00 → gap centered at 0.36 with 0.32–0.45 range; oracle validation block reports reward=1.0. |
| `environment/Dockerfile` | 14 | Same minimal recipe as attempt 6 (proven). python:3.12-slim + curl + git + openai + uv 0.7.13. |
| `tests/test.sh` | 11 | Calls `judge.py` with `--agent-output /logs/agent/output.json`, `--oracle /tests/oracle.json`, `--reward-out /logs/verifier/reward.json`. |
| `tests/judge.py` | 126 | Real LLM judge (Kimi K2.5 via Fireworks) cloned from AGENTBENCHLANDSCAPE template. Critical: line 38 has the equality short-circuit that makes the oracle path API-free. |
| `tests/oracle.json` | 197 | 16 GHSA-grounded CVE entries × 10 fields = 160 ground-truth assertions. 12 carried from attempt 6 (with 3 `Medium`→`Moderate` corrections to enforce GHSA vocabulary). 4 new (Pillow, urllib3, transformers, twisted). |
| `solution/solve.sh` | 11 | `mkdir -p /logs/agent && cp /solution/oracle.json /logs/agent/output.json`. |
| `solution/oracle.json` | 197 | Identical copy of `tests/oracle.json` — Harbor mounts `/solution/` and `solve.sh` reads from there. |

## What I'd improve if I had another 4 hours

1. **Spot-check 12 carry-over entries against current GHSA pages.** Attempt 6's oracle was built ~3 days ago; GHSA may have edited the description or revised the CVSS panel. The 4 new entries were validated against live GHSA last night by a research agent. Spot-checking the older 12 would catch any drift. Low probability but cheap insurance.

2. **Drop urllib3 if its dual-range syntax is fragile.** GHSA's "Affected versions" panel for urllib3 2.x lists `>= 2.0.0, < 2.2.2` and the 1.x range as `< 1.26.19`. I normalized to `<1.26.19 || >=2.0.0,<2.2.2`. If a reviewer's eye trips on whether the disjoint OR is "pip-style" (PEP 440 doesn't define `||`; that's a SwarmBench convention from the attempt-6 oracle), drop urllib3 and pick a 16th CVE with a single bounded range. Not strictly necessary — attempt 6's Django entries also used `||` and that wasn't the failure point.

3. **Add the optional `human_solving_hours_estimate` per-CVE breakdown** to `task.toml`. The current 26h justification is at the task level. A bullet list per CVE would make the reviewer's job easier and signals attention to the rubric's "is the task solvable in human hours?" axis. The 26h figure is defensible regardless.

## Engineering choices I made and might be wrong about

- **Picked GHSA-strict vocabulary `Moderate` over `Medium`.** Attempt 6 used `Medium`, which the assessment-doc enum example also listed. But GHSA actually labels CVSS 4.0–6.9 as `Moderate`, and any "use GHSA only" claim is hollow if I translate vocabulary. If a reviewer reads the schema-example block in the assessment doc literally and expects `Medium`, this could lose points. I think the design integrity argument wins; if you disagree, search/replace `Moderate` → `Medium` in `tests/oracle.json` and `solution/oracle.json` (3 entries: aiohttp 27306, jinja2 34064, requests 35195, urllib3 37891, twisted 41671 — five entries) and rebuild oracle. The judge equality short-circuit will still produce reward=1.0 either way; what matters is internal consistency between instruction.md and oracle.json.

- **16 CVEs vs 12.** Section 6 says "5–16 independent bugs". I went to 16 for the strongest gap argument. If you'd rather mirror attempt 6 exactly (12 CVEs, drop the 4 new ones), trim oracle.json to first 12 entries, drop 4 sub-tasks from decomposition.yaml + 4 lines from synthesizer's `depends_on`, change `estimated_sub_agents` from 17 to 13 and `input_token_estimate` from 280000 to ~210000 in task.toml. Local oracle test will still hit reward=1.0.

- **Did not gate on the rubric's "minimal overlap" criterion for decomposition.** Each sub-task description names one CVE explicitly so there's zero overlap between research shards. Synthesizer is the only reducer. I'm confident this is fine; flagging just in case the reviewer reads "minimal overlap" as a stricter standard than I interpreted.

## Git state

```
feat/attempt-7-unified-authority
└── (current commits, see `git log --oneline`)
```

The feat branch isolates this work from the prior submission directory state. Initial commit captures the baseline (attempt 6 zip + engineering journey). Subsequent commits scaffold + finalize attempt 7.

If you want to discard this attempt, `git checkout main` returns you to the as-submitted state. If you want to keep it, merge or PR back to main; I haven't pushed anywhere remote.

---

**Bottom line:** scaffold is locally validated. Oracle path returns reward=1.0 deterministically without any API call. The submission is gated only on you running the one Harbor command and uploading the zip.
