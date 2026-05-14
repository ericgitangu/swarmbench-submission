#!/usr/bin/env python3
"""
Hybrid judge for CVE cross-corpus primitive analysis task.

Primary path: Gemini LLM judge when GEMINI_API_KEY is set in the environment.
Fallback path: Deterministic structural scorer (no API key required).

Scoring rubric (5 criteria):
  C1: Cluster CVE IDs correct                weight=0.30  (algorithmic)
  C2: Blast radius ranking accuracy          weight=0.25  (algorithmic, Spearman rho)
  C3: Non-cluster primitive groups correct   weight=0.20  (algorithmic)
  C4: Cross-document evidence quality        weight=0.15  (Gemini if key set, else structural)
  C5: No hallucinated CVE IDs (hard zero)    weight=0.10  (algorithmic)

Oracle output == oracle.json always scores 1.0 on both paths.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

KNOWN_CVE_IDS = {
    "CVE-2023-43804", "CVE-2023-45803", "CVE-2023-32681", "CVE-2024-35195",
    "CVE-2021-33503", "CVE-2022-40897", "CVE-2022-29217",
    "CVE-2022-23491", "CVE-2023-37920", "CVE-2021-28363",
}
ORACLE_CLUSTER = {"CVE-2023-43804", "CVE-2023-45803", "CVE-2023-32681", "CVE-2024-35195"}
ORACLE_RANKING = [
    "CVE-2021-33503", "CVE-2023-43804", "CVE-2023-45803", "CVE-2023-32681",
    "CVE-2024-35195", "CVE-2022-40897", "CVE-2021-28363",
    "CVE-2022-29217", "CVE-2022-23491", "CVE-2023-37920",
]
ORACLE_NON_CLUSTER_GROUPS = {
    "regex-dos": {"CVE-2021-33503", "CVE-2022-40897"},
    "trust-anchor-contamination": {"CVE-2022-23491", "CVE-2023-37920"},
    "cryptographic-primitive-misuse": {"CVE-2022-29217"},
    "missing-tls-validation": {"CVE-2021-28363"},
}

EVIDENCE_RUBRIC = """You are scoring AI-generated cross-corpus security analysis output.

The agent analyzed 10 real Python CVEs and produced cross_document_evidence: a list of
claims, each supported by citations to specific files in the corpus.

The corpus CVEs are: CVE-2023-43804, CVE-2023-45803, CVE-2023-32681, CVE-2024-35195 (cluster),
CVE-2021-33503, CVE-2022-40897, CVE-2022-29217, CVE-2022-23491, CVE-2023-37920, CVE-2021-28363.

The oracle's correct cross_document_evidence claims are:
1. CVE-2023-43804 and CVE-2023-32681 share partial-sanitization: Authorization IS stripped but a related credential header is NOT
   Evidence: CVE-2023-43804/fix.diff (strips Cookie alongside Authorization) + CVE-2023-32681/fix.diff (strips Proxy-Authorization alongside Authorization)

2. CVE-2023-45803 is mechanically identical to CVE-2023-43804 (both fix incomplete redirect sanitization in same urlopen() redirect block)
   Evidence: CVE-2023-45803/thread.md (published simultaneously) + CVE-2023-43804/thread.md (mentions CVE-2023-45803 as companion fix)

3. CVE-2024-35195 extends the cluster primitive from redirect to session pool context transition
   Evidence: CVE-2024-35195/affected_source.py (pool reuse without verify consideration) + CVE-2024-35195/thread.md (maintainer explicitly connects to CVE-2023-32681)

SCORE the agent's cross_document_evidence on this 0.0–1.0 scale:
- 1.0: All 3 cluster claims present, each cites ≥2 specific CVE/filename sources; claims are accurate
- 0.8: 3 claims present but some citations vague (CVE ID only, no filename) or slightly inaccurate
- 0.6: 2 of 3 claims present with specific citations; third missing or wrong
- 0.4: Only 1 well-cited claim; others are superficial or missing specific file evidence
- 0.2: Claims present but no specific CVE/file citations; purely generic statements
- 0.0: No cross_document_evidence, or evidence contradicts the corpus

