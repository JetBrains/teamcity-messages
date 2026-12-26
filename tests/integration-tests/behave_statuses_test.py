# coding: utf8
import os

import pytest

import virtual_environments
from service_messages import parse_service_messages, match, ServiceMessage
from test_util import run_command, get_teamcity_messages_root

@pytest.fixture(scope='module', params=["behave==1.2.6", "behave"])
def venv(request):
    """
    Prepares a virtual environment for behave.
    :rtype : virtual_environments.VirtualEnvDescription
    """
    return virtual_environments.prepare_virtualenv([request.param])


def test_step_with_exception(venv):
    output = run(venv, arguments="Simple.feature")
    fail_service_message = match(parse_service_messages(output), ServiceMessage('testFailed', {'name': 'Given I like BDD'}))
    error = fail_service_message.params['message']
    assert error is not None, 'Empty error message'
    assert 'raise RuntimeError("Failed step")' in error, 'Raised error is not mentioned in the error message'


def run(venv, options="", arguments=""):
    behave_wd = os.path.join(get_teamcity_messages_root(), "tests", "guinea-pigs", "behave")
    cwd = os.path.join(behave_wd, "statuses")
    behave = " ".join([os.path.join(venv.bin, "python"), os.path.join(behave_wd, "_behave_runner.py"), options, arguments])
    return run_command(behave, cwd=cwd)


@pytest.mark.parametrize("continue_after_failure", [False, True])
def test_steps_after_failure(venv, continue_after_failure):
    options = "-D continue_after_failed_step=yes" if continue_after_failure else ""
    output = run(venv, options=options, arguments="Continue.feature")
    events = [(m.name, m.params['name']) for m in parse_service_messages(output)
              if m.name != 'testStdErr']
    following_step = 'Then the next step runs'
    expected = [
        ('testSuiteStarted', 'Continue'),
        ('testSuiteStarted', 'Failure'),
        ('testStarted', 'Given an assertion fails'),
        ('testFailed', 'Given an assertion fails'),
        ('testFinished', 'Given an assertion fails'),
        ('testStarted', following_step),
    ]
    if not continue_after_failure:
        expected.append(('testIgnored', following_step))
    assert events == expected + [
        ('testFinished', following_step),
        ('testSuiteFinished', 'Failure'),
        ('testSuiteStarted', 'Following scenario'),
        ('testStarted', following_step),
        ('testFinished', following_step),
        ('testSuiteFinished', 'Following scenario'),
        ('testSuiteFinished', 'Continue'),
    ]


def test_skipped_step_at_feature_end(venv):
    output = run(venv, arguments="LastStep.feature")
    messages = parse_service_messages(output)
    ignored = match(messages, ServiceMessage('testIgnored', {'name': 'Then the next step runs'}))
    assert ignored.params['message'] == 'Prev. step failed. Rest part of scenario is skipped'
