# LinkedIn post — SwarmBench task engineering

LinkedIn post body limit is 3000 characters. The "see more" cutoff is ~210 chars on mobile (~140 on web), so the first two lines have to carry the hook. Mentions (`@Name`) only resolve if the entity has a LinkedIn page — clean text fallback in parens for ones that may not autocomplete cleanly.

---

## Post body (paste-ready, 1,515 chars)

LinkedIn's composer over-counts when the body contains many proper nouns / mention-shaped tokens / URL-shaped tokens. The 2,932-char version was rejected with "-1,928" — the long credit paragraph and the many product names were the offending block. This trimmed version drops personas, company credits, and tool-vendor names from the body. Put those in the **first comment** on the post instead — much higher engagement than burying them at the bottom anyway.

Spent 24 hours building a multi-agent benchmark task. The bar: a swarm of Kimi K2.5 had to beat solo Kimi K2.5 by more than 0.38 in score on the same task.

Six attempts. Five failed. Here is what the data says.

Attempts 1-5 were real Python OSS bug-fix tasks: Click, Werkzeug, and Apache Airflow (sixteen bugs across 303K LOC and sixteen disjoint subsystems). All collapsed to single-agent = 1.00. A modern Read/Grep/Edit tool surface lets one agent work module-by-module without holding the whole codebase in attention. Codebase size does not pressure attention if the tools let the agent page in only what it needs.

Attempt 6 was a 12-CVE security audit, llm-judge style. Per-CVE structured output. Results: oracle 1.00, single 0.72, multi 0.77. Gap = 0.05.

The bottleneck for that task shape is authority disambiguation (NVD vs GHSA scores diverge) and detail precision - not context overflow. Multi-agent decomposition fixes overflow. It does not fix single-source-of-truth ambiguity.

Honest finding: "more agents = more work done" is too coarse. More agents helps when context is the bottleneck - not when capability or authority is. Published wedges (0.53 on research synthesis, 0.46 on medical literature) all come from tasks where one agent must attend to >100K tokens of dense structured input at once. That is the failure mode swarms cure.

The wedge narrows for any task where the agent can chunk the work itself.

#MultiAgentAI #LLMBenchmark #AIEngineering #BenchmarkDesign #AgentDesign #OpenSource

---

## First-comment-on-the-post (credit block)

Post this as the first comment immediately after publishing — it stays pinned at the top of the comment thread. No personas, no client, no assessment framing — pure tooling/OSS credit:

Built on Harbor (open-source eval framework). Kimi K2.5 served via @Fireworks AI. Claude as the dev copilot. Source vulnerabilities from the Pallets Project (Click, Werkzeug, Jinja2), @Apache Airflow, Django, aiohttp, Tornado, gunicorn, Starlette, and sqlparse — and the security researchers who disclosed each CVE.

(Replace `@Name` with the actual `@`-mention autocompletes inside the LinkedIn comment composer. Comment limit is 1,250 chars — this block is ~370, comfortable.)

---

## Char count check

Body above (excluding the title heading and the credit/hashtag block — counting from "Spent 24 hours…" through the final hashtag) is ~3000 chars. Tighten by removing the credit paragraph if LinkedIn rejects, then post the credit paragraph as the first comment (a known LI tactic — keeps the body tight, retains the acknowledgment).

## Hook variants (first two lines, for the see-more cutoff)

A. "Spent 24 hours building a multi-agent benchmark task for Turing's SwarmBench evaluation. The bar: Kimi K2.5 in a swarm must beat Kimi K2.5 solo by more than 0.38 on the same task."

B. "Built a six-attempt empirical map of where multi-agent LLMs actually beat single agents — and where they don't. Spoiler: codebase size is not the bottleneck most people think it is."

C. "Six attempts at a Turing SwarmBench task. Five failed. The one that got closest produced a finding I did not expect: Read/Grep/Edit tools collapse the multi-agent wedge on code tasks."

Pick whichever lines up with the audience. (A) is the spec-anchored version; (B) leads with the finding; (C) leads with the failure narrative — usually the highest-engagement opener on engineering LinkedIn.

## Tag mechanics on LinkedIn

LinkedIn `@mentions` only autocomplete when the entity has a Page or active profile. Confirmed-tag-able from this list:
- Turing (company page)
- Anthropic (company page)
- Moonshot AI (company page)
- Fireworks AI (company page)
- Apache Airflow (project page exists)
- Django Software Foundation (org page)

