"""Local regression and refusal cases. Run with python3 -m unittest -v test_profile_credit."""
import unittest
from examples import KEEP, REVIEW, NAMES, combinations, example
from profile_credit import check


class ProfileCreditTests(unittest.TestCase):
    def test_graph_variations(self):
        for lang, inline, reverse, role, case in combinations():
            with self.subTest(lang=lang, inline=inline, reverse=reverse, role=role, case=case):
                html, observed = example(lang, inline, reverse, role, case)
                result = check(html, observed)
                self.assertEqual(observed, result["observed"])
                self.assertEqual("review" if case in REVIEW else "keep", result["decision"])
                self.assertEqual(NAMES[lang][0] if case in REVIEW else None, result["suggested"])
                self.assertTrue(result["reason"])

    def test_only_publisher_changed(self):
        for lang in NAMES:
            personal, label = example(lang)
            company, _ = example(lang, case="company publishes")
            self.assertEqual(personal.replace("#person", "#employer", 1), company)
            self.assertEqual(check(personal, label)["decision"], "review")
            self.assertEqual(check(company, label)["decision"], "keep")

    def test_partial_text(self):
        html, label = example()
        end = html.index("</script>") + len("</script>")
        for pos in range(0, end, 3):
            self.assertIsNone(check(html[:pos], label)["suggested"])

    def test_ignored_nodes(self):
        html, shown = example()
        for tag in ("template", "noscript"):
            node = f'<{tag}><meta property="og:site_name" content="Other"></{tag}>'
            self.assertEqual(check(html, shown), check(html.replace("</head>", node + "</head>"), shown))

    def test_uncertain_names(self):
        page, shown = example("fa")
        self.assertIn("\u200c", shown)
        self.assertEqual(check(page, shown.replace("\u200c", ""))["decision"], "keep")

    def test_invalid_declarations(self):
        page, shown = example()
        for old, new in (("https://profile.example/", "https://@profile.example/"),
                         ("https://profile.example/", "https://profile.example:invalid/"),
                         ("https://profile.example/#person", "https://other.example/#person"),
                         ('property="og:site_name"', 'property="og:site_name" property="og:site_name"'),
                         ('"name": "Hana Farid"', '"name": null'),
                         ('"@id": "https://profile.example/#website"',
                          '"@id": "https://profile.example/#website", "name": "Other"')):
            self.assertIn(old, page)
            self.assertIsNone(check(page.replace(old, new), shown)["suggested"])

    def test_supplied_pair(self):
        from pathlib import Path
        for file, case in [("personal", "base"), ("company", "company publishes")]:
            raw = Path(__file__).with_name(file + ".html.txt").read_text(encoding="utf-8")
            self.assertEqual(raw, example(case=case)[0] + "\n")

    def test_fixture_counts(self):
        self.assertEqual(len(set(KEEP + REVIEW)), 33)
        self.assertEqual(len(list(combinations())), 792)


if __name__ == "__main__":
    unittest.main()
