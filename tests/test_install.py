import unittest
from gaussianlab.core import METHODS, WEIGHTS
from gaussianlab.install import install


class Installation(unittest.TestCase):
    def test_recipes(self):
        for method, entry in METHODS.items():
            self.assertEqual(len(entry["revision"]), 40)
            instructions = install(method, dry_run=True)
            self.assertIn("conda", instructions["commands"][0])
            self.assertNotIn("/data3/", str(instructions))

    def test_weights(self):
        self.assertEqual(len(WEIGHTS), 4)
        self.assertTrue(all(len(h) == 64 for h in WEIGHTS.values()))
