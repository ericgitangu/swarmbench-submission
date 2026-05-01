# Email reply to Aneesa Jan (Turing) — STE Code/SWE assessment submission

Reply to her assessment-instruction email after you upload the zip via the Google Form. Per her instructions: *"Please respond with YES - If Assessment Submitted."*

Two versions below — the minimal one she asked for, and a slightly fuller one if you want to anchor the submission with one sentence of context. Pick whichever lines up with the prior thread tone.

## Version A — minimal (recommended; matches her phrasing exactly)

> **Subject:** Re: STE — Code/SWE Assessment | Eric Gitangu
>
> Hi Aneesa,
>
> YES — Assessment Submitted.
>
> Domain: Code/SWE. Submitted via the Google Form per the instructions.
>
> Best,
> Eric

## Version B — slightly fuller (use if you want to flag the engineering choice)

> **Subject:** Re: STE — Code/SWE Assessment | Eric Gitangu
>
> Hi Aneesa,
>
> YES — Assessment Submitted.
>
> Domain: Code/SWE. The submission is a 16-CVE Python security audit (llm-judge verifier, fan-out-synthesize coordination), grounded entirely in GitHub Security Advisories as the single authoritative source. Oracle run scored 1.0 locally; the gap_strategy.md argues a centred 0.36 expected gap from rule-application decay across the sixteen items, with the unified-authority design choice eliminating cross-source noise that would otherwise mask the wedge.
>
> Happy to walk through the design choices if useful.
>
> Best,
> Eric

## Notes

- Aneesa's exact phrasing was "Please respond with **YES - If Assessment Submitted**." Version A mirrors this word-for-word; Version B starts with the same phrase and then adds context, which is also acceptable.
- The 15-day silence clause in her email means no immediate reply is needed beyond confirming submission. Your prior LinkedIn comment to her ("the task results could be of interest") sets up Version B's tone if you want a soft pull on a conversation.
- Domain selection: confirm "Code/SWE" was selected in the Google Form before sending the reply. The form likely has a domain dropdown that must match the email subject line domain.
- The zip filename to upload: `8357f9d342999a921066bf3208aac27e-SWARMBENCH-FANOUT-CODESWE-GHSA-UNIFIED-PYTHON-CVE-AUDIT-V7.zip` (53.8 KB, 14 entries, sha256 `d1ce1e8505b69452b869c4cb55004be334c1b54769038b788109eada41394b44`).
- Do NOT attach the zip to the email reply itself — Aneesa's flow is "submit via Form, confirm via email." Attaching the zip to email is redundant and may confuse the intake process.

## What's actually in the submitted package (1-paragraph summary if asked)

Sixteen real 2024 Python-ecosystem CVEs (Django × 3, aiohttp × 2, Jinja2 × 2, Tornado, requests, gunicorn, Starlette, sqlparse, Pillow, urllib3, transformers, twisted), one extraction record per CVE, ten fields per record, one canonical source (GitHub Security Advisories) — explicitly forbidding NVD or other databases to eliminate authority disambiguation. The judge is an LLM-as-judge (Kimi K2.5 via Fireworks) cloned from the AGENTBENCHLANDSCAPE template; oracle path runs equality short-circuit so reward = 1.0 deterministically without API spend. The decomposition is sixteen fan-out research sub-tasks (one per CVE, parallel_group: research) plus one synthesize_consolidated_audit reducer that orders + validates + concatenates per-CVE outputs into the final /logs/agent/output.json. The wedge mechanism is volume × deterministic-rule-following load: a single agent's fidelity to ten extraction rules degrades by entry 7-8; sixteen sub-agents each apply the rules to one CVE in clean isolated context.
