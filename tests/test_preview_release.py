"""Offline regression checks for the rolling release and stable downloads."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PreviewReleaseTests(unittest.TestCase):
    def test_stable_downloads_follow_latest(self):
        for name in ("README.md", "README.en.md"):
            doc = (ROOT / name).read_text(encoding="utf-8")
            for asset in ("PasswortGenerator-Setup-x64.exe", "PasswortGenerator-x86_64.AppImage"):
                self.assertIn("/releases/latest/download/" + asset, doc)
            self.assertNotRegex(doc, r"/releases/download/v\d+\.")

    def test_tag_follows_verified_build_before_cleanup(self):
        workflow = (ROOT / ".github/workflows/unstable.yml").read_text(encoding="utf-8")
        publish = workflow.split("  publish-unstable-prerelease:", 1)[1]
        self.assertNotRegex(publish, r"Stable v\d+\.")
        steps = [
            'assert asset.get("digest")',
            'git/ref/heads/unstable"',
            'PATCH "repos/$GITHUB_REPOSITORY/git/refs/tags/unstable"',
            '-f sha="$GITHUB_SHA"',
            'git/ref/tags/unstable"',
            'gh release edit unstable',
            'releases/assets/$id',
        ]
        positions = [publish.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions))
