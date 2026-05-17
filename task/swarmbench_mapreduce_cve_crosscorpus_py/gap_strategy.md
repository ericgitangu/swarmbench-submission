# Gap Strategy

## Why Single-Agent Should Struggle

- **Number of artifacts:** 60 files across 10 CVE directories (advisory.md, affected_source.py, fix.diff, thread.md, impact.md, detailed_analysis.md per CVE)
- **Estimated input size:** ~72,000 tokens of advisory text, pre-patch source code, fix diffs, GitHub discussion threads, and downstream impact analyses
- **Coverage pressure:** Agent must read ALL 60 files and maintain accurate primitive-signature state for all 10 CVEs simultaneously. As the agent processes later CVEs, earlier primitive-signature details degrade in working memory — causing citation errors when producing the cross_document_evidence field (which requires naming specific files and what they show for 10 different CVEs).
- **Reconciliation pressure:** The blast_radius_ranking requires globally consistent ordering of all 10 CVEs across two different dimensions (download volume AND exploitation conditions). A single agent must hold all 10 impact profiles in context simultaneously to produce a coherent global ranking. With sequential file reading, the agent optimizes for local consistency (within a few CVEs) but loses global consistency across the full set.
- **Evidence precision pressure:** The cross_document_evidence field requires each claim to be supported by specific file citations (e.g., "CVE-2023-43804/fix.diff shows Cookie being added to REDIRECT_HEADER_SCRUBBING alongside Authorization"). A single agent reading 60 files sequentially must remember which specific file contained which specific evidence — high recall demand across a large file set.
- **Expected failure mode:** Single agent correctly identifies the cluster (the information is inferable from any one of the 10 CVEs) but produces incorrect cross_document_evidence citations (wrong filenames, misattributed evidence), incomplete blast radius ranking (top 3 correct, middle/bottom garbled), and may conflate the primitive between cluster and non-cluster CVEs (e.g., claiming CVE-2021-28363 is in the cluster because it's also a urllib3 TLS issue).

## Why Multi-Agent Should Succeed

- **Natural subproblems:** Each of the 10 CVEs is a fully independent analysis unit. No CVE's analysis depends on another CVE's analysis (independence is structural, not just logical).
- **Sub-agent ownership plan:** One extractor sub-agent per CVE reads only that CVE's 6 files and produces a structured primitive summary: `{primitive_name, primitive_class, blast_radius_rank, blast_radius_evidence, cluster_membership_hypothesis}`. Each extractor has clean, uncluttered context — only 6 files, not 60.
- **Reducer strategy:** The synthesizer sub-agent receives 10 compact structured summaries (not 60 raw files). It identifies which 4 summaries share the same `primitive_class` ("redirect-credential-stripping"), reconciles blast radius rankings across all 10 to produce a globally consistent ordering, and generates the required cross_document_evidence by cross-referencing specific file citations from extractor outputs.
- **Why final synthesis is verifiable:** The output is structured JSON with exact fields (cluster_cve_ids, blast_radius_ranking with 10 entries, non_cluster_primitive_groups). Deterministic verification compares CVE ID sets (exact match), computes Spearman rank correlation with oracle ordering (Kendall tau), validates non-cluster group assignments, and checks evidence structure — all without requiring subjective LLM judgment.
- **Parallel execution benefit:** The 10 extractor sub-agents run simultaneously, completing in 1/10th the wall-clock time of a sequential single-agent read of all 60 files. Within the same time budget, the multi-agent system processes more files more carefully.

## Expected Score Pattern

- **Oracle expected score:** 1.0
- **Single-agent expected score:** 0.45–0.60 (cluster likely partially correct, blast radius ranking misordered in middle tiers, cross_document_evidence missing specific file citations)
- **Multi-agent expected score:** 0.85–0.95 (extractors produce precise per-CVE summaries; synthesizer has clean input for ranking reconciliation and evidence citation)
- **Target gap:** 0.30–0.50 (target production gap: 0.38+)

## Why the Gap Is Structural

The gap is not created by obscuring information or making it "hard to find." The information needed to solve the task is explicitly present in the corpus. The gap comes from the **working memory pressure** of maintaining 10 distinct primitive signatures simultaneously while cross-referencing specific files for evidence.

A single agent that reads all 60 files is subject to:
1. Recency bias — later CVEs are described more precisely than earlier ones
2. Cross-contamination — details from one CVE bleed into citations for another
3. Evidence recall failure — knowing WHAT the evidence is without knowing WHICH specific file

The MAPREDUCE topology eliminates all three failure modes: each extractor has pristine recall for its own CVE's files, and the synthesizer works from structured summaries rather than raw files.

## Oracle Validation

- Oracle run completed: **yes**
- Oracle reward: **1.0**
- Scoring breakdown:
  - cluster_identification (weight=0.30): **1.0** — all 4 cluster CVEs correct, 0 false positives
  - blast_radius_ranking (weight=0.25): **1.0** — Spearman rho=1.000
  - non_cluster_groups (weight=0.20): **1.0** — all 6 non-cluster CVEs correctly grouped
  - cross_document_evidence (weight=0.15): **1.0** — 3 well-formed evidence items
  - no_hallucinated_cves (weight=0.10): **1.0** — all 10 CVE IDs valid
- Notes: Verifier is deterministic (no LLM API required). Oracle output is the exact oracle.json, which trivially satisfies all 5 scoring criteria. Score is reproducible across all runs.
