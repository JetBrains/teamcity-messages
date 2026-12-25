import io
import sys
import unittest

import pytest

from teamcity.messages import TeamcityServiceMessages
from teamcity.unittestpy import TeamcityTestResult


@pytest.fixture
def error_case():
    test = unittest.FunctionTestCase(lambda: None)
    result = TeamcityTestResult()
    output = io.BytesIO()
    result.messages = TeamcityServiceMessages(output)
    result.failfast = True
    result.startTest(test)
    return result, test, output


def check_error(result, test, output, expected):
    result.stopTest(test)
    assert result.shouldStop
    assert not result.wasSuccessful()
    assert len(result.errors) == 1
    assert result.errors[0][0] is test
    assert expected in result.errors[0][1]
    assert test.id() in result.failed_tests
    messages = output.getvalue().decode('utf-8')
    assert messages.count("##teamcity[testFailed ") == 1
    assert "message='Error'" in messages
    assert expected in messages


def test_testtools_error(error_case):
    pytest.importorskip('testtools')
    from testtools.content import text_content
    from testtools.testresult.real import ExtendedToOriginalDecorator

    result, test, output = error_case
    ExtendedToOriginalDecorator(result).addError(test, details={
        'traceback': text_content(u'AttributeError: missing log'),
        'context': text_content(u'worker 42'),
    })
    check_error(result, test, output, 'AttributeError: missing log')
    assert b'worker 42' in output.getvalue()
    assert '_StringException' not in result.errors[0][1]


def test_empty_error_details(error_case):
    result, test, output = error_case
    result.addError(test, details={})
    check_error(result, test, output, 'No error details supplied')


def test_unittest_error(error_case):
    result, test, output = error_case
    try:
        raise RuntimeError('legacy error')
    except RuntimeError:
        result.addError(test, sys.exc_info())
    check_error(result, test, output, 'RuntimeError: legacy error')
    assert 'Traceback' in result.errors[0][1]


def test_nonempty_error_details(error_case):
    class Text(object):
        def as_text(self):
            return u'details from adapter \u2603'

    result, test, output = error_case
    class Binary(object):
        def as_text(self):
            raise ValueError('not text')

    result.addError(test, details={'context': Text(), 'file': Binary()})
    check_error(result, test, output, u'context: details from adapter \u2603')
    assert b'file: <binary content>' in output.getvalue()


def test_invalid_error_arguments(error_case):
    result, test, _ = error_case
    with pytest.raises(TypeError):
        result.addError(test)
    with pytest.raises(TypeError):
        result.addError(test, (RuntimeError, RuntimeError('error'), None), details={})
    assert not result.errors


def test_legacy_extra_argument(error_case):
    result, test, output = error_case
    result.addError(test, (RuntimeError, RuntimeError('legacy extra'), None), 'extra')
    check_error(result, test, output, 'legacy extra')


def test_positional_details(error_case):
    result, test, output = error_case
    result.addError(test, None, {})
    check_error(result, test, output, 'No error details supplied')
