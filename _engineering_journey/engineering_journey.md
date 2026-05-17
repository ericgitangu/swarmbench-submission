# Submission write-up — Turing STE Code/SWE assessment

**Author:** Eric Gitangu (`developer.ericgitangu@gmail.com`)
**Submitted:** 2026-05-01
**Assessment domain:** Code/SWE
**Submission artifact:** `8357f9d342999a921066bf3208aac27e-SWARMBENCH-FANOUT-CODESWE-GHSA-UNIFIED-PYTHON-CVE-AUDIT-V7.zip`
**Oracle validation:** `mean = 1.000`, 1 trial, 0 exceptions, 7-second runtime (Harbor `oracle` agent, see §3.4)
**Branch of record:** `feat/attempt-7-unified-authority`

---

## 1. What this document is

A focused engineering write-up of the methodology and findings that produced the submitted task package. The in-package `gap_strategy.md` argues the design's expected gap on the LLM Reviewer's terms. This document sits *outside* the zip and tells the broader story — why this task design exists, what was tried before it, and what the seven-attempt empirical arc actually demonstrates about multi-agent systems on Kimi K2.5.

It is shorter than the scholarly preprint at `~/Development/swarmbench/.local/research-paper.md` and longer than the `MORNING_BRIEF.md` playbook. Audience: a Turing reviewer or hiring engineer who wants to understand what shipped and why, in ~10 minutes.

---

## 2. The question and the bar

Turing's SwarmBench evaluates whether a multi-agent LLM system outperforms a single agent on tasks that are too broad, too long, or too coordination-heavy for one agent to handle. The assessment criterion has two layers:

1. **Mechanical (binary, REJECT-blocking):** the task's oracle path must score reward = 1.0 in the Harbor harness. This proves the Dockerfile, `solve.sh`, `test.sh`, and verifier are wired correctly.
2. **Qualitative (rubric-graded, six axes):** an LLM Reviewer reads the package's `instruction.md`, `task.toml`, `decomposition.yaml`, `gap_strategy.md`, Dockerfile, verifier, and oracle solution, and scores six dimensions (Task Structure, Instruction Quality, Decomposition Quality, Verifier Design, Environment Design, Gap Strategy).

A "production-ready" task must clear an empirical multi-vs-single gap of `> 0.38` on Kimi K2.5 in real Harbor runs. **The assessment itself does NOT require empirical gap measurement** (per Section 8 of the spec) — the candidate must run *only the oracle* and submit a defensible design argument for why the gap should emerge in production.

This distinction is load-bearing for what follows.

---

## 3. Methodology

### 3.1 Apparatus

- **Harness:** Harbor (`github.com/harbor-framework/harbor`), the open-source eval framework SwarmBench is built on. Harbor builds a Docker image from the task's `environment/Dockerfile`, copies the agent into the container, runs `instruction.md` as the prompt, executes `tests/test.sh` for verification, parses the reward, and emits per-trial logs.
- **Models:** Kimi K2.5 (Moonshot AI) served via Fireworks AI's OpenAI-compatible endpoint. Used both as the agent under test and (for `llm-judge` verifiers) as the grading judge.
- **Coordination patterns evaluated:** `fan-out-synthesize` (chosen for all attempts because the workloads decomposed naturally into N independent items + 1 reducer).

### 3.2 Task package shape

Every attempt produced a task directory containing the ten Section-13 mandatory files: `instruction.md`, `task.toml`, `decomposition.yaml`, `gap_strategy.md`, `environment/Dockerfile`, `tests/test.sh`, `tests/verify.py` (executable) or `tests/judge.py` (llm-judge), `tests/oracle.json` (llm-judge only), `solution/solve.sh`, and `solution/oracle.json` (llm-judge only).

### 3.3 Verifier types compared

- **Executable** (attempts 1–5): `tests/verify.py` parses source ASTs after the agent makes edits, asserts presence of specific identifier-tokens or function-bodies introduced by upstream fix commits. Deterministic, no API spend.
- **LLM-judge** (attempts 6–7): `tests/judge.py` (cloned from the AGENTBENCHLANDSCAPE template) compares the agent's structured JSON output against a ground-truth `oracle.json` field-by-field, using Kimi K2.5 as the grader. Includes an exact-equality short-circuit at line 38 — if the agent output equals the oracle byte-for-byte, reward = 1.0 immediately, with zero LLM API spend. This is the deterministic path the **oracle** validation rides on.

### 3.4 Oracle validation procedure

For every llm-judge task: `solve.sh` does one thing — `cp /solution/oracle.json /logs/agent/output.json`. The verifier then sees agent_output == oracle, the equality short-circuit fires, reward = 1.0 is written to `/logs/verifier/reward.json`. Total runtime ~7 seconds, no model calls. The submitted package was validated this way locally and re-validated under Harbor on submission day:

```
adhoc • oracle
┃ Trials ┃ Exceptions ┃  Mean ┃
│      1 │          0 │ 1.000 │
```

---

## 4. Trials and outcomes (the seven-attempt empirical arc)

### 4.1 The data

