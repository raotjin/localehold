import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import demo


class TestCLI(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        demo.build(self.root)

    def cli(self, *args, status=0):
        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).with_name("localehold.py").resolve()),
                *args,
            ],
            check=False,
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        if status == 2:
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        return json.loads(result.stdout)

    def test_blanked_translation_and_lost_name(self):
        issues = self.cli("new.csv", "--before", "old.csv", status=1)["issues"]
        self.assertEqual(
            {i["problem"] for i in issues},
            {"cleared translation", "placeholder mismatch"},
        )
        self.assertEqual(issues[0]["missing"], ["{user}"])

    def test_header_and_duplicate_entry(self):
        data = "Key,Source,ro\nx,hello,test\n"
        (self.root / "bad.csv").write_text(data + "x,hello,other\n")
        self.cli("bad.csv", status=2)

    def test_multiline_bom_and_optional_blanks(self):
        (self.root / "ok.csv").write_text(
            'Source,ro,fr\n"Hello,\n{name}",{name},\n', encoding="utf-8-sig"
        )
        self.assertEqual(self.cli("ok.csv")["filled"], {"fr": 0, "ro": 1})
        self.assertEqual(
            self.cli("ok.csv", "--require-all", status=1)["issues"][0]["line"], 3
        )

    def test_removed_locale_and_entry(self):
        (self.root / "empty.csv").write_text("Source,fr\n")
        issues = self.cli("empty.csv", "--before", "old.csv", status=1)["issues"]
        self.assertEqual(
            [i["problem"] for i in issues], ["removed locale", "removed entry"]
        )

    def test_bad_arguments(self):
        self.cli(status=2)

    def test_allowed_reordering(self):
        target = self.root / "localized.csv"
        target.write_text("Source,fr\n{name}:{n:int},{n:int}:{name}\n")
        self.assertEqual(self.cli("localized.csv")["issues"], [])
