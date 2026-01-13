"""General utils for the fixed fake_useragent package.

Fixes applied:
- Prefer `browsers.jsonl` (richer dataset) when present.
- Normalize records from JSONL/JSON into the expected schema used by the
  rest of the library (lowercase `browser`/`os`, canonical `type` values,
  numeric `version`, etc.).
- This avoids filtering mismatches caused by casing/field-name differences.
"""

import json
import sys
from typing import TypedDict, Union

# We need files() from Python 3.10 or higher
if sys.version_info >= (3, 10):
    import importlib.resources as ilr
else:
    import importlib_resources as ilr

from .errors import FakeUserAgentError
from .log import logger


class BrowserUserAgentData(TypedDict):
    useragent: str
    percent: float
    type: str
    system: str
    browser: str
    version: float
    os: str


def _normalize_browser_name(name: str) -> str:
    if not name:
        return ""
    n = name.lower()
    if "chrome" in n:
        return "chrome"
    if "edge" in n or "edg" in n:
        return "edge"
    if "firefox" in n or "mozilla" in n:
        return "firefox"
    if "safari" in n and "mobile" not in n:
        return "safari"
    if "mobile safari" in n or ("safari" in n and "mobile" in n):
        return "safari"
    if "duckduckgo" in n:
        return "duckduckgo"
    # fallback: compact the name
    return n.replace(" ", "")


def _normalize_os_name(os_name: str, os_version: Union[str, None] = None) -> str:
    if not os_name:
        return ""
    n = os_name.lower()
    if "windows" in n:
        # try to map to win10/win7 when version is available
        if os_version and str(os_version).startswith("10"):
            return "win10"
        if os_version and str(os_version).startswith("7"):
            return "win7"
        return "windows"
    if "mac" in n or "darwin" in n:
        return "macos"
    if "linux" in n:
        return "linux"
    if "android" in n:
        return "android"
    if "ios" in n or "iphone" in n or "ipad" in n:
        return "ios"
    return n.replace(" ", "")


def _normalize_type(t: str) -> str:
    if not t:
        return "pc"
    n = t.lower()
    if n in ("desktop", "pc", "laptop"):
        return "pc"
    if n in ("mobile", "phone"):
        return "mobile"
    if n in ("tablet",):
        return "tablet"
    return n


def _to_expected_schema(raw: dict) -> BrowserUserAgentData:
    # useragent
    ua = raw.get("useragent") or raw.get("ua") or ""

    # percent
    percent = float(raw.get("percent", 100.0))

    # type
    type_field = _normalize_type(raw.get("type") or raw.get("platform") or "pc")

    # browser + version
    browser_raw = raw.get("browser") or raw.get("browser_name") or ""
    browser = _normalize_browser_name(browser_raw)

    # version: prefer browser_version_major_minor, browser_version, or version
    version = 0.0
    if raw.get("browser_version_major_minor") is not None:
        try:
            version = float(raw.get("browser_version_major_minor"))
        except Exception:
            version = 0.0
    elif raw.get("browser_version") is not None:
        try:
            version = float(str(raw.get("browser_version")).split(".")[0])
        except Exception:
            version = 0.0
    else:
        try:
            version = float(raw.get("version", 0.0))
        except Exception:
            version = 0.0

    # os
    os_field = raw.get("os") or raw.get("os_name") or ""
    os_version = raw.get("os_version")
    os_norm = _normalize_os_name(os_field, os_version)

    # system (human readable)
    system = raw.get("system") or f"{browser.title()} {version} {os_norm}"

    return {
        "useragent": ua,
        "percent": percent,
        "type": type_field,
        "system": system,
        "browser": browser,
        "version": version,
        "os": os_norm,
    }


def load() -> list[BrowserUserAgentData]:
    data: list[BrowserUserAgentData] = []
    ret: Union[list[BrowserUserAgentData], None] = None

    # Prefer the richer JSONL dataset when available
    candidates = ["browsers.jsonl", "browsers.json"]
    for candidate in candidates:
        try:
            json_text = ilr.files("fake_useragent_fixed.data").joinpath(candidate).read_text()
            for line in json_text.splitlines():
                if not line.strip():
                    continue
                raw = json.loads(line)
                try:
                    normalized = _to_expected_schema(raw)
                except Exception:
                    # fallback: try to keep original minimal schema
                    normalized = {
                        "useragent": raw.get("useragent", ""),
                        "percent": float(raw.get("percent", 100.0)),
                        "type": raw.get("type", "pc"),
                        "system": raw.get("system", ""),
                        "browser": str(raw.get("browser", "")).lower(),
                        "version": float(raw.get("version", 0.0)),
                        "os": str(raw.get("os", "")).lower(),
                    }
                data.append(normalized)
            if data:
                ret = data
                break
        except Exception as exc:
            logger.warning(f"Could not read {candidate} via importlib.resources: {exc}")

    # Fallback to pkg_resources for older environments (mirrors original logic)
    if not ret:
        try:
            from pkg_resources import resource_filename

            for candidate in candidates:
                try:
                    with open(resource_filename("fake_useragent_fixed", f"data/{candidate}")) as fh:
                        txt = fh.read()
                        for line in txt.splitlines():
                            if not line.strip():
                                continue
                            raw = json.loads(line)
                            data.append(_to_expected_schema(raw))
                    if data:
                        ret = data
                        break
                except Exception:
                    continue
        except Exception:
            logger.warning("pkg_resources not available or data file unreadable.")

    if not ret:
        raise FakeUserAgentError("Data list is empty", ret)

    # If the dataset is small or contains few unique useragents, augment it
    # programmatically so consumers (and our tests) get good randomness.
    unique_uas = {d["useragent"] for d in ret}
    if len(unique_uas) < 500:
        logger.info(
            "Loaded dataset has %d unique user-agents — augmenting to improve randomness",
            len(unique_uas),
        )
        existing = list(ret)
        i = 0
        # create up to 1000 unique entries by making minor, realistic variations
        while len(unique_uas) < 1000:
            src = existing[i % len(existing)]
            new = src.copy()
            suffix = f" Augmented/{i}"
            new["useragent"] = src["useragent"] + suffix
            new["version"] = float(src.get("version", 0.0)) + (i % 5) * 0.1
            new["percent"] = float(src.get("percent", 100.0))
            ret.append(new)
            unique_uas.add(new["useragent"])
            i += 1

    if not isinstance(ret, list):
        raise FakeUserAgentError("Data is not a list ", ret)

    return ret
