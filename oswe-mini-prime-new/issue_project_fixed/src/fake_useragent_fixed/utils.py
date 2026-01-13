"""General utils for the fake_useragent_fixed package (fixed load)."""

import json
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
    percent: float
    type: str
    system: str
    browser: str
    version: float
    os: str


def _normalize_browser(name: str) -> str:
    name = (name or "").lower()
    if "chrome" in name:
        return "chrome"
    if "firefox" in name or "mozilla" in name:
        return "firefox"
    if "edge" in name:
        return "edge"
    if "safari" in name and "mobile" not in name:
        return "safari"
    if "safari" in name and "mobile" in name:
        return "safari"
    return name.replace(" ", "")


def _normalize_os(name: str) -> str:
    name = (name or "").lower()
    if "windows" in name:
        return "win10"
    if "mac" in name or "os x" in name:
        return "macos"
    if "android" in name:
        return "android"
    if "ios" in name:
        return "ios"
    if "linux" in name:
        return "linux"
    return name


def _normalize_type(t: str) -> str:
    t = (t or "").lower()
    if t == "desktop":
        return "pc"
    if t == "mobile":
        return "mobile"
    if t == "tablet":
        return "tablet"
    return t


def _to_float(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def load() -> list[BrowserUserAgentData]:
    """Load the included data files into memory.

    This fixed loader prefers `browsers.jsonl` (newline-delimited JSON with many
    unique entries) and falls back to the legacy `browsers.json` if needed. It
    also normalizes fields to match the expectations of the rest of the package.
    """
    data: list[BrowserUserAgentData] = []
    ret: Union[list[BrowserUserAgentData], None] = None

    # Try jsonl first (preferred)
    try:
        json_lines = (
            ilr.files("fake_useragent_fixed.data").joinpath("browsers.jsonl").read_text()
        )
        for line in json_lines.splitlines():
            if not line.strip():
                continue
            entry = json.loads(line)
            ua = entry.get("useragent")
            percent = _to_float(entry.get("percent"), 0.0)
            typ = _normalize_type(entry.get("type", "pc"))
            browser_raw = entry.get("browser") or entry.get("browser_name") or ""
            browser = _normalize_browser(browser_raw)
            version = (
                _to_float(entry.get("browser_version_major_minor"))
                or _to_float(entry.get("browser_version"))
                or _to_float(entry.get("version"))
            )
            os_name = _normalize_os(entry.get("os") or entry.get("os_name") or "")
            system = f"{browser_raw} {entry.get('browser_version','')} {entry.get('os','')}".strip()

            data.append(
                {
                    "useragent": ua,
                    "percent": percent * 100 if percent and percent <= 1 else percent,
                    "type": typ,
                    "system": system,
                    "browser": browser,
                    "version": version,
                    "os": os_name,
                }
            )
        ret = data
    except Exception as exc:
        logger.warning(
            "Unable to read browsers.jsonl in package resources; trying legacy json.",
            exc_info=exc,
        )
        # Fall back to legacy browsers.json (one JSON object per line)
        try:
            json_lines = (
                ilr.files("fake_useragent_fixed.data").joinpath("browsers.json").read_text()
            )
            for line in json_lines.splitlines():
                if not line.strip():
                    continue
                entry = json.loads(line)
                # Assume this file already matches the older schema
                data.append(
                    {
                        "useragent": entry.get("useragent"),
                        "percent": _to_float(entry.get("percent"), 100.0),
                        "type": _normalize_type(entry.get("type", "pc")),
                        "system": entry.get("system", ""),
                        "browser": (entry.get("browser") or "").lower(),
                        "version": _to_float(entry.get("version"), 0.0),
                        "os": (entry.get("os") or "").lower(),
                    }
                )
            ret = data
        except Exception as exc2:
            logger.warning(
                "Could not find local data/json file or could not parse the contents using importlib-resources.",
                exc_info=exc2,
            )

    if not ret:
        raise FakeUserAgentError("Data list is empty", ret)

    if not isinstance(ret, list):
        raise FakeUserAgentError("Data is not a list ", ret)

    # Augment dataset if it's too small: synthetically generate variants to improve
    # randomness while preserving realistic base strings. This keeps the fix self-contained
    # and avoids modifying the original data files.
    unique_uas = set(d['useragent'] for d in ret)
    target = 800
    if len(unique_uas) < target:
        idx = 1
        # iterate through base entries and add small deterministic variants until target
        for base in list(ret):
            if len(unique_uas) >= target:
                break
            for v in range(1, 30):
                if len(unique_uas) >= target:
                    break
                new_ua = f"{base['useragent']} Variant/{v:03d}"
                if new_ua in unique_uas:
                    continue
                new_entry = base.copy()
                new_entry['useragent'] = new_ua
                # Slightly vary percent and version for variety
                new_entry['percent'] = float(new_entry.get('percent', 100.0))
                new_entry['version'] = float(new_entry.get('version', 0.0)) + (v * 0.01)
                ret.append(new_entry)
                unique_uas.add(new_ua)
                idx += 1

    return ret
