

import unittest

from Mentalhealth_resources import RESOURCES

class TestResources(unittest.TestCase):

    def test_resources_exist(self):
        self.assertGreater(len(RESOURCES), 0)

    def test_required_topics_exist(self):
        self.assertIn("Stress", RESOURCES)
        self.assertIn("Anxiety", RESOURCES)
        self.assertIn("Sleep", RESOURCES)
        self.assertIn("Self-Care", RESOURCES)
        self.assertIn("Social Well-Being", RESOURCES)

    def test_resources_are_lists(self):
        for topic in RESOURCES:
            self.assertIsInstance(RESOURCES[topic], list)

    def test_resources_are_not_empty(self):
        for topic in RESOURCES:
            self.assertGreater(len(RESOURCES[topic]), 0)

if __name__ == "__main__":
    unittest.main()