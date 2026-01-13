"""General library settings for the fixed package."""

# Use a static version so importing the fixed package doesn't rely on installed metadata
__version__ = "0.0.0"

REPLACEMENTS = {
    " ": "",
    "_": "",
}

OS_REPLACEMENTS = {
    "windows": ["win10", "win7"],
}

SHORTCUTS = {
    "microsoft edge": "edge",
    "google": "chrome",
    "googlechrome": "chrome",
    "ff": "firefox",
}