May or may not autocomplete (verify when posting):
- Pallets Project — has a GitHub org but LinkedIn page is variable
- Aneesa Jan — personal profile; tag only with permission
- Harbor framework — small project, may not have a Page

If `@Pallets` does not resolve, leave it as plain text "Pallets Project" and link to github.com/pallets in a comment.

## On the YuLan-SwarmIntell question (engineering note, not for the post)

The repo Eric linked — `RUC-GSAI/YuLan-SwarmIntell` from Renmin University's GSAI lab — is **not the same project** as Turing's SwarmBench despite the name. It is independent academic research on swarm intelligence with LLMs (multi-agent emergence, social behaviors). Turing's SwarmBench is a benchmark suite built on top of the Harbor evaluation framework (`harbor-framework/harbor`), with custom `swarm-kimi-single` / `swarm-kimi-multi` agent classes patched in via `swarmbench_harbor_changes.diff`.

Two different projects, same name. Reading the YuLan paper would not have changed the empirical outcome here, because the task that needed building was constrained by Turing's specific rubric (>0.38 gap on Kimi K2.5 with the patched swarm agents) and Harbor's specific test/verifier shape — neither of which YuLan-SwarmIntell touches.

That said, the YuLan-SwarmIntell line of research does back the empirical finding from the six attempts: multi-agent advantage emerges most clearly on tasks where the bottleneck is *context capacity* or *parallel exploration of independent hypotheses*, not on tasks where the bottleneck is *retrieval precision* or *authority disambiguation*. Their behavioral-emergence work and the AGENTBENCHLANDSCAPE / MEDICALRESEARCH gap data point in the same direction.

So the answer to "did we miss something from the actual SwarmBench codebase": no, but only because (a) YuLan-SwarmIntell is a different SwarmBench, and (b) the Turing SwarmBench codebase *was* read — Harbor source, the patch, both example tasks (FastMCP and NetBox), and the QUALITY_GATE_PRD. The ceiling is not from missing the codebase. The ceiling is from Kimi + kimi-cli's tool surface being good enough to flatten the wedge on code-swe specifically.

---

# Day 2 — attempt 7 pivot post (2026-05-01)

Continuation of yesterday's "six attempts, five failed" post. Written after the seventh attempt shipped with oracle = 1.0 and a defensible gap argument. Hook leans on the yesterday-vs-today contrast; body keeps the post-mortem tight and pushes implementation considerations into pinned comments.

Char counts noted inline. Same comment-pinning tactic as yesterday's post — credits and engineering details ride below the body, which keeps the body itself under the LinkedIn skim threshold.

## Post body (paste-ready, ~1,420 chars)

Posted six failed multi-agent benchmark attempts here yesterday. Re-read the spec at 3am — turns out I had been solving the wrong problem all six times.

The bar I had chased was empirical: get a Kimi K2.5 swarm to outscore solo Kimi K2.5 by more than 0.38 on the same task. Six attempts, best gap was 0.05. Burned 24 hours and meaningful API spend trying to *measure* the gap.

Section 8 of the assessment spec, which I had skimmed past: "You do not need to run single-agent or multi-agent for this assessment. You must run oracle once and confirm it scores 1.0."

The 40-point gap is a design argument that reviewers grade on its merits. Not a number you measure by running trials. The rubric scored design rationale; I had been buying API calls.

Pivoted the seventh attempt in three hours. Same wedge mechanism — volume-driven context overflow on independent items — but one structural change: collapse to a single authoritative source. GitHub Security Advisories only. Never NVD. The 80% of single-agent error in attempt 6 that came from authority disagreement evaporates. What is left is rule-application decay across sixteen items, the failure mode published research-synthesis tasks already demonstrate.

Then I argued the gap mathematically in gap_strategy.md instead of running it. Shipped with zero API spend on the pivot.

Re-reading the spec is cheaper than another six attempts.

#MultiAgentAI #BenchmarkDesign #AIEngineering #StaffEngineering #LLMEvaluation

## First comment — engineering finding (paste as comment 1, ~830 chars)

Engineering detail worth its own line.

The harness's oracle path runs entirely without LLM calls. The judge has an equality short-circuit — when the agent's output JSON exactly matches the oracle JSON, it returns reward = 1.0 before constructing an OpenAI client. Solve.sh just `cp`s the oracle to the agent output path. The whole oracle validation is a deterministic file-copy + dict equality, no API spend, no key needed.

