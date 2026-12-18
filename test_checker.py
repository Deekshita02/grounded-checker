import json
from pathlib import Path
import unittest

from checker import check_claim


EXAMPLES = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf-8"))


class CheckerExampleTests(unittest.TestCase):
    def test_supported_example(self):
        case = next(item for item in EXAMPLES if item["name"] == "supported")
        self.assertEqual(check_claim(case["answer"], case["reference"])[0], case["expected"])

    def test_unsupported_example(self):
        case = next(item for item in EXAMPLES if item["name"] == "unsupported")
        self.assertEqual(check_claim(case["answer"], case["reference"])[0], case["expected"])

    def test_in_between_example(self):
        case = next(item for item in EXAMPLES if item["name"] == "in_between")
        self.assertEqual(check_claim(case["answer"], case["reference"])[0], case["expected"])

    def test_reference_can_contain_additional_numbers(self):
        self.assertNotEqual(
            check_claim("The plan costs 20 dollars.", "The plan costs 20 dollars for 12 months.")[0],
            "contradicted",
        )

    def test_changed_number_is_contradicted(self):
        self.assertEqual(
            check_claim("The plan costs 25 dollars.", "The plan costs 20 dollars.")[0],
            "contradicted",
        )

    def test_non_refundable_is_a_negation(self):
        self.assertEqual(
            check_claim("The ticket is non-refundable.", "The ticket is refundable.")[0],
            "contradicted",
        )
    def test_contradicted_negation(self):
        self.assertEqual(check_claim("The package was not returned.", "The package was returned.")[0], "contradicted")


if __name__ == "__main__":
    unittest.main()
