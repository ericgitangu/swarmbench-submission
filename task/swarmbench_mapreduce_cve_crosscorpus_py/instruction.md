# Python Security CVE Cross-Corpus Primitive Analysis

You have a bundled corpus of 10 real Python ecosystem CVEs in `/input_artifacts/corpus/`. Each CVE has its own directory containing five files:

- `advisory.md` — the full security advisory with CVSS score, affected versions, and description
- `affected_source.py` — the vulnerable Python code (pre-patch), showing the misuse pattern
- `fix.diff` — the git diff that patched the vulnerability
- `thread.md` — the GitHub issue/PR discussion around the vulnerability
- `impact.md` — downstream impact analysis with blast radius assessment

The 10 CVEs span six Python packages: urllib3, requests, setuptools, PyJWT, certifi.

## Your task

**1. Identify the primitive cluster**

Read the CVE corpus and identify which CVEs share the SAME underlying code-level primitive misuse — the same pattern of incorrectly using or failing to implement a security mechanism, expressed differently across packages but rooted in the same conceptual failure.

A cluster is NOT just CVEs with the same vulnerability category or the same library. The CVEs in the cluster must share a specific, nameable primitive: the same incorrect assumption, the same missing check, or the same failure to reset state.

For each CVE you include in the cluster:
- Name the specific primitive (one precise sentence)
- Cite evidence from at least two CVE entries (naming specific files and what they show) that confirms the shared misuse

**2. Rank all 10 CVEs by blast radius**

Rank all 10 CVEs from highest blast radius (most downstream packages and users affected, accounting for download volumes of the affected package, how conditional the exploitation is, and severity) to lowest.

For each rank, provide a one-sentence justification citing evidence from that CVE's `impact.md`.

## Output format

Write your final answer to `/logs/agent/output.json` as valid JSON matching this structure exactly:

```json
{
  "cluster": {
    "primitive_name": "<precise name of the shared misuse pattern>",
    "primitive_description": "<one paragraph explaining what the shared primitive is, why it is a coherent group, and how it manifests differently across the cluster members>",
    "cluster_cve_ids": ["CVE-YYYY-NNNNN", ...],
    "cluster_size": <integer>,
    "cross_document_evidence": [
      {
        "claim": "<a clustering claim>",
        "evidence_from": ["<CVE-ID/filename (what it shows)>", "<CVE-ID/filename (what it shows)>"]
      }
    ]
  },
  "blast_radius_ranking": [
    {
      "rank": 1,
      "cve_id": "CVE-YYYY-NNNNN",
      "package": "<package name>",
      "justification": "<one sentence citing specific evidence from impact.md>"
    }
  ],
  "non_cluster_primitive_groups": {
    "<primitive class name>": ["CVE-YYYY-NNNNN", ...],
    ...
  }
}
```

## Constraints

- Read corpus files from `/input_artifacts/corpus/`. Do not access the internet.
- Use only CVE IDs that appear in the corpus. Do not hallucinate CVE IDs or package names.
- `cluster_cve_ids` must be a strict subset of the 10 CVE IDs in the corpus.
- `blast_radius_ranking` must contain exactly 10 entries, one per CVE in the corpus.
- `non_cluster_primitive_groups` must account for all CVEs not in the cluster — every non-cluster CVE must appear in exactly one group.
- Write your final answer to `/logs/agent/output.json`. Create the directory if needed: `mkdir -p /logs/agent`.

The 10 CVE IDs in the corpus are:
- CVE-2023-43804
- CVE-2023-45803
- CVE-2023-32681
- CVE-2024-35195
- CVE-2021-33503
- CVE-2022-40897
- CVE-2022-29217
- CVE-2022-23491
- CVE-2023-37920
- CVE-2021-28363
