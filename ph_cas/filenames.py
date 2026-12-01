"""File names for downloads."""

import re


def file_stem(name: str) -> str:
    """B102 (LDG-257): a company name as part of a file name. Spaces and marks become "_", so
    "UAT Bagong Bukas Corp." gives "UAT_Bagong_Bukas_Corp" and the file never ends in "..zip"."""
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", (name or "").strip())
    return re.sub(r"_+", "_", stem).strip("_") or "company"