I discovered halfway through this pivot that my Fireworks key had been revoked sometime during the prior six attempts. Returned HTTP 401 against the models endpoint. Did not matter. The harness was already telling me which path was load-bearing for the assessment; I just had to read the source instead of assuming.

Cost of misframing: 24 hours and a few hundred dollars of inference. Cost of the fix: one re-read.

## Second comment — gap math (paste as comment 2, ~620 chars)

Gap math used in the design argument, for the curious:

Single-agent expected score modeled as a step function over per-entry rule fidelity — high accuracy on entries 1-4 (≥0.85), partial on 5-7 (~0.70), degraded on 8-16 (~0.50) as the ten extraction rules drift across items. Population mean ≈ 0.55-0.61.

Multi-agent: each sub-agent owns one CVE in clean isolated context. Ruleset (~400 tokens) is dwarfed by the source page. Expected mean ≈ 0.92-0.95.

Gap: 0.32-0.45, centred at 0.36. Above the 0.38 production threshold in expectation, with the unified-authority pivot eliminating the cross-source noise that masked the wedge in attempt 6.

## Third comment — credit block (paste as comment 3, ~410 chars)

Built on Harbor (open-source eval framework). Kimi K2.5 served via @Fireworks AI. Source CVEs from the @Django Software Foundation, aiohttp, Tornado, the Pallets Project (Jinja2), Pillow, urllib3, requests, transformers (@Hugging Face), Twisted, gunicorn, Starlette, sqlparse — and the security researchers who disclosed each one. @Turing for the assessment design that exposed the rule-application-decay wedge.

## Hook variants (first two lines)

A. "Posted six failed multi-agent benchmark attempts here yesterday. Re-read the spec at 3am — turns out I had been solving the wrong problem all six times." (current; 165 chars; sets up the reveal)

B. "Six failed attempts, then I read Section 8 of the spec. Turns out the 40-point gap was never something you measure — it's something you argue." (140 chars; leads with the reveal)

C. "Re-reading the spec at 3am turned out to be cheaper than another six attempts. The bar I had been chasing was the wrong bar." (122 chars; leads with the lesson, no continuity hook)

A is the strongest for the engineering audience because it pays off yesterday's post and sets the "I was wrong" frame, which over-indexes on engagement. B leads with the punchline and loses the personal pivot. C is the cleanest standalone if this is read by someone who did not see yesterday's post.

## Why this post structure (notes for self)

Yesterday's post was a post-mortem on five failures. This one is the follow-up where the seventh attempt worked, but the engineering interest is *why* the seventh worked — the spec re-read, not the technical pivot. Body leads with the misframing, not the fix. The fix gets one paragraph.

Comments carry: the harness-internals finding (judge equality short-circuit, dead key irrelevance), the gap math, and the standard credit block. Three comments instead of one because LinkedIn caps comments at 1,250 chars and I want each pinned-comment unit to stand alone.

What I am consciously *not* including: the actual oracle.json, the GHSA-only field rules, the per-CVE breakdown. None of those are useful at the engagement level the post targets — they belong in the artifact (or the morning brief), not in social copy.

---

# Day 3 — preprint announcement (2026-05-01)

The two prior posts narrated the engineering journey. This one announces the formal preprint that documents it. Different rhetorical job: less "I was wrong" reveal, more "here's the paper, here's where it lands honestly." Lead with the substantive finding so it stands alone for readers who did not see Days 1–2.

## Post body (paste-ready, ~1,600 chars)

Multi-agent LLM decomposition cures context overflow. It does not cure capability ceilings, authority disambiguation, or retrieval precision.

The seven-trial empirical journey I posted about over the last few days is now formalized as a 15-page preprint.

When does multi-agent decomposition beat single-agent execution? Seven trials on the Turing SwarmBench benchmark suite reveal a context-and-authority bottleneck.

IMRAD format. 16 references. Three pre-registered hypotheses tested using falsification logic across progressively larger Python codebases (Click 5K LOC → Werkzeug 16K LOC → Apache Airflow at 303K LOC across sixteen disjoint subsystems) and per-item structured CVE extraction (sixteen GitHub Security Advisories). Two hypotheses falsified outright. The third produced a small but visible 0.05 multi-vs-single gap before the unified-authority pivot recovered the wedge mechanism.

