import unittest

from teamcity.unittestpy import TeamcityTestRunner


class TestLocals(unittest.TestCase):
    def test_pass(self):
        passing_local = "private passing value"
        with self.subTest(i=0):
            self.assertTrue(passing_local)

    @unittest.expectedFailure
    def test_expected_failure(self):
        expected_local = 23
        self.fail("known failure")

    def test_error(self):
        error_local = 12
        raise RuntimeError("boom")

    def test_failure(self):
        failure_local = 34
        self.fail("failed")

    def test_subtests(self):
        with self.subTest(i=1):
            sub_local = 56
            self.fail("subtest failure")
        with self.subTest(i=2):
            sub_local = 78
            large_local = "x" * (1024 * 1024 + 1)
            raise RuntimeError("subtest error")


class TestSetup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        setup_local = 90
        raise RuntimeError("setup error")

    def test_unreachable(self):
        pass


if __name__ == '__main__':
    unittest.main(testRunner=TeamcityTestRunner)
