import copy
import json
import unittest
from pathlib import Path

from project_01_hew_product_discovery.validate import validate_register


class RequirementRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).parents[1] / "requirements.json"
        cls.payload = json.loads(path.read_text(encoding="utf-8"))

    def test_reference_register_is_valid(self):
        self.assertEqual(validate_register(self.payload), [])

    def test_duplicate_ids_are_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["requirements"].append(copy.deepcopy(payload["requirements"][0]))
        self.assertTrue(any("Duplicate requirement ID" in e for e in validate_register(payload)))

    def test_missing_acceptance_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        del payload["requirements"][0]["acceptance"]
        self.assertTrue(any("missing fields" in e for e in validate_register(payload)))

    def test_non_synthetic_classification_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["data_classification"] = "production"
        self.assertTrue(any("must be 'synthetic'" in e for e in validate_register(payload)))

    def test_unknown_priority_is_rejected(self):
        payload = copy.deepcopy(self.payload)
        payload["requirements"][0]["priority"] = "Critical"
        self.assertTrue(any("priority must be one of" in e for e in validate_register(payload)))


if __name__ == "__main__":
    unittest.main()
