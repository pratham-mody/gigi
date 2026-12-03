"""Unit test: every Social Practice scenario and test case file follows the contract.

Runs the checks in tools/sp_validate_scenarios.py on every s*.json and
tests_*.json file in src/gigi/activities/social_practice/scenarios/.
No gigi install needed.

    python -m unittest tests.test_sp_scenarios -v
"""

import importlib.util
import unittest
from pathlib import Path

VALIDATOR_PATH = Path(__file__).resolve().parent.parent / "tools" / "sp_validate_scenarios.py"

# Load the validator by file path (it is a script, not part of the gigi package).
_spec = importlib.util.spec_from_file_location("sp_validate_scenarios", VALIDATOR_PATH)
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)


class ScenarioFilesTest(unittest.TestCase):
    def test_all_scenario_files_follow_contract(self):
        results = validator.check_all()
        if not results:
            self.skipTest("No scenario files found yet in " + str(validator.SCENARIO_DIR))
        for path, problems in results:
            with self.subTest(file=path.name):
                message = "\n".join(
                    str(number) + ". " + problem
                    for number, problem in enumerate(problems, start=1)
                )
                self.assertEqual(problems, [], path.name + " has problems:\n" + message)


if __name__ == "__main__":
    unittest.main()
