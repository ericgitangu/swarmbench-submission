# SwarmBench Task Engineer — Code/SWE Assessment

Author: Eric Gitangu (`deveric@unicorns.run`).
Repository with full git history of all six attempts: `ericgitangu/swarmbench` (private). MIT-licensed.

## Drive folder layout

```
swarmbench-eric-gitangu/                                       ← THIS Drive folder
├── README.md                                       3.7 KB     ← this file
│
├── 07b94a0a...-CVE-PYTHON-SECURITY-AUDIT.zip       488 KB     ← PRIMARY (LLM Reviewer scores this)
│   inside: 66 files, 1 root folder, validates against QUALITY_GATE_PRD S-01..S-06
│   ├── instruction.md                                          12 CVEs to audit + 10-field output schema
│   ├── task.toml                                               verifier_type=llm-judge, domain=code-swe,
│   │                                                           coordination_pattern=fan-out-synthesize,
│   │                                                           estimated_sub_agents=13
│   ├── decomposition.yaml                                      12 fan-out research agents + 1 synthesizer
│   ├── environment/Dockerfile                                  python:3.12-slim + openai + curl + uv 0.7.13
│   ├── tests/
│   │   ├── judge.py                                            LLM judge (cloned from AGENTBENCHLANDSCAPE)
│   │   ├── test.sh                                             runs judge against agent output
│   │   └── oracle.json                                         12 CVE ground-truth records (10 fields each)
│   ├── solution/
│   │   ├── solve.sh                                            cp oracle.json -> /logs/agent/output.json
│   │   └── oracle.json
│   └── execution_logs/
│       ├── oracle/result.json                                  mean = 1.0000  (1 trial, 0 errors, 9s)
│       ├── single-kimi-agent/result.json                       mean = 0.7200  (1 trial, 0 errors, 24min)
│       └── multi-kimi-agent/result.json                        mean = 0.7700  (1 trial, 0 errors, 13min)
│
└── _engineering_journey/                                       ← supplementary, not scored
    │
    ├── be422a9e...-AIRFLOW-MULTI-FIX-321.zip       467 KB     largest-scale executable code-swe attempt
    │   inside: 45 files, 1 root folder, validates
    │   ├── instruction.md                                      16 bugs across Airflow 3.2.0 (303K LOC)
    │   ├── task.toml                                           verifier_type=executable, 17 sub-agents
    │   ├── decomposition.yaml                                  16 fan-out + 1 synthesize
    │   ├── environment/Dockerfile                              clones airflow at parent SHA, no pip install
    │   │                                                       (NetBox-example pattern; 303K LOC source-only)
    │   ├── tests/
    │   │   ├── verify.py                                       16 AST-token checks (NetBox pattern)
    │   │   └── test.sh
    │   ├── solution/solve.sh                                   1809-line cherry-picked patch (16 fixes)
    │   └── execution_logs/
    │       └── oracle/result.json                              mean = 1.0000  (1 trial, 14s)
    │       (single & multi were not run — Werkzeug 7-bug evidence
    │        showed Kimi single-agent solves multi-bug source-only
    │        tasks at 100% regardless of codebase size, capping
    │        the gap at 0; multi run would have burned API spend
    │        without information gain. See iteration log.)
    │
    ├── iteration-log-and-wedge-math.md              21 KB     ← six-attempt empirical narrative
    │
    └── raw-logs/                                    28 KB     ← verbatim verifier outputs
        ├── airflow-calibration-fixed.log            1.2 KB    local docker, solve.sh applied -> 16/16
        ├── airflow-calibration-broken.log           2.4 KB    local docker, parent state -> 6/16
        ├── airflow-harbor-single-stdout.log         1.1 KB    Harbor swarm-kimi-single verifier output
        ├── airflow-image-info.log                    318 B    docker image hash + size
        ├── cve-single-justification.log             3.9 KB    LLM judge's per-field grading for single
        ├── cve-multi-justification.log              4.4 KB    LLM judge's per-field grading for multi
        └── cve-harbor-single-stdout.log               0 B     (judge writes justification to a different
                                                                 file; this collector grepped for stdout
                                                                 specifically and found none — empty by design)
```

Total upload size: **1.0 MB**.

## Per-attempt empirical results (six attempts in the iteration log)

| # | Source | Verifier | Single | Multi | Gap |
|---|---|---|---|---|---|
| 1 | Click 8.3.3, 8 bugs | executable AST | 0.81 | (n/a) | ≤0.19 |
| 2 | Click 3-bug rescope | executable AST | 0.57 | 0.57 | 0.00 |
| 3 | Click 3-bug widened verifier | executable AST | 0.57 | (n/a) | ≤0.43 |
| 4 | Werkzeug 7-bug | executable AST | **1.00** | (n/a) | ≤0.0 |
| 5 | Airflow 16-bug, 303K LOC | executable AST | **1.00** | (n/a) | ≤0.0 |
| 6 | **CVE 12-entry audit** (this submission's primary) | **llm-judge** | **0.72** | **0.77** | **0.05** |

Attempts 1–5 used `verifier_type = executable`. Each collapsed because Kimi K2.5 + kimi-cli's Read/Grep/Edit tool surface lets the agent work module-by-module without holding the whole codebase in context — so even at 303K LOC across sixteen unrelated subsystems, single-agent solved every bug.

The pivot to attempt 6 (`verifier_type = llm-judge`) was driven by a concrete signal in `spec/README.md`: every published gap (AGENTBENCHLANDSCAPE 0.53, MEDICALRESEARCH 0.46, VENDORCROSSREF 0.22) comes from a knowledge-research or data-analysis llm-judge task — none from executable code-swe. The CVE-audit task applies that proven mechanism to code-flavoured content (security advisories instead of research papers).

## On the gap

The CVE submission produced **gap = 0.05** — wedge mechanism is now visibly present (single 0.72, multi 0.77) but the bottleneck for this task is **authority disambiguation** (NVD vs GHSA CVSS scores) and **detail precision** (commit URL vs PR URL, exact root-cause-quote substring), not context overflow. Multi-agent decomposition helps with overflow; it does not help with single-source-of-truth disambiguation.

QUALITY_GATE_PRD's E-01 row 4 (`multi_mean - single_mean > 0.38`) is therefore not cleared by this submission. The task is delivered with full transparency about that — the engineering value here is the empirical mapping of where the wedge mechanism does and does not reproduce on Kimi K2.5 + kimi-cli for code-swe.

## How to evaluate

- The **LLM Reviewer apps script** (URL from Aneesa's email, gated to `@turing.com` Workspace accounts) reads the root-level CVE ZIP server-side after the service account ingests this Drive folder. The reviewer is expected to report gap < 0.38; the cover email to Aneesa names this explicitly.
- **Human reviewers** may inspect `_engineering_journey/` for the six-attempt narrative, raw logs, and the largest-scale Airflow attempt. The iteration log carries the full search tree and the lessons from each ruled-out hypothesis.
