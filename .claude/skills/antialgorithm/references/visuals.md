# Visual direction and data integrity

Use with SKILL.md when making posters, covers, editorial illustrations, graphics, charts, SVGs, layouts or interfaces.

Find the visual idea in the subject: a club's real place, pitch, city, stadium, time of day, tactical shape, actual data, or the user's project. Choose one strong visual decision. Club colours are a starting point, not a universal template. Use real and relevant imagery for documentary purposes only when authorised, credited and appropriately sourced. Do not use crests, J.League/Sorare logos or player photos unless the user supplies them for the piece or explicitly establishes rights/permission. A synthetic illustration is not a match photo; label it appropriately. Do not recreate a proprietary interface exactly.

## Method and appearance

Do not treat smoothness, geometry or polish as proof that an image was made by AI. If a standard template is not useful, choose a visual method that supports the subject:
- Print/paint: sparse inks, uneven registration, paper texture, marks from the material.
- Screens/machines: pixels, grids, native type, meaningful electronic states; e.g. a scoreboard. Keep accurate display information clean.
- Camera/science: plausible framing, light and material behaviour; never use generated imagery as verified documentary evidence.
- Materials/light: seams, thickness, reflections appropriate to the material.

Make genuine method-specific marks, not a noise filter or gratuitous wobble. Use `rough.py` only for hand-made stylisations, never for a broadcast graphic, chart, clean dashboard, photo, CAD render or data mark. Keep SVGs reasonably small (about 200 KB is a guide, not a hard limit), and use the image tool appropriate to the brief.

## Football and data graphics

The essential elements stay exact and legible: teams, scoreline, date/time (JST where applicable), spelling, headline, relevant stat, unit, comparison, source and credit. Include only information the reader needs. A chart is not decoration.

- Wrap every functional element and data mark (bars, points, lines, axes, labels and numbers) in `<g data-rough="off">` or mark the element itself. The roughener must never alter those elements. Keep data layers independent of surrounding decorative geometry and CSS sibling selectors; use explicit classes/IDs or inline styles. Verify before/after rendering, including glyphs, positions and values.
- Maintain data units, scales, axis labels, baseline/truncation disclosures and legible comparisons. Use actual supplied/verified figures only. Show uncertainty where required.
- For X or Substack use 1200×675 as the fallback if unspecified and appropriate; follow destination aspect ratios and user preference. Check real mobile previews (e.g. 360–400 px wide) and a thumbnail; icon-scale legibility is for the overall silhouette, not tiny details.
- Include meaningful alt text or a nearby accessible text representation for web graphics. Do not rely on colour alone to encode distinctions. Target WCAG 2.2 AA contrast for functional text: 4.5:1 ordinarily or 3:1 for large text; important non-text UI/data marks should meet applicable 3:1 guidance. A raster heuristic isn't proof of WCAG conformance.
- For Japanese labels, explicitly set an appropriate Japanese-capable font stack (e.g. Noto Sans CJK JP), verify glyph coverage/rendered text, and never accept tofu boxes or substituted wrong characters.
- Keep standard UI layouts or a clean grid where usability and alignment matter. Give the screen a purpose-specific hierarchy without gimmicks. Maintain predictable interaction, visible focus, adequate contrast, and readable labels.

## Checking workflow

Use `python scripts/rough.py in.svg out.svg --seed 42 --amount 1` only for eligible decorative hand-made layers; `--amount 0` is an exact no-op. Keep unprocessed original. Use `python scripts/check.py file.svg --width 1200 --small 360` (choose real target dimensions; `--min-text` adjusts the size heuristic, not contrast). If dependencies are missing, install as documented or report that automated checks could not run; still inspect intended-size renders. Correct every warning or explicitly resolve it manually and rerun.

The checker detects some clipping, overlaps, size, contrast and installed CJK glyph coverage. It cannot guarantee actual chosen font, paths used as text, exact chart values, every contrast region, accessibility or source consistency. Visually inspect both renders, compare data to inputs, check trademark/photo provenance and ensure all necessary values, units and qualifications survive. No publication on unchecked factual graphics.
