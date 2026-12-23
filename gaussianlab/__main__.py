import argparse
import json
import sys
from .core import METHODS, Error
from .install import install, doctor, weights


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="gaussianlab", allow_abbrev=False)
    commands = parser.add_subparsers(dest="action", required=True)
    choices = list(METHODS) + ["media"]
    commands.add_parser("methods")
    commands.add_parser("sample").add_argument("--archive")
    env = commands.add_parser("install")
    env.add_argument("method", choices=choices)
    env.add_argument("--dry-run", action="store_true")
    env.add_argument("--source-only", action="store_true")
    env.add_argument("--python")
    doc = commands.add_parser("doctor")
    doc.add_argument("--method", choices=choices)
    doc.add_argument("--gpu", type=int, default=0)
    commands.add_parser("weights").add_argument("--download", action="store_true")
    for name in (
        "reconstruct",
        "render",
        "evaluate",
        "extract-mesh",
        "export",
        "prepare",
        "inspect",
    ):
        task = commands.add_parser(name, allow_abbrev=False)
        if name in ("reconstruct", "prepare", "inspect"):
            task.add_argument("--input", required=True)
            task.add_argument("--method", choices=list(METHODS), required=name != "inspect")
            task.add_argument("--profile", choices=["smoke", "standard"], default="smoke")
            task.add_argument("--frames", type=int)
            task.add_argument("--order", choices=["filename"])
            task.add_argument("--masks")
            task.add_argument("--fps", type=float)
            task.add_argument("--intrinsics", nargs=4, type=float, metavar=("FX", "FY", "CX", "CY"))
            task.add_argument("--crop", nargs=4, type=int)
            task.add_argument("--edge", type=int)
        else:
            task.add_argument("--run", required=True)
            if name == "extract-mesh":
                select = task.add_mutually_exclusive_group()
                select.add_argument("--time", type=float)
                select.add_argument("--frames", type=int)
            if name == "export":
                task.add_argument("--output", required=True)
        task.add_argument("--gpu", type=int, default=0)
        task.add_argument("--background", action="store_true")
    for name in ("result", "status", "cancel"):
        commands.add_parser(name).add_argument("run")
    commands.add_parser("runs")
    for p in commands.choices.values():
        p.add_argument("--json", action="store_true", help="JSON output (default)")
    args = vars(parser.parse_args(argv))
    action = args.pop("action")
    args.pop("json")
    try:
        if action == "methods":
            value = METHODS
        elif action == "sample":
            from .samples import sample

            value = sample(**args)
        elif action == "install":
            value = install(**args)
        elif action == "weights":
            value = {"weights": str(weights(**args))}
        elif action == "doctor":
            value = (
                doctor(**args) if args["method"] else {m: doctor(m, args["gpu"]) for m in choices}
            )
        else:
            from .api import execute

            value = execute(action, **args)
        print(json.dumps(value, ensure_ascii=False, allow_nan=False))
        return int(
            value.get("ready") is False
            or value.get("state") in ("failed", "cancelled", "interrupted", "needs_input")
        )
    except Exception as e:
        print(
            json.dumps(
                {"error": getattr(e, "data", dict(code=type(e).__name__, message=str(e)))},
                ensure_ascii=False,
            )
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
