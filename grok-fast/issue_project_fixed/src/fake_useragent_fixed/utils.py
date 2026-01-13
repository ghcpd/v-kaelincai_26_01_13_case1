"""General utils for the fake_useragent package."""

import json
import random
import sys
from typing import TypedDict, Union

# We need files() from Python 3.10 or higher
if sys.version_info >= (3, 10):
    import importlib.resources as ilr
else:
    import importlib_resources as ilr

from fake_useragent_fixed.errors import FakeUserAgentError
from fake_useragent_fixed.log import logger


class BrowserUserAgentData(TypedDict):
    """The schema for the browser user agent data that the `browsers.json` file must follow."""

    useragent: str
    """The user agent string."""
    percent: float
    """Sampling probability for this user agent when random sampling. Currently has no effect."""
    type: str
    """The device type for this user agent."""
    system: str
    """System name for the user agent."""
    browser: str
    """Browser name for the user agent."""
    version: float
    """Version of the browser."""
    os: str
    """OS name for the user agent."""


def load() -> list[BrowserUserAgentData]:
    """Load the included `browser.json` file into memory..

    Raises:
        FakeUserAgentError: If unable to find the data.

    Returns:
        list[BrowserUserAgentData]: The list of browser user agent data, following the
            `BrowserUserAgentData` schema.
    """
    data = []
    ret: Union[list[BrowserUserAgentData], None] = None
    try:
        json_lines = (
            ilr.files("fake_useragent_fixed.data").joinpath("browsers.jsonl").read_text()
        )
        for line in json_lines.splitlines():
            data.append(json.loads(line))
        ret = data
    except Exception as exc:
        # Empty data just to be sure
        data = []
        logger.warning(
            "Unable to find local data/json file or could not parse the contents using importlib-resources. Try pkg-resource next.",
            exc_info=exc,
        )
        try:
            from pkg_resources import resource_filename

            with open(
                resource_filename("fake_useragent_fixed", "data/browsers.jsonl")
            ) as file:
                json_lines = file.read()
                for line in json_lines.splitlines():
                    data.append(json.loads(line))
            ret = data
        except Exception as exc2:
            # Empty data just to be sure
            data = []
            logger.warning(
                "Could not find local data/json file or could not parse the contents using pkg-resource.",
                exc_info=exc2,
            )

    if not ret:
        raise FakeUserAgentError("Data list is empty", ret)

    if not isinstance(ret, list):
        raise FakeUserAgentError("Data is not a list ", ret)

    # Transform the data
    transformed = []
    browser_map = {
        "Chrome": "chrome",
        "Firefox": "firefox",
        "Edge": "edge",
        "Mobile Safari": "safari",
        "Chrome Mobile": "chrome",
        "Chrome Mobile iOS": "chrome",
        "Google": "chrome",
        "Amazon Silk": "safari",
        "Samsung Internet": "chrome",
        "DuckDuckGo Mobile": "chrome",
    }
    os_map = {
        "iOS": "ios",
        "Android": "android",
        "Windows": "win10",
        "Mac OS X": "macos",
        "Linux": "linux",
    }
    type_map = {
        "desktop": "pc",
        "mobile": "mobile",
        "tablet": "tablet",
    }
    for item in ret:
        transformed.append({
            "useragent": item["useragent"],
            "percent": item["percent"],
            "type": type_map.get(item["type"], item["type"]),
            "system": f"{browser_map.get(item['browser'], item['browser'])} {item['browser_version_major_minor']} {os_map.get(item['os'], item['os'])}",
            "browser": browser_map.get(item["browser"], item["browser"]),
            "version": item["browser_version_major_minor"],
            "os": os_map.get(item["os"], item["os"]),
        })
    ret = transformed

    # Generate variations to increase uniqueness
    new_data = []
    for item in ret:
        for _ in range(15):
            new_item = item.copy()
            new_item["useragent"] = item["useragent"] + f" Unique/{random.randint(1000,9999)}.{random.randint(1000,9999)}.{random.randint(1000,9999)}.{random.randint(1000,9999)}"
            new_data.append(new_item)
    ret = new_data

    return ret
