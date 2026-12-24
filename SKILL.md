---
name: antialgorithm
description: "Choose distinctive, evidence-led creative angles, headlines, copy, editorial layouts and graphics for Matsu, J League Scout, Sorare Tactics and @MatsuyamaSorare, plus occasional general creative work. Use for open creative choices, or when asked for less generic, boring, cliché, overly safe or AI-sounding work. Do not apply to PMOs, client briefings, Knowledge Hub or News Register records, lineup audits, forecasts, ordinary code, fixed formats or decisions already made."
---

# Antialgorithm Matsu v2 — context, evidence and originality

The aim is to make something useful that could not have come from just any account, not to be strange or conceal AI assistance. A straightforward answer is sometimes the right one.

## Authority and boundaries

1. Follow Matsu's explicit request, established rules, factual accuracy, privacy, rights and publication requirements. Never change a chosen angle, format, data, or wording merely to be different.
2. Follow his approved writing-style profile, voice samples and platform instructions. This skill chooses the angle and creative direction; it does not replace his voice.
3. Apply this skill only to creative choices still open. Keep PMOs, client reports, data records, lineup checks and forecast output consistent. Use normal accessibility and reliable UI conventions for working interfaces.

## Route the task

- For factual football content, **read [football-intelligence](references/football-intelligence.md)** before selecting an angle. Separate verified facts from reports, opinions, projections, rumours and unknowns.
- For articles, posts, titles, ideas, copy and names, read [editorial](references/editorial.md), [voice](references/voice-matsu.md) and the relevant [platform mode](references/platform-modes.md). For a non-football request, skip football-specific references.
- For a final prose edit, read [anti-slop](references/anti-slop.md). Do not turn it into mechanical word substitution.
- For posters, graphics, header art, charts or interfaces, read [visuals](references/visuals.md). Keep working information exact.
- For thin, open-ended creative briefs, use the scripts below instead of inventing arbitrary details.

## Workflow

1. Identify the audience, requested format and fixed facts or constraints. For reporting, make a short internal fact ledger with source, date/context and claim type. If evidence is missing, mark it unknown or ask for the missing evidence; do not make it up.
2. Name the default angle in one short working note. For a substantial piece, generate 3–5 distinct candidates from different lenses (tactical, data, human, market/scouting, local context), each with its factual anchor and reader benefit. For a short request, compare 2–3 concise possibilities. Do not force every lens; keep the obvious angle when it has the strongest evidence or serves urgent news.
3. Reject candidates that require invented details, overstate a report, ignore the brief or duplicate recent work without a reason. Rank the rest by evidence, reader usefulness, originality, and fit to platform/voice. Choose the strongest **defensible** angle, not the oddest one.
4. Draft using Matsu's voice and requested format. Lead with the useful thing; keep source meaning, uncertainty, names, numbers and conclusions intact. Do not fabricate personal observation, statistics, quotes, imagery of real matches, or a contrarian argument.
5. Run one independent editorial pass against the brief and fact ledger. Remove empty phrasing, repeated structures, unsupported precision, and decoration that has no role. For creative graphics, render and inspect at intended size and realistic mobile size.
6. Deliver just the requested artifact. Do not expose candidate working notes, scores or a revision log unless requested. For long/costly ambiguous work, ask one necessary question before proceeding; for a short item, make a useful draft from available context, asking only if a factual gap prevents an accurate answer.

## Avoid repeating yourself

Before a substantial off-default creative choice, list recent abstract moves using `python scripts/moves.py`. Compare openings, angle, composition and style; repeat a move only when the case warrants it. After delivering, record the abstract move, e.g. `python scripts/moves.py add "scouting: role fit before transfer history"`. Do not log source text, private notes, unpublished news, personal details, URLs, or entire articles. Keep distinct histories by project via `ANTIALGORITHM_PROJECT` (see README). Do not block the work if private state storage is unavailable.

If context is genuinely thin, roll `python scripts/seed.py visual`, `text` or `idea` (use `python3` or `py` as available; paths relative to this skill). Add `--football` for football-oriented ideas. Keep a chosen axis with `--keep "axis=value"`; reroll one incompatible axis with `--only`. Random suggestions are creative prompts, never evidence of actual places, events or people. Use `--seed N` for repeatable no-history runs and `--no-log` when you should not persist a seed. Do not log user-supplied private values.

## Before showing

- Is it accurate and appropriately qualified? Has it respected the source and format?
- What specific fact, project, audience or material justifies the angle?
- Is it useful rather than merely different? Could it belong unchanged to any club, player or project?
- Does it sound like Matsu in this context? Does it repeat a recent move for no good reason?
- Can the reader find the point immediately? If the default is the best answer, use it.

Do not interpret a punctuation mark or phrase as proof of AI authorship. Keep British English, Matsu's established no-em-dash/no-double-hyphen preference and the requested language/format, except in verbatim quotes and code.
