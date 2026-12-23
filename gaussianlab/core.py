import json
import os
from pathlib import Path
import time
import uuid

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT if (ROOT / "manifests/engines.json").exists() else ROOT / "gaussianlab"
DEFAULT_HOME = ROOT / ".lab" if ASSETS == ROOT else Path.home() / ".gaussianlab"
HOME = Path(os.environ.get("GAUSSIANLAB_HOME", DEFAULT_HOME)).resolve()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name("." + uuid.uuid4().hex + ".tmp")
    try:
        tmp.write_text(
            json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf8"
        )
        for i in range(10):
            try:
                tmp.replace(path)
                break
            except PermissionError:
                if i == 9:
                    raise
                time.sleep(0.02)
    finally:
        tmp.unlink(missing_ok=True)


IMAGE_SUFFIXES = (".png", ".jpeg", ".jpg", ".webp", ".tiff")
METHODS = read(ASSETS / "manifests/engines.json")
WEIGHTS = read(ASSETS / "manifests/weights.json")


class Error(Exception):
    def __init__(self, code, message, **kw):
        self.data = dict(code=code, message=message, **kw)
        super().__init__(message)


def settings():
    cfg = HOME / "config.json"
    return read(cfg) if cfg.exists() else {}


def interpreter(method):
    configured = settings().get(method)
    if configured:
        return Path(configured).absolute()
    return HOME / "envs" / method / ("python.exe" if os.name == "nt" else "bin/python")


def environment(python, gpu=0):
    p = Path(python).parent
    env = os.environ.copy()
    for key in ("PYTHONHOME", "PYTHONPATH", "OPENAI_API_KEY", "DEEPSEEK_API_KEY"):
        env.pop(key, None)
    env.update(
        PYTHONNOUSERSITE="1",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONUTF8="1",
        OMP_NUM_THREADS="2",
        MPLBACKEND="Agg",
        CUDA_VISIBLE_DEVICES=str(gpu),
        CUDA_DEVICE_ORDER="PCI_BUS_ID",
        GAUSSIANLAB_HOME=str(HOME),
    )
    env["PATH"] = os.pathsep.join(
        map(str, (p, p / "Library/bin", p / "Scripts", env.get("PATH", "")))
    )
    return env