Agent's cross_document_evidence to score:
{evidence_json}

Respond with EXACTLY this JSON and nothing else:
{{"score": <float 0.0-1.0>, "rationale": "<one sentence explaining the score>"}}"""


def spearman_rho(ranking_a: list, ranking_b: list) -> float:
    pos_a = {cve: i for i, cve in enumerate(ranking_a)}
    pos_b = {cve: i for i, cve in enumerate(ranking_b)}
    common = [c for c in ranking_a if c in pos_b]
    if len(common) < 2:
        return 0.0
    d_sq = sum((pos_a[c] - pos_b[c]) ** 2 for c in common)
    m = len(common)
    rho = 1 - (6 * d_sq) / (m * (m * m - 1))
    return max(-1.0, min(1.0, rho))


def score_cluster(agent: dict) -> tuple[float, str]:
    cluster = agent.get("cluster", {})
    agent_ids = set(cluster.get("cluster_cve_ids", []))
    if not agent_ids:
        return 0.0, "No cluster_cve_ids provided"
    correct = len(agent_ids & ORACLE_CLUSTER)
    false_pos = len(agent_ids - ORACLE_CLUSTER)
    if correct == 4 and false_pos == 0:
        return 1.0, f"Perfect cluster: {sorted(agent_ids)}"
    precision = correct / len(agent_ids) if agent_ids else 0
    recall = correct / len(ORACLE_CLUSTER)
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
    return round(f1, 4), f"correct={correct}/4 fp={false_pos} fn={len(ORACLE_CLUSTER - agent_ids)}"


def score_ranking(agent: dict) -> tuple[float, str]:
    ranking = agent.get("blast_radius_ranking", [])
    if not ranking:
        return 0.0, "No blast_radius_ranking"
    agent_order = [
        item.get("cve_id") or item.get("cve") or ""
        for item in ranking if (item.get("cve_id") or item.get("cve"))
    ]
    if len(agent_order) < 5:
        return 0.1, f"Only {len(agent_order)} ranking entries"
    rho = spearman_rho(ORACLE_RANKING, agent_order)
    score = (1 + rho) / 2
    return round(score, 4), f"Spearman rho={rho:.3f}, top3={agent_order[:3]}"


def score_non_cluster_groups(agent: dict) -> tuple[float, str]:
    groups = agent.get("non_cluster_primitive_groups", {})
    if not groups:
        return 0.0, "No non_cluster_primitive_groups"
    oracle_non_cluster = KNOWN_CVE_IDS - ORACLE_CLUSTER
    assigned = set()
    for cves in groups.values():
        for cve in (cves if isinstance(cves, list) else [cves]):
            assigned.add(cve)
    correct = len(assigned & oracle_non_cluster)
    score = correct / len(oracle_non_cluster) if oracle_non_cluster else 1.0
    return round(score, 4), f"correctly assigned {correct}/{len(oracle_non_cluster)} non-cluster CVEs"


def score_no_hallucinations(agent: dict) -> tuple[float, str]:
    text = json.dumps(agent)
    found = set(re.findall(r"CVE-\d{4}-\d+", text))
    unknown = found - KNOWN_CVE_IDS
    if unknown:
        return 0.0, f"HARD ZERO — hallucinated: {sorted(unknown)}"
    return 1.0, f"All {len(found)} CVE IDs valid"


def score_evidence_structural(agent: dict) -> tuple[float, str]:
    """Fallback: structural check when no Gemini key."""
    cluster = agent.get("cluster", {})
    evidence_list = cluster.get("cross_document_evidence", [])
    if not evidence_list:
        return 0.0, "No cross_document_evidence"
    well_formed = sum(
        1 for item in evidence_list
        if isinstance(item, dict)
        and bool(item.get("claim", "").strip())
        and isinstance(item.get("evidence_from"), list)
        and len(item["evidence_from"]) >= 2
    )
    score = min(1.0, well_formed / 3)
    return round(score, 4), f"{well_formed} well-formed evidence items (structural check, no LLM)"


def score_evidence_gemini(agent: dict, api_key: str) -> tuple[float, str]:
    """Primary: Gemini LLM evaluation of cross-document evidence quality."""
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

        evidence = agent.get("cluster", {}).get("cross_document_evidence", [])
        evidence_json = json.dumps(evidence, indent=2)
        prompt = EVIDENCE_RUBRIC.format(evidence_json=evidence_json)

        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.0,
                max_output_tokens=512,
                # Disable thinking budget — keeps output tokens for the response
                thinking_config=types.ThinkingConfig(thinking_budget=0),
            ),
        )
        raw = (response.text or "").strip()
        if not raw:
            raise ValueError("empty Gemini response — token budget exhausted")
        # Strip markdown code fences
        raw = re.sub(r"^```(?:json)?\s*\n?", "", raw.strip())
        raw = re.sub(r"\n?```\s*$", "", raw.strip())
        result = json.loads(raw.strip())
        score = float(result.get("score", 0.0))
        rationale = result.get("rationale", "no rationale")
        return round(max(0.0, min(1.0, score)), 4), f"Gemini ({model_name}): {rationale}"
    except Exception as e:
        print(f"[judge] Gemini evaluation failed ({e}), falling back to structural check", file=sys.stderr)
        return score_evidence_structural(agent)


def judge(agent_output_path: str, oracle_path: str, reward_out_path: str) -> float:
    try:
        with open(agent_output_path) as f:
            agent = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        result = {"reward": 0.0, "details": {"error": str(e)}}
        Path(reward_out_path).parent.mkdir(parents=True, exist_ok=True)
        Path(reward_out_path).write_text(json.dumps(result, indent=2))
        return 0.0

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()

    weights = [0.30, 0.25, 0.20, 0.15, 0.10]
    names = [
        "cluster_identification",
        "blast_radius_ranking",
        "non_cluster_groups",
        "cross_document_evidence",
        "no_hallucinated_cves",
    ]

    c1, n1 = score_cluster(agent)
    c2, n2 = score_ranking(agent)
    c3, n3 = score_non_cluster_groups(agent)
    c5, n5 = score_no_hallucinations(agent)

    used_gemini = False
    if gemini_key:
        c4, n4 = score_evidence_gemini(agent, gemini_key)
        used_gemini = "structural" not in n4
    else:
        c4, n4 = score_evidence_structural(agent)

    scores = [c1, c2, c3, c4, c5]
    notes = [n1, n2, n3, n4, n5]

    # C5 is a hard zero
    if scores[4] == 0.0:
        total = 0.0
    else:
        total = sum(w * s for w, s in zip(weights, scores))

    judge_mode = ("gemini-2.0-flash-lite" if used_gemini else
                  ("gemini-fallback-structural" if gemini_key else "deterministic-fallback"))
    details = {
        "judge_mode": judge_mode,
        "criteria": [
            {"name": names[i], "weight": weights[i], "score": scores[i], "note": notes[i]}
            for i in range(5)
        ],
        "weighted_total": round(total, 4),
        "summary": (
            f"Reward={total:.4f} [{names[3].upper()} via {'Gemini' if gemini_key else 'structural'}]: "
            f"cluster={scores[0]:.2f} ranking={scores[1]:.2f} groups={scores[2]:.2f} "
            f"evidence={scores[3]:.2f} no_halluc={scores[4]:.2f}"
        ),
    }
    result = {"reward": round(total, 4), "details": details}

    Path(reward_out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(reward_out_path).write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2), file=sys.stderr)
    print(f"reward: {total:.4f}")
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent-output", default="/logs/agent/output.json")
    parser.add_argument("--oracle", default="/tests/oracle.json")
    parser.add_argument("--reward-out", default="/logs/verifier/reward.json")
    args = parser.parse_args()
    reward = judge(args.agent_output, args.oracle, args.reward_out)
    sys.exit(0)
