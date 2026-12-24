# Research and good-practice sources

Background for maintainers, not a requirement to read for each task. These sources support the design choices but are not evidence that this particular skill improves output. Test it.

- Doshi & Hauser (2024), *Generative AI enhances individual creativity but reduces the collective diversity of novel content*: https://doi.org/10.1126/sciadv.adn5290 — diversity across outputs matters, not merely one result.
- Zhang et al. (2026), *Verbalized Sampling*: https://proceedings.mlr.press/v306/zhang26hy.html — diversified candidate generation can counter typicality; our editorial candidate workflow is inspired by it, not an exact implementation of probability elicitation.
- Madaan et al. (2023), *Self-Refine*: https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html — iterative editing, subject to external factual verification.
- Anthropic skill authoring: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices — focused instructions and progressive disclosure.
- Agent Skills specification: https://agentskills.io/specification — metadata and optional references/scripts.
- AP generative AI standards: https://www.ap.org/the-definitive-source/behind-the-news/standards-around-generative-ai/ — reporting accountability and visual provenance.
- Google people-first content: https://developers.google.com/search/docs/fundamentals/creating-helpful-content — useful original content over manipulation.
- WCAG text contrast: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum — intended text contrast thresholds.
- Liang et al. (2023), *GPT detectors are biased against non-native English writers*: https://arxiv.org/abs/2304.02819 — detector scores are not authorship proof.
- https://github.com/blader/humanizer — contextual editing patterns, factual preservation; do not use as a detector or an evasion tool.
