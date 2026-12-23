"""Per-engine environment plans. No ML imports in the host interpreter."""
import hashlib
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from .core import (
    ROOT,
    ASSETS,
    HOME,
    METHODS,
    WEIGHTS,
    Error,
    interpreter,
    write,
    settings,
    environment,
)
from .fetch import fetch, source


def patch(method):
    path = ASSETS / "engines" / (method + ".patch")
    if not path.exists():
        return
    cwd = source(method)
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(cwd.parent))
    # Some published archives mix CRLF and LF within the Python tree.
    for line in path.read_text(encoding="utf8").splitlines():
        if line.startswith("+++ b/"):
            target = cwd / line[6:]
            if b"\r\n" in target.read_bytes():
                target.write_bytes(target.read_bytes().replace(b"\r\n", b"\n"))

    def apply(*args):
        return subprocess.run(
            ["git", "apply", "--no-index", "--whitespace=nowarn", *args, str(path)],
            cwd=cwd,
            env=env,
            capture_output=True,
        )

    if apply("--check", "--reverse").returncode:
        applied = apply()
        if applied.returncode or apply("--check", "--reverse").returncode:
            raise Error("PATCH_FAILED", applied.stderr.decode(errors="replace"))


def weights(download=False):
    folder = Path(settings().get("weights", HOME / "weights"))
    if download:
        folder.mkdir(parents=True, exist_ok=True)
        cmd = [
            str(interpreter("longaussian")),
            str(source("longaussian") / "scripts/download_assets.py"),
            "weights",
            "--output",
            str(folder),
        ]
        subprocess.run(cmd, check=True, stdout=sys.stderr, env=environment(cmd[0]))
        head = folder / "stage2b.pt"
        if not head.exists():
            tmp = folder / "stage2b.pt.part"
            urllib.request.urlretrieve(
                "https://huggingface.co/abkp/LonGaussian/resolve/main/stage2b.pt", tmp
            )
            if digest(tmp) != WEIGHTS[head.name]:
                raise Error("WEIGHTS_INVALID", str(tmp))
            tmp.replace(head)
    for name, sha in WEIGHTS.items():
        file = folder / name
        if not file.is_file():
            raise Error("WEIGHTS_MISSING", str(file))
        if digest(file) != sha:
            raise Error("WEIGHTS_INVALID", str(file))
    return folder.absolute()


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def plan(method):
    dest = HOME / "envs" / method
    p = dest / ("python.exe" if os.name == "nt" else "bin/python")
    commands = [
        [
            "conda",
            "create",
            "-y",
            "-p",
            str(dest),
            "python=" + METHODS.get(method, {}).get("python", "3.11"),
            "pip",
            "wheel",
        ]
    ]
    pip = [str(p), "-m", "pip", "install"]
    src = source(method)
    if method == "longaussian":
        commands.append(pip + ["-r", str(src / "requirements-lock.txt")])
    elif method == "media":
        commands.append(pip + ["-r", str(ASSETS / "environments/media.txt")])
    else:
        commands.append(
            pip
            + [
                "torch==2.1.0",
                "torchvision==0.16.0",
                "torchaudio==2.1.0",
                "--index-url",
                "https://download.pytorch.org/whl/cu121",
            ]
        )
        commands.append(pip + ["-r", str(ASSETS / "environments" / (method + ".txt"))])
        for name, (url, rev) in METHODS[method].get("extensions", {}).items():
            sub = src / "submodules" / name
            if not (sub / "setup.py").exists():
                commands += [
                    ["git", "clone", "--no-checkout", url, str(sub)],
                    ["git", "-C", str(sub), "checkout", rev],
                    ["git", "-C", str(sub), "submodule", "update", "--init", "--recursive"],
                ]
        raster = (
            "depth-diff-gaussian-rasterization" if method == "4dgs" else "diff-surfel-rasterization"
        )
        for mod in (raster, "simple-knn"):
            commands.append(pip + ["--no-build-isolation", str(src / "submodules" / mod)])
        if method == "dynamic-2dgs":
            commands.append(
                pip
                + [
                    "--no-build-isolation",
                    "git+https://github.com/facebookresearch/pytorch3d.git@2f11ddc5ee7d6bd56f2fb6744a16776fab6536f7",
                    "git+https://github.com/NVlabs/nvdiffrast.git@c5caf7bdb8a2448acc491a9faa47753972edd380",
                ]
            )
    return commands