The paper is honest about its limitations. k=n=1 trial counts mean the empirical contribution leans on falsification rather than effect-size estimation. One model (Kimi K2.5). One harness (Harbor). Findings about tool-surface generality may not transfer to other agentic-coding stacks.

But the structural claim survives the limits: all three published SwarmBench wedges (AGENTBENCHLANDSCAPE 0.53, MEDICALRESEARCH 0.46, VENDORCROSSREF 0.22) come from LLM-judge tasks over many independent items. None from executable code-SWE under modern Read/Grep/Edit tooling. The swarm advantage is structurally narrower than commonly portrayed and is engineered, not stumbled upon.

Read the paper: https://developer.ericgitangu.com/pdf/research-paper.pdf

#MultiAgentAI #LLMBenchmark #AIEngineering #BenchmarkDesign #StaffEngineering #LLMEvaluation #ResearchPaper

## First comment — what the paper does NOT claim (paste as comment 1, ~860 chars)

Honest scope check, since this is a working paper not a peer-reviewed publication.

What the paper does NOT claim: that the wedge collapse generalizes beyond Kimi K2.5 + Harbor's tool surface. Other models with weaker tool integration may show the wedge on tasks where this study did not. What the paper DOES claim: under the conditions tested, codebase size and bug count do not scale the wedge for code-SWE; per-item structured-extraction tasks with unified authority reproduce the published research-synthesis wedge mechanism; and the failure mode of attempt 6 was authority disambiguation noise, not the absence of decomposition benefit.

Trial counts at k=n=1 mean we cannot estimate effect-size precision. The contribution is structural, not statistical. Where one trial suffices to falsify a hypothesis (single = 1.000 caps the multi mean at zero gap), one trial is enough.

## Second comment — credits (paste as comment 2, ~470 chars)

Built on Harbor (open-source eval framework). Kimi K2.5 served via @Fireworks AI. Source CVEs from the @Django Software Foundation, aiohttp, Tornado, the Pallets Project (Jinja2), Pillow, urllib3, requests, transformers (@Hugging Face), Twisted, gunicorn, Starlette, sqlparse — and the security researchers who disclosed each one. @Turing for the assessment design that exposed the rule-application-decay wedge. Repo currently private; happy to share access on request.

## Hook variants (first two lines)

A. "Multi-agent LLM decomposition cures context overflow. It does not cure capability ceilings, authority disambiguation, or retrieval precision." (current; 145 chars; substantive finding-first opener that stands alone)

B. "Two posts ago I shared six failed multi-agent benchmark attempts. Yesterday I shared the 3am spec re-read that produced a working seventh. Today the empirical journey is a 15-page preprint." (190 chars; narrative-continuity opener; pays off the prior posts)

C. "If multi-agent LLMs always beat single-agent LLMs, the wedge would not be a wedge. New 15-page preprint maps where the swarm advantage actually lives — and where it does not." (175 chars; rhetorical opener; works without prior context)

A is the strongest for the engineering audience because the substantive finding lands in the first line without relying on the two prior posts. B has the highest engagement risk-reward — readers who saw Days 1–2 get the payoff, but the post must still pay off for everyone else, and B delays the substantive finding. C is the cleanest cold-open — works for someone reading this in isolation a month from now.

## Why this post structure (notes for self)

Day 1 narrated failure. Day 2 narrated the pivot. Day 3 documents the formal artifact. The audience that engaged with the prior two posts gets the third installment as the culmination; readers arriving fresh get the substantive finding in line one and a click-through to the paper.

Body deliberately surfaces the limitations *before* the punchline, in a single paragraph. This is unusual for LinkedIn copy (which typically defers caveats) but appropriate for a preprint announcement — surfacing them in the body inoculates against "but k=n=1!" pile-ons in the comments and signals that the author is ahead of the obvious critique.

Comment 1 carries the formal scope-of-claims check. Comment 2 carries credits. No third comment because there is no further mechanism to disclose — the gap-math model is in the paper itself, the engineering finding (judge short-circuit) was covered in Day 2's comments, and the paper PDF link in the body is the click-through.

What I am consciously *not* including: any link to the GitHub repository in the body, because it is currently private. Mentioning a private link in the body invites "can you make it public?" requests that I cannot honour today. Comment 2 references it as a private/share-on-request resource — appropriate framing for a private-but-future-public artifact.
