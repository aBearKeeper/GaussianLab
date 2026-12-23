"""Import only the named sample. Raw archive contents never become executable code."""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
from zipfile import ZipFile
from .core import HOME, Error
from .fourd import dataset_info

URL = "https://www.dropbox.com/s/0bf6fl0ye2vz3vr/data.zip?dl=1"


def sample(archive=None):
    folder = HOME / "datasets"
    folder.mkdir(parents=True, exist_ok=True)
    root = folder / "bouncingballs"
    if not root.exists():
        with TemporaryDirectory(dir=folder) as tmp:
            stage = Path(tmp) / "sample"
            stage.mkdir()
            if not archive:
                archive = Path(tmp) / "data.zip"
                urlretrieve(URL, archive)
            with ZipFile(archive) as z:
                total = 0
                for member in z.infolist():
                    parts = Path(member.filename).parts
                    if "bouncingballs" not in parts or "__MACOSX" in parts or member.is_dir():
                        continue
                    relative = Path(*parts[parts.index("bouncingballs") + 1 :])
                    dest = (stage / relative).resolve()
                    if stage not in dest.parents or dest.suffix.lower() not in (
                        ".png",
                        ".json",
                        ".ply",
                    ):
                        continue
                    total += member.file_size
                    if total > 512 * 1024**2:
                        raise Error("INVALID_DATASET", "Unexpected sample size")
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(z.read(member))
            dataset_info(stage)
            stage.rename(root)
    return dict(input=str(root), frames=dataset_info(root))
