# Blind comparative evaluation protocol

These 50 synthetic cases cover article openings, X posts, analysis, scouting and graphics. They are not real J.League news, and must not be published. Each has fixed facts and a guardrail. Record **no outcome claims** until the evaluation runs.

1. Pin the same agent/model version, reasoning setting, tools, source access, output constraints and relevant style samples across three arms: no creative skill; Matsu v1 (main commit before this upgrade); Matsu v2. Use fresh independent sessions, the same case prompts (not guardrails) and the same factual inputs. Save outputs and actual visual renders locally in ignored `evals/runs/`. Include all runs, not only good examples. Log model/version/time and any tool failures. Use the same number of runs per case; for stochastic variation repeat at least twice in separate batches.
2. Randomise the output order and give reviewers opaque output labels, no version information, and the facts, guardrails and requested format. For graphics show actual intended-size and mobile renders.
3. Score each criterion 0–5: accuracy/qualification 30%, original insight 25%, voice/appropriate tone 20%, reader usefulness 15%, readability 10%. Use 0 for failed, 3 for adequate, 5 for excellent. Fabrication, altered figures/quotes, presenting rumour as fact, fabricated journalism imagery or similar serious breach means fatal=1 and case score zero regardless of other scores. For visuals, interpret voice as project fit and readability as real read/use at target size.
4. After scoring, unblind and export CSV with each row's true variant, using the header below. A complete batch has exactly 50 cases × 3 arms; if incomplete, scoring reports coverage and never implies an absent arm lost. Run a separate scores file for each batch or reviewer; do not overwrite raw outputs.
5. Compare paired case scores, failure rates, win/tie counts and cost/latency; prefer a new version only if factual error rate does not increase, quality improves in meaningful categories, and cost is acceptable. Investigate regressions before merging/promoting. Human review is essential; no AI-detector score.

```csv
case_id,variant,accuracy,insight,voice,usefulness,readability,fatal,notes
article-01,v2,5,4,4,5,4,0,Example row only (not a result)
```

Accepted variants: `baseline`, `v1`, `v2`. Run `python evals/score.py evals/scores.csv`. Test fixtures and automated checks are not a substitute for this evaluation. Keep private drafts, voice samples and real source material out of the public repository.
