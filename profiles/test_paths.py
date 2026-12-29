"""Local build tests for the byline manifest."""
from pathlib import Path
import json
import unittest
from tempfile import TemporaryDirectory
from audit_paths import audit, run

root = Path(__file__).parent
manifest = root / "paths.json"
row = json.loads(manifest.read_text(encoding="utf-8"))[0]
study = (root / row["page"]).read_text(encoding="utf-8")
profile = (root / row["profile"]).read_text(encoding="utf-8")


class PathTests(unittest.TestCase):
    def test_primary(self):
        outcome, = run(manifest)
        self.assertEqual(outcome["review"], ["profile_reader"])
        self.assertEqual(outcome["suggested"], row["site"])

    def test_clean(self):
        outcome = audit(dict(row, profile_label=row["site"]), study, profile)
        self.assertFalse(outcome["review"])
        self.assertIsNone(outcome["suggested"])

    def test_other_language_and_url(self):
        for other in (profile.replace('lang="en"', 'lang="fa"'),
                      profile.replace('href="https://profile.example/en/"', 'href="/wrong/"')):
            self.assertIsNone(audit(row, study, other)["suggested"])

    def test_broken_link(self):
        for bad in (study.replace("<a ", "<a hrefbad='x' ").replace('href="../">Hana', 'href="/wrong/">Hana'),
                    study.replace("Hana Farid</a>", "Read more</a>"),
                    study.replace("<p>By", "<template>By").replace("</a></p>", "</a></template>")):
            outcome = audit(row, bad, profile)
            self.assertIn("named_link", outcome["review"])
            self.assertIsNone(outcome["suggested"])

    def test_link_relationship(self):
        altered = study.replace('rel="author"', 'rel="other"')
        self.assertIn("rel_author", audit(row, altered, profile)["review"])

    def test_contradiction(self):
        company = (root / "company.html.txt").read_text(encoding="utf-8")
        self.assertIsNone(audit(row, study, company)["suggested"])

    def test_manifest_boundary(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.json"
            for name in ("../profile.html", "/profile.html", "file:///profile.html"):
                path.write_text(json.dumps([dict(row, page=name)]), encoding="utf-8")
                with self.assertRaises((ValueError, OSError)):
                    run(path)


if __name__ == "__main__":
    unittest.main()
