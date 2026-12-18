try:
    from contextlib2 import contextmanager
except Exception:
    from contextlib import contextmanager


@contextmanager
def block(messages, name, flowId=None):
    messages.blockOpened(name, flowId)
    try:
        yield
    finally:
        messages.blockClosed(name, flowId)


@contextmanager
def compilation(messages, compiler):
    messages.compilationStarted(compiler)
    try:
        yield
    finally:
        messages.compilationFinished(compiler)


@contextmanager
def testSuite(messages, name):
    messages.testSuiteStarted(name)
    try:
        yield
    finally:
        messages.testSuiteFinished(name)


@contextmanager
def test(messages, testName, captureStandardOutput=None, flowId=None, testDuration=None):
    messages.testStarted(testName=testName, captureStandardOutput=captureStandardOutput, flowId=flowId)
    try:
        yield
    finally:
        messages.testFinished(testName=testName, testDuration=testDuration, flowId=flowId)


@contextmanager
def progress(messages, message):
    messages.progressStart(message)
    try:
        yield
    finally:
        messages.progressFinish(message)


@contextmanager
def serviceMessagesDisabled(messages, flowId=None):
    messages.disableServiceMessages(flowId=flowId)
    try:
        yield
    finally:
        messages.enableServiceMessages(flowId=flowId)


@contextmanager
def serviceMessagesEnabled(messages, flowId=None):
    messages.enableServiceMessages(flowId=flowId)
    try:
        yield
    finally:
        messages.disableServiceMessages(flowId=flowId)
