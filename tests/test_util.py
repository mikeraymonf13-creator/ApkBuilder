import os
import sys
import unittest
from utils.util import cmd_is_available, get_bin

class TestUtil(unittest.TestCase):
    def test_cmd_is_available_true_for_existing_bin(self):
        self.assertTrue(cmd_is_available("python3"))

    def test_cmd_is_available_false_for_nonexistent_bin(self):
        self.assertFalse(cmd_is_available("nonexistent_binary_xyz_12345"))

    def test_cmd_is_available_explicit_path(self):
        python_executable = sys.executable
        self.assertTrue(cmd_is_available(python_executable))
        self.assertFalse(cmd_is_available("/tmp/non_existent_binary_path_xyz"))

    def test_get_bin(self):
        path = get_bin("python3")
        self.assertIsNotNone(path)
        self.assertTrue(path.endswith("python3"))

    def test_caching_behavior(self):
        from unittest.mock import patch
        import utils.util as util
        # Isolate the module-level cache: mocked entries are discarded and the
        # original contents restored after the test, even if an assertion fails.
        cache_patcher = patch.dict(util._bin_cache, {}, clear=True)
        cache_patcher.start()
        self.addCleanup(cache_patcher.stop)

        # Successful lookups are cached: PATH is scanned only once
        with patch("utils.util.shutil.which", return_value="/usr/bin/python3") as which:
            self.assertEqual(get_bin("python3"), "/usr/bin/python3")
            self.assertEqual(get_bin("python3"), "/usr/bin/python3")
            self.assertEqual(which.call_count, 1)

        # Misses are not cached: a tool that appears later is still found
        with patch("utils.util.shutil.which", return_value=None) as which:
            self.assertIsNone(get_bin("late_tool"))
            self.assertIsNone(get_bin("late_tool"))
            self.assertEqual(which.call_count, 2)
        with patch("utils.util.shutil.which", return_value="/usr/bin/late_tool"):
            self.assertEqual(get_bin("late_tool"), "/usr/bin/late_tool")

if __name__ == "__main__":
    unittest.main()
