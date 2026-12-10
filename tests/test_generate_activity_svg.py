#!/usr/bin/env python3
"""Tests pour scripts/generate_activity_svg.py — fonction esc() et structure SVG."""
import os
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from generate_activity_svg import esc


class TestEsc(unittest.TestCase):
    def test_ampersand(self):
        self.assertEqual(esc("a & b"), "a &amp; b")

    def test_less_than(self):
        self.assertEqual(esc("<tag>"), "&lt;tag&gt;")

    def test_html_injection(self):
        self.assertEqual(esc('<script>alert("x")</script>'),
                         "&lt;script&gt;alert(\"x\")&lt;/script&gt;")

    def test_no_special_chars(self):
        self.assertEqual(esc("hello world"), "hello world")

    def test_empty(self):
        self.assertEqual(esc(""), "")


class TestSvgStructure(unittest.TestCase):
    """Vérifie que le SVG généré (avec gh() mocké) contient les éléments attendus."""

    def test_svg_contains_expected_elements(self):
        fake_repos = [
            {"name": "repo1", "fork": False, "stargazers_count": 5, "forks_count": 2,
             "open_issues_count": 1, "pushed_at": "2026-12-10T10:00:00Z"},
            {"name": "repo2", "fork": True, "stargazers_count": 99, "forks_count": 99,
             "open_issues_count": 99, "pushed_at": "2026-12-10T11:00:00Z"},
        ]
        fake_commits = [{"commit": {"message": "fix: bug corrigé\n\ndétails"}}]

        def fake_gh(path):
            if "repos?per_page" in path:
                return fake_repos
            if "commits?per_page=100" in path:
                return fake_commits * 3  # 3 commits cette semaine
            if "commits?per_page=1" in path:
                return fake_commits
            return []

        import generate_activity_svg as mod
        with patch.object(mod, "gh", side_effect=fake_gh), \
             patch("os.makedirs"), \
             patch("builtins.open", MagicMock()) as mock_open:
            # Simuler main() en capturant le SVG écrit
            handle = MagicMock()
            mock_open.return_value.__enter__.return_value = handle
            try:
                mod.main()
            except Exception:
                pass
            svg_content = handle.write.call_args[0][0] if handle.write.called else ""

        self.assertIn("<svg", svg_content)
        self.assertIn("repo1", svg_content)
        self.assertNotIn("repo2", svg_content)  # fork exclu
        self.assertIn("fix: bug corrigé", svg_content)


if __name__ == "__main__":
    unittest.main()
