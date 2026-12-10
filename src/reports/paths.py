import hashlib
import re
from pathlib import PureWindowsPath


def export_stem(ticker: str) -> str:
    """Keep ordinary ticker filenames and map other symbols to a portable name."""
    if (re.fullmatch(r"[A-Za-z0-9_&-][A-Za-z0-9.&_-]*", ticker)
            and not ticker.endswith(".") and not PureWindowsPath(ticker).is_reserved()):
        return ticker
    return "symbol~" + hashlib.sha256(ticker.encode("utf-8")).hexdigest()[:24]
