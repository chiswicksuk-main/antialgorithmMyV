import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
NS = {"s": "http://www.w3.org/2000/svg"}
sys.path.insert(0, str(SCRIPTS))

SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
<rect width="1200" height="675" fill="white"/>
<g data-rough="off" id="data"><rect id="bar" x="100" y="100" width="300" height="25" fill="#0077aa"/>
<g><text id="label" x="100" y="95" font-size="28">42</text></g></g>
<text id="mixed" x="100" y="175" font-size="30"><tspan data-rough="off">Exact</tspan> words</text>
<line id="decor" x1="20" y1="300" x2="1180" y2="300" stroke="black"/>
</svg>"""


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)
        self.env = dict(os.environ, ANTIALGORITHM_HISTORY=str(self.folder / "history.jsonl"),
                        PYTHONDONTWRITEBYTECODE="1")
        self.env.pop("ANTIALGORITHM_MIGRATE_LEGACY", None)
        self.source = self.folder / "in.svg"
        self.source.write_text(SVG, encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def cli(self, script, *args, check=True, timeout=30, env=None):
        return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", check=check, timeout=timeout, env=env or self.env)

    def test_root_and_nested_data_are_preserved(self):
        dest = self.folder / "out.svg"
        self.cli("rough.py", self.source, dest, "--seed", 42)
        source, result = ET.parse(self.source).getroot(), ET.parse(dest).getroot()
        by_id = lambda r, ident: next(e for e in r.iter() if e.get("id") == ident)
        for ident in ("data", "bar", "label", "mixed"):
            self.assertEqual(ET.tostring(by_id(source, ident)), ET.tostring(by_id(result, ident)))
        self.assertNotEqual(ET.tostring(by_id(source, "decor")), ET.tostring(by_id(result, "decor")))
        root_off = self.folder / "root_off.svg"
        root_off.write_text(SVG.replace("<svg ", '<svg data-rough="off" ', 1), encoding="utf-8")
        self.cli("rough.py", root_off, dest, "--seed", 42)
        self.assertEqual(root_off.read_bytes(), dest.read_bytes())

    def test_zero_exact_and_invalid_amount(self):
        dest = self.folder / "out.svg"
        self.cli("rough.py", self.source, dest, "--amount", 0)
        self.assertEqual(self.source.read_bytes(), dest.read_bytes())
        for value in ("-1", "nan", "inf", "100"):
            self.assertNotEqual(self.cli("rough.py", self.source, dest, "--amount", value, check=False).returncode, 0)

    def test_rough_reproducible(self):
        a, b = self.folder / "a.svg", self.folder / "b.svg"
        self.cli("rough.py", self.source, a, "--seed", 42)
        self.cli("rough.py", self.source, b, "--seed", 42)
        self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_seed_deterministic_and_no_log(self):
        a = self.cli("seed.py", "visual", "--football", "--seed", 42)
        self.cli("moves.py", "add", "headline: comparison before opinion")
        b = self.cli("seed.py", "visual", "--football", "--seed", 42)
        self.assertEqual(a.stdout, b.stdout)
        self.assertIn("method:", a.stdout)
        rows = [json.loads(x) for x in (self.folder / "history.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["type"], "move")

    def test_seed_history_and_kept_private_axis(self):
        self.cli("seed.py", "text", "--keep", "setting=private-context-placeholder")
        self.cli("seed.py", "text", "--no-log")
        rows = [json.loads(x) for x in (self.folder / "history.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 1)
        self.assertNotIn("setting", rows[0]["seed"])
        self.assertNotIn("private-context-placeholder", json.dumps(rows))

    def test_recent_move_history_and_privacy_limit(self):
        self.cli("moves.py", "add", "preview: player role before form")
        self.assertIn("player role before form", self.cli("moves.py").stdout)
        self.assertNotEqual(self.cli("moves.py", "add", "https://example.invalid", check=False).returncode, 0)
        other = dict(self.env, ANTIALGORITHM_HISTORY=str(self.folder / "other.jsonl"))
        self.assertIn("no moves", self.cli("moves.py", env=other).stdout)

    def test_project_slug_isolation(self):
        env = dict(self.env, XDG_STATE_HOME=str(self.folder))
        env.pop("ANTIALGORITHM_HISTORY", None)
        a = dict(env, ANTIALGORITHM_PROJECT="j-league-scout")
        b = dict(env, ANTIALGORITHM_PROJECT="patreon")
        self.cli("moves.py", "add", "news: verified anchor", env=a)
        self.assertIn("verified anchor", self.cli("moves.py", env=a).stdout)
        self.assertIn("no moves", self.cli("moves.py", env=b).stdout)

    def test_cjk_missing_and_unverified_are_not_silent(self):
        import check
        root = ET.fromstring('<svg xmlns="http://www.w3.org/2000/svg"><text>松山</text></svg>')
        self.assertEqual(check.cjk_codepoints(root), {ord("松"), ord("山")})
        with patch.object(check.shutil, "which", return_value=None), patch.object(check, "file_glyph_coverage", return_value=None):
            self.assertIn("could not be verified", check.cjk_glyph_problems(root)[0])
        with patch.object(check.shutil, "which", return_value=None), patch.object(check, "file_glyph_coverage", return_value={ord("山")}):
            self.assertIn("U+5C71", check.cjk_glyph_problems(root)[0])
        with patch.object(check.shutil, "which", return_value=None), patch.object(check, "file_glyph_coverage", return_value=set()):
            self.assertEqual(check.cjk_glyph_problems(root), [])

    def test_contrast_ratio(self):
        import check
        import numpy as np
        self.assertAlmostEqual(check.ratio(check.luminance(np.array([255, 255, 255])),
                                          check.luminance(np.array([0, 0, 0]))), 21)
        self.assertAlmostEqual(check.ratio(0.5, 0.5), 1)

    @unittest.skipUnless(shutil.which("rsvg-convert"), "rsvg-convert not installed")
    def test_render_high_and_low_contrast(self):
        good = self.folder / "good.svg"
        good.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="400"><rect width="800" height="400" fill="white"/><text x="100" y="200" font-family="sans-serif" font-size="40" fill="black">Score 2:1</text></svg>', encoding="utf-8")
        bad = self.folder / "bad.svg"
        bad.write_text(good.read_text(encoding="utf-8").replace('fill="black"', 'fill="#dddddd"'), encoding="utf-8")
        ok = self.cli("check.py", good, "--out", self.folder / "good", "--width", 800, "--small", 360, check=False, timeout=90)
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        result = self.cli("check.py", bad, "--out", self.folder / "bad", "--width", 800, "--small", 360, check=False, timeout=90)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("low contrast", result.stdout)

    def test_eval_cases_are_unique_and_balanced(self):
        cases = json.loads((ROOT / "evals" / "cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 50)
        self.assertEqual(len({c["id"] for c in cases}), 50)
        for category in ("article", "x", "analysis", "scouting", "visual"):
            self.assertEqual(sum(c["category"] == category for c in cases), 10)
        self.assertTrue(all(c["prompt"] and c["guardrail"] for c in cases))

    def test_eval_fatal_and_partial_coverage(self):
        scores = self.folder / "scores.csv"
        scores.write_text("case_id,variant,accuracy,insight,voice,usefulness,readability,fatal,notes\n"
                          "article-01,v2,5,5,5,5,5,1,test\n"
                          "article-01,v1,5,5,5,5,5,0,test\n", encoding="utf-8")
        run = subprocess.run([sys.executable, str(ROOT / "evals" / "score.py"), str(scores)],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("coverage: 2/150", run.stdout)
        self.assertIn("v2: 1/50 cases; mean 0.0; fatal failures 1", run.stdout)

    def test_canonical_mirror(self):
        run = subprocess.run([sys.executable, str(ROOT / "tools" / "sync_mirror.py")],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