def install(method, python=None, dry_run=False, source_only=False):
    cmds = [] if python or source_only else plan(method)
    result = dict(
        method=method,
        source=METHODS.get(method),
        commands=cmds,
        python=str(python or interpreter(method)),
    )
    if dry_run:
        return result
    if method != "media":
        fetch(method)
        patch(method)
    if source_only:
        return result
    if python:
        p = Path(python).absolute()
        if not p.is_file():
            raise Error("PYTHON_MISSING", str(p))
        cfg = settings()
        cfg[method] = str(p)
        write(HOME / "config.json", cfg)
    else:
        if method in settings() or interpreter(method).exists():
            raise Error(
                "ENV_EXISTS", "Already configured. Use doctor or bind an explicit --python."
            )
        for cmd in cmds:
            env = environment(interpreter(method))
            if cmd[0] == "conda":
                cmd[0] = os.environ.get("CONDA_EXE") or shutil.which("conda") or "conda"
            subprocess.run(cmd, check=True, stdout=sys.stderr, env=env)
    return result


def doctor(method, gpu=0):
    p = interpreter(method)
    checks = {"python": p.is_file()}
    details = {"python": str(p)}
    modules = {
        "4dgs": [
            "torch",
            "simple_knn._C",
            "diff_gaussian_rasterization._C",
            "train",
            "render",
            "imageio_ffmpeg",
        ],
        "dynamic-2dgs": [
            "torch",
            "simple_knn._C",
            "diff_surfel_rasterization._C",
            "pytorch3d.ops",
            "open3d",
            "nvdiffrast.torch",
            "train_gui",
            "utils.mesh_utils",
        ],
        "longaussian": ["torch", "gsplat", "onnxruntime", "loger", "accelerate"],
        "media": ["cv2", "PIL", "pycolmap"],
    }[method]
    if method != "media":
        checks["sources"] = (source(method) / "source.json").is_file()
        if method == "longaussian":
            checks["alltracker"] = (source(method) / "loger/submodules/alltracker/nets").is_dir()
    if method == "media":
        checks["ffmpeg"] = bool(shutil.which("ffmpeg"))
    if p.is_file():
        code = """import importlib,sys
for name in sys.argv[1:]:
    try:
        mod=importlib.import_module(name)
        info=getattr(mod,'__version__','ok')
        if name=='torch':
            mod.ones(1,device='cuda').sum().item()
            info+=' '+mod.cuda.get_device_name()
        print('CHECK',name,1,info)
    except Exception as e:
        print('CHECK',name,0,str(e))
"""
        proc = subprocess.run(
            [str(p), "-c", code, *modules],
            cwd=source(method) if source(method).exists() else ROOT,
            env=environment(p, gpu),
            capture_output=True,
            text=True,
            errors="replace",
            timeout=180,
        )
        checks.update(dict.fromkeys(modules, False))
        for line in proc.stdout.splitlines():
            if line.startswith("CHECK "):
                _, name, ok, msg = line.split(" ", 3)
                checks[name] = ok == "1"
                details[name] = msg
        if proc.returncode:
            details["stderr"] = proc.stderr[-1000:]
    if method == "longaussian":
        try:
            details["weights"] = str(weights())
            checks["weights"] = True
        except Error as e:
            checks["weights"] = False
            details["weights"] = e.data
    return dict(
        method=method,
        ready=all(checks.values()),
        checks=checks,
        details=details,
        tools={
            tool: shutil.which(tool) for tool in ["git", "conda", "nvcc", "nvidia-smi", "ffmpeg"]
        },
    )
