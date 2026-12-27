import sys
import unittest

from teamcity.unittestpy import TeamcityTestResult, TeamcityTestRunner


class SuiteResult(TeamcityTestResult):
    flow_id = None

    def get_flow_id(self, test_id):
        return self.flow_id

    def startTestRun(self):
        self.messages.testSuiteStarted('Custom suite', flowId=self.flow_id)

    def stopTestRun(self):
        self.messages.testSuiteFinished('Custom suite', flowId=self.flow_id)


class Example(unittest.TestCase):
    def test_pass(self):
        pass

    def test_failure(self):
        self.fail('suite failure')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        SuiteResult.flow_id = sys.argv[1]
    suite = unittest.TestSuite([Example('test_pass'), Example('test_failure')])
    TeamcityTestRunner(resultclass=SuiteResult).run(suite)
