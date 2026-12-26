"""Unit tests for markdown-ebook-compiler-lite (100% Python stdlib)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from md_ebook_lite import clean_wikilinks, compile_folder, strip_frontmatter


class TestMarkdownEbookLite(unittest.TestCase):
    def test_strip_frontmatter(self) -> None:
        meta, body = strip_frontmatter("---\ntitle: Demo\n---\n# Hello\nWorld")
        self.assertEqual(meta["title"], "Demo")
        self.assertIn("World", body)

    def test_clean_wikilinks(self) -> None:
        self.assertEqual(clean_wikilinks("See [[Note_A|Chapter A]] and [[Note_B]]"), "See Chapter A and Note_B")

    def test_compile_sample_chapters(self) -> None:
        repo = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp:
            out_html = Path(tmp) / "ebook.html"
            res = compile_folder(repo / "sample_chapters", out_html, "Test Book", "Jess")
            self.assertEqual(res["chapters"], 3)
            self.assertGreater(res["total_words"], 80)
            content = out_html.read_text(encoding="utf-8")
            self.assertIn("Table of Contents", content)
            self.assertNotIn("[[", content)
            self.assertNotIn("http://", content)
            self.assertNotIn("https://", content)

    def test_cli_json_mode(self) -> None:
        repo = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as tmp:
            out_html = Path(tmp) / "cli.html"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(repo / "md_ebook_lite.py"),
                    "--input", str(repo / "sample_chapters"),
                    "--out", str(out_html),
                    "--title", "CLI Test",
                    "--author", "Tester",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(proc.stdout)
            self.assertEqual(data["chapters"], 3)
            self.assertTrue(out_html.is_file())


if __name__ == "__main__":
    unittest.main()
