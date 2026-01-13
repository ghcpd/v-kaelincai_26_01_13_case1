"""Fixed (patched) fake-useragent package for Issue #333."""

from .errors import FakeUserAgentError, UserAgentError
from .fake import FakeUserAgent, UserAgent
from .settings import __version__ as VERSION

__all__ = ["FakeUserAgent", "UserAgent", "FakeUserAgentError", "UserAgentError", "VERSION"]
