"""Fake User Agent retriever (fixed).

This variant adjusts the default OS handling to align with the real data source and
keeps behavior compatible with the original public API.
"""

import random
from collections.abc import Iterable
from typing import Any, Optional, Union

from fake_useragent_fixed import settings
from fake_useragent_fixed.log import logger
from fake_useragent_fixed.utils import BrowserUserAgentData, load


def _ensure_iterable(
    *, default: Iterable[str], **kwarg: Optional[Iterable[str]]
) -> list[str]:
    if len(kwarg) != 1:
        raise ValueError(
            f"ensure_iterable expects exactly one keyword argument but got {len(kwarg)}."
        )

    param_name, value = next(iter(kwarg.items()))

    if value is None:
        return list(default)
    if isinstance(value, str):
        return [value]

    try:
        return list(value)
    except TypeError as te:
        raise TypeError(
            f"'{param_name}' must be an iterable of str, a single str, or None but got "
            f"{type(value).__name__}."
        ) from te


def _ensure_float(value: Any) -> float:
    try:
        return float(value)
    except ValueError as ve:
        msg = f"Value must be convertible to float but got {value}."
        raise ValueError(msg) from ve


class FakeUserAgent:
    """Fake User Agent retriever.

    Notes:
    - The default `os` argument has been changed to strings such as "windows",
      "macos" and "linux". Those keys are expanded via `settings.OS_REPLACEMENTS`
      (for example "windows" -> ["win10", "win7"]). This keeps the public API
      familiar while matching the normalized data loaded from `browsers.jsonl`.
    """

    def __init__(
        self,
        browsers: Optional[Iterable[str]] = None,
        os: Optional[Iterable[str]] = None,
        min_version: float = 0.0,
        min_percentage: float = 0.0,
        platforms: Optional[Iterable[str]] = None,
        fallback: str = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0"
        ),
        safe_attrs: Optional[Iterable[str]] = None,
    ):
        self.browsers = _ensure_iterable(
            browsers=browsers, default=["chrome", "firefox", "safari", "edge"]
        )

        # Default OS names are now high level keys (e.g. "windows") which are
        # expanded with `settings.OS_REPLACEMENTS` to concrete values like
        # "win10". This lets the loaded data use normalized os names such as
        # "win10", "macos", "android", "ios", etc.
        os = _ensure_iterable(os=os, default=["windows", "macos", "linux", "android", "ios"])
        self.os = [
            item
            for os_name in os
            for item in settings.OS_REPLACEMENTS.get(os_name, [os_name])
        ]

        self.min_percentage = _ensure_float(min_percentage)
        self.min_version = _ensure_float(min_version)

        # The data source uses the "desktop" value for full-size devices; the
        # public API keeps the term "pc" for backwards compatibility, so the
        # loader normalizes types to "pc"/"mobile"/"tablet".
        self.platforms = _ensure_iterable(
            platforms=platforms, default=["pc", "mobile", "tablet"]
        )

        if not isinstance(fallback, str):
            msg = f"fallback must be a str but got {type(fallback).__name__}."
            raise TypeError(msg)
        self.fallback = fallback

        safe_attrs = _ensure_iterable(safe_attrs=safe_attrs, default=set())
        str_safe_attrs = [isinstance(attr, str) for attr in safe_attrs]
        if not all(str_safe_attrs):
            bad_indices = [
                idx for idx, is_str in enumerate(str_safe_attrs) if not is_str
            ]
            msg = f"safe_attrs must be an iterable of str but indices {bad_indices} are not."
            raise TypeError(msg)
        self.safe_attrs = set(safe_attrs)

        # Load normalized data
        self.data_browsers = load()

    def _filter_useragents(
        self, request: Union[str, None] = None
    ) -> list[BrowserUserAgentData]:
        filtered_useragents = list(
            filter(
                lambda x: x["browser"] in self.browsers
                and x["os"] in self.os
                and x["type"] in self.platforms
                and x["version"] >= self.min_version
                and x["percent"] >= self.min_percentage,
                self.data_browsers,
            )
        )

        if request:
            filtered_useragents = list(
                filter(lambda x: x["browser"] == request, filtered_useragents)
            )

        return filtered_useragents

    def getBrowser(self, request: str) -> BrowserUserAgentData:
        try:
            for value, replacement in settings.REPLACEMENTS.items():
                request = request.replace(value, replacement)
            request = request.lower()
            request = settings.SHORTCUTS.get(request, request)

            if request == "random":
                filtered_browsers = self._filter_useragents()
            else:
                filtered_browsers = self._filter_useragents(request=request)

            return random.choice(filtered_browsers)  # noqa: S311
        except (KeyError, IndexError):
            logger.warning(
                f"Error occurred during getting browser: {request}, "
                "but was suppressed with fallback.",
            )
            return {
                "useragent": self.fallback,
                "percent": 100.0,
                "type": "pc",
                "system": "Chrome 122.0 Win10",
                "browser": "chrome",
                "version": 122.0,
                "os": "win10",
            }

    def __getitem__(self, attr: str) -> Union[str, Any]:
        return self.__getattr__(attr)

    def __getattr__(self, attr: str) -> Union[str, Any]:
        if attr in self.safe_attrs:
            return super(UserAgent, self).__getattribute__(attr)

        try:
            for value, replacement in settings.REPLACEMENTS.items():
                attr = attr.replace(value, replacement)
            attr = attr.lower()
            attr = settings.SHORTCUTS.get(attr, attr)

            if attr == "random":
                filtered_browsers = self._filter_useragents()
            else:
                filtered_browsers = self._filter_useragents(request=attr)

            return random.choice(filtered_browsers).get("useragent")  # noqa: S311
        except (KeyError, IndexError):
            logger.warning(
                f"Error occurred during getting browser: {attr}, "
                "but was suppressed with fallback.",
            )
            return self.fallback

    @property
    def chrome(self) -> str:
        return self.__getattr__("chrome")

    @property
    def googlechrome(self) -> str:
        return self.chrome

    @property
    def edge(self) -> str:
        return self.__getattr__("edge")

    @property
    def firefox(self) -> str:
        return self.__getattr__("firefox")

    @property
    def ff(self) -> str:
        return self.firefox

    @property
    def safari(self) -> str:
        return self.__getattr__("safari")

    @property
    def random(self) -> str:
        return self.__getattr__("random")

    @property
    def getFirefox(self) -> BrowserUserAgentData:
        return self.getBrowser("firefox")

    @property
    def getChrome(self) -> BrowserUserAgentData:
        return self.getBrowser("chrome")

    @property
    def getEdge(self) -> BrowserUserAgentData:
        return self.getBrowser("edge")

    @property
    def getSafari(self) -> BrowserUserAgentData:
        return self.getBrowser("safari")

    @property
    def getRandom(self) -> BrowserUserAgentData:
        return self.getBrowser("random")


# common alias
UserAgent = FakeUserAgent