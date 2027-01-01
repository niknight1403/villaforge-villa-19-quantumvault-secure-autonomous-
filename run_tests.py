import unittest

if __name__ == "__main__":
    suite = unittest.defaultTestLoader.discover("tests")
    if not suite.countTestCases():
        raise SystemExit("No tests discovered")
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
