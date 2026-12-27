# coding=utf-8
import errno
import io
import sys
from functools import wraps
import time

# Capture some time functions to allow monkeypatching them in tests
_time = time.time
_stderr = sys.stderr


class TeamCityMessagesPrinter(object):
    def __init__(self, output=None, context_manager=None):
        if output is None:
            output = sys.stdout
        if sys.version_info < (3,) or not hasattr(output, 'buffer'):
            self.output = output
        else:
            self.output = output.buffer
        # context manager can be set for testing frameworks such as pytest, which may redirect
        # normal output, to temporarily disable redirection for Teamcity messages
        self.context_manager = context_manager

    def send_message(self, message):
        if self.context_manager:
            with self.context_manager():
                self._output(message)
        else:
            self._output(message)

    def _output(self, message):
        # Python may buffer it for a long time, flushing helps to see real-time result
        self._write_all(message)
        retry_on_EAGAIN(self.output.flush)()

    def _write_all(self, message):
        start_time = _time()
        offset = 0
        while offset < len(message):
            chunk = self._remaining(message, offset) if offset else message
            try:
                written = self.output.write(chunk)
                if written is None:
                    # Legacy writers return None on success, raw streams when blocked.
                    if not isinstance(self.output, io.RawIOBase):
                        return
                    written = 0
                if written == 0:
                    raise IOError(errno.EAGAIN, 'write made no progress')
                offset += written
            except IOError as e:
                # Buffered streams may accept part of the message before blocking.
                if e.errno != errno.EAGAIN:
                    raise
                offset += getattr(e, 'characters_written', 0)
                if offset >= len(message):
                    return
                if not _wait_for_retry(start_time):
                    raise

    def _remaining(self, message, offset):
        # Binary streams accept zero-copy views. Custom writers may need strings.
        if isinstance(message, bytes) and isinstance(self.output, (io.RawIOBase, io.BufferedIOBase)):
            if sys.version_info < (3,):
                return buffer(message, offset)  # noqa: F821
            return memoryview(message)[offset:]
        return message[offset:]


def _wait_for_retry(start_time):
    if _time() - start_time > 60:
        return False
    time.sleep(.1)
    return True


def retry_on_EAGAIN(callable):
    # output seems to be non-blocking when running under teamcity.
    @wraps(callable)
    def wrapped(*args, **kwargs):
        start_time = _time()
        while True:
            try:
                return callable(*args, **kwargs)
            except IOError as e:
                if e.errno != errno.EAGAIN or not _wait_for_retry(start_time):
                    raise

    return wrapped
