"""Executed by the selected engine interpreter in a clean process."""
from pathlib import Path
import sys
import traceback
from .core import read, write, Error
from .fetch import source


def main(run, phase):
    spec = read(run / "run.json")
    method = spec["method"]

    def progress(step, current, total):
        if current in (1, total) or total < 200 or current % 10 == 0:
            write(run / "progress.json", dict(phase=phase, step=step, current=current, total=total))

    if phase == "prepare":
        from .media import prepare

        return prepare(run, spec, progress)
    sys.path.insert(0, str(source(method)))
    import torch

    write(
        run / (phase + ".runtime.json"),
        dict(
            python=sys.version.split()[0],
            torch=torch.__version__,
            cuda=torch.version.cuda,
            gpu=torch.cuda.get_device_name(0),
        ),
    )
    if method == "4dgs":
        from . import fourd

        if phase == "train":
            fourd.train(run, spec, progress)
        elif phase == "render":
            fourd.render(run, spec, progress)
            fourd.verify_render(run, spec)
        else:
            fourd.evaluate(run, spec)
    elif method == "dynamic-2dgs":
        from .dynamic import dynamic

        dynamic(run, spec, phase, progress)
    elif method == "longaussian":
        from .lon import infer

        infer(run, spec, progress)


if __name__ == "__main__":
    if sys.stdin.buffer.read(1) != b"1":
        sys.exit(2)
    run, phase = Path(sys.argv[1]), sys.argv[2]
    try:
        main(run, phase)
    except Exception as exc:
        msg = str(exc)
        code = "GPU_OOM" if "out of memory" in msg.lower() else phase.upper() + "_FAILED"
        write(run / (phase + ".error.json"), getattr(exc, "data", dict(code=code, message=msg)))
        traceback.print_exc()
        sys.exit(1)