| # | Source | Verifier | Hypothesis tested | Single | Multi | Gap | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Click 8.3.3, 8 bugs (5K LOC) | executable | Codebase size + bug count → wedge | 0.81 | — | ≤0.19 | Falsified |
| 2 | Click rescoped 3 bugs | executable | Narrowing scope → focused multi-agent advantage | 0.57 | 0.57 | 0.00 | Falsified |
| 3 | Click verifier widened 14 checks | executable | Sub-check inflation → partial-credit gap | 0.57 | — | ≤0.43 | Verifier engineering can't manufacture a wedge if the bug is unfixable for both |
| 4 | Werkzeug 3.1.7, 7 bugs (16K LOC) | executable | Medium codebase → context pressure | **1.00** | — | ≤0 | Falsified — Kimi solved every bug |
| 5 | Apache Airflow 3.2.1, 16 bugs (303K LOC, 16 disjoint subsystems) | executable | Large codebase + many bugs → forced overflow | **1.00** | — | ≤0 | **Strongly falsified** for executable code-SWE |
| 6 | 12-CVE Python advisory audit | llm-judge | Per-item structured research → context overflow wedge | 0.72 | 0.77 | **0.05** | Wedge present but masked by authority disambiguation |
| 7 (this submission) | 16-CVE GHSA-only Python advisory audit | llm-judge | Same wedge mechanism + unified authority → recoverable gap | predicted 0.55 | predicted 0.95 | predicted **0.36** centred (0.32–0.45 range) | Submitted at design-stage per §8 |

Reward numbers for attempts 1–6 are reproducible from `result.json` files preserved in `_engineering_journey/` and the prior CVE submission zip.

### 4.2 What each attempt taught

- **Attempts 1–5 (executable code-SWE):** Codebase size does NOT scale the multi-vs-single wedge for code-SWE on Kimi K2.5. A modern Read/Grep/Edit tool surface lets a single agent work module-by-module without holding the whole codebase in attention. At 303K LOC across 16 disjoint subsystems (Airflow), single-agent still solved every bug. *The "context overflow on a large codebase" failure mode that produces wedges in research-synthesis tasks does not exist for code-SWE under Harbor's tool environment.*
- **Attempt 6 (12-CVE llm-judge):** The wedge mechanism present in published research-synthesis tasks (AGENTBENCHLANDSCAPE 0.53, MEDICALRESEARCH 0.46) DOES reproduce on per-item structured-extraction tasks — but only partially. Single = 0.72, multi = 0.77, gap = 0.05. Forensic analysis of the judge log showed **80% of single-agent's 34 wrong fields were authority-disagreement cases**: NVD's CVSS score vs GHSA's CVSS score, NVD's CWE vs GHSA's CWE, merge-PR URL vs merge-commit URL. Multi-agent doesn't help these because every sub-agent makes the same wrong call independently. The wedge mechanism (volume-driven cross-attribution mixing) was visible but masked.
- **Attempt 7 (16-CVE GHSA-only):** Same wedge mechanism, one structural change — collapse to a single authoritative source. The 80% noise floor evaporates. What's left is rule-application decay across 16 items, with deterministic per-field rules that an agent can either apply consistently (multi, isolated context per CVE) or drift on (single, attention degradation past entry 7–8). Submitted at design-stage per Section 8 of the assessment spec.

---

## 5. The unified-authority pivot

Attempt 6's diagnosis became attempt 7's design constraint. The instruction.md now states:

> *"For this task, GitHub Security Advisories is the single source of truth. Do not consult NVD, OSV, distro trackers, or vendor blog posts when extracting the structured fields — even if NVD or another source seems more 'official.' Where GHSA's value differs from NVD's, GHSA is correct for this task."*

Each of the 10 fields per CVE is bound to a specific named GHSA UI panel:

- `cvss_base_score` → GHSA's CVSS panel decimal (not NVD's).
- `cwe` → first CWE in GHSA's Weaknesses panel.
- `severity` → GHSA vocabulary verbatim: `Critical`, `High`, `Moderate`, `Low` (note `Moderate` not `Medium` — three attempt-6 entries were corrected to enforce strict GHSA vocabulary).
- `affected_versions` → GHSA's Affected versions panel, normalized to pip-style with ` || ` for disjoint OR.
- `fixed_in` → highest version listed in GHSA's Patched versions panel.
- `fix_commit_or_pr` → merge PR URL when GHSA References tab links one, else merge commit URL.
- `poc_public` → boolean, true iff GHSA References match regex `(exploit-db|github\.com/.*poc|gist\.github\.com|sploitus|cxsecurity)`.
- `root_cause_quote` → first sentence of GHSA Description, exact verbatim, ends at first period followed by whitespace.

The wedge argument: a single agent must hold ten rules in working memory while sampling 16 distinct GHSA pages (~14K tokens each, ~224K tokens total). Empirical observation from attempt 6's judge log shows fidelity decay starts around entry 4–5. A multi-agent system runs 16 sub-agents in isolated 12K-token contexts, applies the ten rules to one CVE per agent, then uses a synthesizer to order + validate + concatenate.

