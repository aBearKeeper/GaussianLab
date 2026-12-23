"""Fetch pinned sources into a local cache. Never import downloaded setup code here."""
import os
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from .core import METHODS, HOME, read, write


def source(method):
    return HOME / "sources" / method


def fetch(method):
    meta = METHODS[method]
    dest = source(method)
    sha = meta["revision"]
    if dest.exists():
        if read(dest / "source.json") != meta:
            raise ValueError("Cached version mismatch. Move the old checkout first.")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://codeload.github.com/{meta['repo']}/zip/{sha}"
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        archive = Path(temp) / "code.zip"
        urllib.request.urlretrieve(url, archive)
        root = Path(temp) / "src"
        root.mkdir()
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                parts = Path(info.filename).parts[1:]
                if (
                    not parts
                    or info.is_dir()
                    or any(p in {"__pycache__", "build", "dist", "assets"} for p in parts)
                ):
                    continue
                path = root.joinpath(*parts).resolve()
                if root not in path.parents or path.suffix in {".pyc", ".so", ".pyd", ".o"}:
                    continue
                path.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, path.open("wb") as out:
                    shutil.copyfileobj(src, out)
        write(root / "source.json", meta)
        os.rename(root, dest)
    return dest
