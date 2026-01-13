"""Settings for the fixed fake_useragent package."""

# Use a fixed version string to avoid depending on installed package metadata in this
# local copy used for testing.
__version__ = "0.0.0-fixed"

REPLACEMENTS = {
    " ": "",
    "_": "",
}

# Keep legacy mapping but ensure common mobile/os names are supported.
OS_REPLACEMENTS = {
    "windows": ["win10", "win7"],
    "android": ["android"],
    "ios": ["ios"],
}

SHORTCUTS = {
    "microsoft edge": "edge",
    "google": "chrome",
    "googlechrome": "chrome",
    "ff": "firefox",
}