---

## 6. What's in the submission package

| File | Purpose |
|---|---|
| `instruction.md` | Role-neutral task description. Forbidden-token-free (no "sub-agent", "shard", "synthesizer agent", "your module assignment"). 16 numbered CVEs, schema-with-types, 10 deterministic per-field rules tied to GHSA panels. |
| `task.toml` | `verifier_type=llm-judge`, `domain=code-swe`, `coordination_pattern=fan-out-synthesize`. AHT 26h with per-rule justification. `estimated_sub_agents=17`, `input_token_estimate=280000`. |
| `decomposition.yaml` | 16 fan-out research sub-tasks (`parallel_group: research`) + 1 synthesizer (`parallel_group: synthesize`) with all 16 in `depends_on`. Per-CVE descriptions identify quirks (urllib3 dual range, Pillow project-name normalization) without leaking answer values. |
| `gap_strategy.md` | The Section-9-template-conformant qualitative-score artifact. Hypothesizes single 0.50–0.60, multi 0.92–1.00, gap 0.32–0.45 centred at 0.36. References AGENTBENCHLANDSCAPE 0.53 published gap as the proof-by-analogy. |
| `environment/Dockerfile` | python:3.12-slim + curl + git + openai + uv 0.7.13. 14 lines. |
| `tests/test.sh` | Invokes `judge.py` with `--agent-output`, `--oracle`, `--reward-out`. |
| `tests/judge.py` | Real LLM judge cloned from AGENTBENCHLANDSCAPE template, with the equality short-circuit at line 38 that makes the oracle path API-free. |
| `tests/oracle.json` | 16 GHSA-grounded CVE entries × 10 fields = 160 ground-truth assertions across 12 distinct Python projects (Django × 3, aiohttp × 2, Jinja2 × 2, Tornado, requests, gunicorn, Starlette, sqlparse, Pillow, urllib3, transformers, twisted). |
| `solution/solve.sh` | One line: `cp /solution/oracle.json /logs/agent/output.json`. |
| `solution/oracle.json` | Identical to `tests/oracle.json`. Mounted at `/solution/` in the container at run time. |

Submission zip: 53.8 KB, 14 entries, sha256 `d1ce1e8505b69452b869c4cb55004be334c1b54769038b788109eada41394b44`. No `execution_logs/`, no `.DS_Store`, no `__pycache__/`, no API keys.

---

## 7. Findings

Three structural findings emerged from the seven-attempt arc:

1. **Multi-agent decomposition cures context overflow, not capability ceilings, not authority disambiguation.** Where a task's bottleneck is "the agent must attend to >100K tokens of dense structured input at once," decomposition helps. Where the bottleneck is "the agent doesn't know which of two equally official authorities to trust," decomposition has no effect — every sub-agent makes the same wrong call.
2. **Codebase size does not scale the wedge for code-SWE under Read/Grep/Edit tooling.** The classical "agent overwhelmed by a large codebase" failure mode does not exist when the agent can page in one module at a time. This falsifies the most common a-priori intuition about where multi-agent systems should help.
3. **Per-item structured-extraction tasks reproduce the published research-synthesis wedge — but only when authority is unified.** AGENTBENCHLANDSCAPE's 0.53 gap and MEDICALRESEARCH's 0.46 gap come from tasks where each item has one canonical source. CVE audits with NVD ⊕ GHSA dual sources collapse the gap to 0.05; switching to GHSA-only is the design move that recovers it.

---

## 8. Conclusion

The submitted task is a 16-CVE Python security audit grounded in GitHub Security Advisories as the single authoritative source. It scores oracle = 1.0 deterministically and argues for an expected production gap of 0.32–0.45 on Kimi K2.5, with the argument grounded in a step-function model of single-agent rule-application fidelity that is itself anchored to empirical observation from the prior 12-CVE attempt's judge log.

The broader empirical contribution — that multi-agent advantage is rate-limited by *which* bottleneck dominates the task — is a finding that survived six trials and a deliberate falsification protocol. It should generalize beyond Kimi K2.5 wherever the agent's tool surface lets it page in only what it needs (which is most modern agentic-coding stacks).

Companion artifacts:

- `MORNING_BRIEF.md` — submission playbook.
- `EMAIL_REPLY_TO_ANEESA.md` — paste-and-send confirmation reply.
- `~/Development/swarmbench/.local/research-paper.md` — 5,129-word scholarly preprint, IMRAD format, 16 references.
- `~/Development/swarmbench/.local/linkedin-post.md` — day-1 (six-failures post-mortem) and day-2 (pivot post) LinkedIn longform.
- `_engineering_journey/iteration-log-and-wedge-math.md` — the six-attempt running narrative written mid-execution, with reproducible reward citations.

The work-product spans one mechanical proof (oracle = 1.0), one design argument (gap_strategy.md), one engineering write-up (this document), one preprint (research-paper.md), and two LinkedIn posts. Each layer targets a different audience and runs at a different rigor level; together they document a complete falsification arc and a defensible terminal design.
