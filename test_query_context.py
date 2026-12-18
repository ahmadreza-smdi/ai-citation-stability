import unittest
from query_context import analyze, overlap, read, scope


class Context(unittest.TestCase):
    def test_inputs(self):
        data = read("queries.csv")
        self.assertEqual(len(data), 77)
        self.assertEqual(len({(r["pair"], r["answer"], r["action"]) for r in data}), 52)
        self.assertEqual(len({(r["pair"], r["answer"], r["query"]) for r in data}), 77)

    def test_search_text(self):
        counts = analyze()["counts"]
        self.assertEqual(counts["none"], {"none": 7, "partial": 11, "same": 3})
        self.assertEqual(counts["same"], {"none": 0, "partial": 1, "same": 0})
        self.assertEqual(counts["partial"], {"none": 0, "partial": 1, "same": 1})

    def test_confounding(self):
        data = analyze()["details"]
        stable = {p for p, r in data.items() if r["citations"] == "same"}
        self.assertEqual(stable, {"Q02", "Q03", "Q14", "Q15"})
        same_sites = [r for r in data.values() if r["scope"] == "same_sites"]
        self.assertEqual(len(same_sites), 4)
        self.assertEqual({r["topic"] for r in same_sites}, {"document"})

    def test_missing_is_not_the_same_as_unfiltered(self):
        with self.assertRaises(ValueError):
            overlap(set(), set())
        self.assertEqual(scope({"none"}, {"none"}), "unfiltered")
        self.assertEqual(scope({"none", "D01"}, {"D01"}), "remaining")
        self.assertEqual(scope({"D01"}, {"D02"}), "different_sites")


if __name__ == "__main__":
    unittest.main()
