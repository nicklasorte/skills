"""Tests for comment handling. Run: python3 scripts/test_comment_handling.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SRC = """function y = demo_rev1(x)
%DEMO_REV1 Demo.
bs_eirp=50.5;  % was 62 dBm
% EQ: y = x + 41.5 (dB),
% where x is the received power.
y = x + bs_eirp;
%%%%RANDOM: uniform draws
v = [1 2 ... first 88
  7];
%{
CHECK: old value 77
%}
in_ratio = -6;  % I/N (dB). TODO: source not stated
s = 'EQ: 33% of';  %#ok<NASGU>
% FREQ: is not a tag.
string_prop_model='ITM';  % model
tf_clutter=true;  % flag
noise_dBm = -174 + 5;  % noise
c{1,5}=10;  %%%%Height
z = 3;  % CACHE: tf_recalc=1 forces a new run
end
"""


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(HERE, script), *args], capture_output=True, text=True)


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.repos = os.path.join(self.d.name, "repos")
        os.makedirs(os.path.join(self.repos, "r"))
        self.m = os.path.join(self.repos, "r", "demo_rev1.m")
        with open(self.m, "w", newline="") as f:
            f.write(SRC.replace("\n", "\r\n"))

    def tearDown(self):
        self.d.cleanup()

    def cite(self, sentence, line):
        p = os.path.join(self.d.name, "d.md")
        with open(p, "w") as f:
            f.write(f"{sentence} (`r/demo_rev1.m:{line}`).\n")
        return run("check_citations.py", p, "--repos", self.repos)

    def test_numbers(self):
        # (sentence, cited lines, expected flag or None)
        cases = [("The EIRP is 50.5 dBm", 3, None),
                 ("The EIRP is 62 dBm", 3, "NUMBER_ONLY_IN_COMMENT"),
                 ("The offset is 41.5 dB", "4-6", "NUMBER_ONLY_IN_COMMENT"),
                 ("The old value is 77", "10-12", "NUMBER_ONLY_IN_COMMENT"),
                 ("The value is 88", "8-9", "NUMBER_ONLY_IN_COMMENT"),
                 ("The value is 7", "8-9", None),
                 ("The share is 33", 14, None),  # inside a string, so it is code
                 ("The value is 99", 3, "NUMBER_NOT_IN_LINES"),
                 ("A comment says 62 dBm (comment)", 3, None),
                 ("The sum is 99 (derived)", 3, None)]
        for s, ln, want in cases:
            r = self.cite(s, ln)
            with self.subTest(s):
                self.assertEqual(r.returncode, 1 if want else 0, r.stdout + r.stderr)
                if want:
                    self.assertIn(want, r.stdout)

    def test_tags(self):
        out = os.path.join(self.d.name, "o")
        r = run("trace_matlab.py", self.m, "--repos", self.repos, "--out", out)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(out, "trace.json")) as f:
            tags = [t for v in json.load(f)["comment_tags"].values() for t in v]
        got = [(t["tag"], t["line"], t["code_line"]) for t in tags]
        # Hand count from SRC: standalone tags point to the next code line.
        self.assertEqual(got, [("EQ", 4, 6), ("RANDOM", 7, 8), ("CHECK", 11, 13), ("TODO", 13, 13), ("CACHE", 20, 20)])
        self.assertEqual(tags[0]["text"], "y = x + 41.5 (dB), where x is the received power.")
        with open(os.path.join(out, "trace.json")) as f:
            const = {c["name"]: (c["value"], c["comment"]) for v in json.load(f)["constants"].values() for c in v}
        self.assertEqual(const["string_prop_model"], ("'ITM'", "model"))
        self.assertEqual(const["tf_clutter"], ("true", "flag"))
        self.assertEqual(const["noise_dBm"], ("-174 + 5", "noise"))
        self.assertEqual(const["c{1,5}"], ("10", "Height"))
        with open(os.path.join(out, "trace.md")) as f:
            self.assertIn("## Tagged comments", f.read())


if __name__ == "__main__":
    unittest.main()
