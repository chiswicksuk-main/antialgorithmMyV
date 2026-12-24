# Antialgorithm Matsu v2

**Context, evidence and originality.** A fork of [mankidev/antialgorithm](https://github.com/mankidev/antialgorithm), adapted for J League Scout, Sorare Tactics and @MatsuyamaSorare. Creative work should be distinctive because the underlying insight is useful and specific, not because the prose is disguised.

Use for editorial angles, headlines, X hooks, articles, scouting, names, covers and data graphics. **Not** for PMOs, client briefings, availability records, forecasts, lineup audits or routine coding.

## Install

Clone the repository into the agent's skill directory with the folder name `antialgorithm`, for example:

```sh
git clone https://github.com/chiswicksuk-main/antialgorithmMyV ~/.claude/skills/antialgorithm
```

For a Claude Code project, the synchronized copy in `.claude/skills/antialgorithm/` is ready to use when this repository is the project. Other agents supporting the Agent Skills format can load the root skill in their own skill directory. Do not install both copies in the same agent scope. Explicitly ask for antialgorithm when you want it. Use normal format for routine tasks.

Python 3.10+ is needed for scripts; text work has no graphics dependency. Install graphics dependencies using:

```sh
python -m pip install -r scripts/requirements.txt
```

Install `rsvg-convert` (preferred), or install CairoSVG (`python -m pip install cairosvg`) and the platform's Cairo library. On Windows use `py -3` or `python`, on macOS/Linux `python3` as appropriate. Install Japanese-capable fonts such as Noto Sans CJK JP where needed. The font checker uses fontconfig, or fontTools plus installed font files when fontconfig is unavailable. It checks coverage, not the actual chosen face or final rendered glyph.

## Usage

```sh
python scripts/seed.py visual --football
python scripts/seed.py text --football --seed 42
python scripts/seed.py visual --keep "method=screen print" --no-log
python scripts/moves.py
python scripts/moves.py add "scouting: role fit before transfer history"
python scripts/rough.py input.svg output.svg --amount 1 --seed 42
python scripts/check.py output.svg --width 1200 --small 360
```

- `seed.py`: rolls a contextual prompt, skips recent values, supports `--keep`, `--only`, `--football`, `--no-log` and reproducible, non-persistent `--seed N`. Seed ideas aren't facts.
- `moves.py`: remembers short abstract creative decisions, not source content.
- `rough.py`: use only for suitable handmade decoration. `data-rough="off"` protects elements and descendant geometry, and amount zero copies the file unchanged. Keep data CSS independent of altered decorative shapes; inspect before/after for any style interactions.
- `check.py`: verifies likely SVG text bounds, overlap, size, installed CJK glyph support and approximate contrast (AA-oriented 4.5:1/3:1 thresholds). It renders at both chosen sizes. It does not certify WCAG, actual glyph choice, data accuracy or all clipping; use human inspection. For transparent backgrounds use `--background both` (default worst case), or `white`/`black` only when the destination is known.

## Private local history

History is stored **outside the repository**, under the OS/XDG state location (`~/.local/state/antialgorithm-matsu/<project>/history.jsonl` by default on Unix; LocalAppData on Windows). Set `ANTIALGORITHM_PROJECT` to a lowercase slug (for example `j-league-scout` or `patreon`) to keep separate histories.

Bash: `export ANTIALGORITHM_PROJECT=j-league-scout`

PowerShell: `$env:ANTIALGORITHM_PROJECT = 'j-league-scout'`

An explicit `ANTIALGORITHM_HISTORY` can point to a private file outside the repository. Never persist client documents, unpublished reports, paywalled content, private facts, raw articles or sensitive source URLs. Record only short reusable editorial moves. Use `--no-log` when appropriate. Explicit `--keep` values are excluded from seed logs. No external network service or analytics is called by history. Existing upstream history is not imported automatically.

## What changed

- Core editorial routing with dedicated evidence, platform, voice, anti-slop, creative and graphics guides.
- Facts before novelty; concise candidates from genuinely different lenses, followed by an editorial and fidelity check.
- Persistent scoped creative history, football-oriented seed prompts and reproducibility.
- Updated SVG processing, with stronger protection for data elements, exact zero-roughness, Japanese glyph coverage checks, contrast and input validation.
- Regression tests, a 50-case synthetic evaluation set and a blind comparison rubric. No improvement claim until benchmark results are collected.

The upstream visual workflow inspired the fork; scripts selectively incorporate upstream at commit [71e13cd5](https://github.com/mankidev/antialgorithm/tree/71e13cd50228f9191d941e969ed5cb4b3f952224). The upstream MIT licence remains intact. See [research notes](references/research.md).

## Development

Root `SKILL.md`, `references/`, `scripts/` and `LICENSE` are the canonical skill. The project-local Claude copy is generated, not separately edited.

```sh
python tools/sync_mirror.py --write
python tools/sync_mirror.py
python -m unittest discover -s tests -v
python evals/score.py --help
```

CI validates mirror parity, script compilation, the benchmark cases and regression tests; Linux includes SVG render checks. See [evaluation protocol](evals/README.md). The original showcase in `images/` is illustrative only, not a controlled benchmark.

MIT — see LICENSE.
