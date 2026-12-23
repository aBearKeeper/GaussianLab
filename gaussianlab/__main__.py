import argparse
import json
import sys
from .core import METHODS, Error
from .install import install, doctor, weights


def main(argv=None):
    parser = argparse.ArgumentParser(prog="gaussianlab",allow_abbrev=False)
    commands = parser.add_subparsers(dest="action", required=True)
    choices = list(METHODS)+["media"]
    commands.add_parser("methods")
    env = commands.add_parser("install")
    env.add_argument("method", choices=choices)
    env.add_argument("--dry-run",action="store_true")
    env.add_argument("--source-only",action="store_true")
    env.add_argument("--python")
    doc = commands.add_parser("doctor")
    doc.add_argument("--method",choices=choices)
    doc.add_argument("--gpu",type=int,default=0)
    commands.add_parser("weights").add_argument("--download",action="store_true")
    # task options
    for p in commands.choices.values():
        p.add_argument("--json",action="store_true",help="JSON output (default)")
    args=vars(parser.parse_args(argv))
    action=args.pop("action")
    args.pop("json")
    try:
        if action=="methods":
            value=METHODS
        elif action=="install":
            value=install(**args)
        elif action=="weights":
            value={"weights":str(weights(**args))}
        elif action=="doctor":
            value=doctor(**args) if args["method"] else {m:doctor(m,args["gpu"]) for m in choices}
        else:
            from .api import execute
            value=execute(action,**args)
        print(json.dumps(value,ensure_ascii=False,allow_nan=False))
        return int(value.get("ready") is False or value.get("state") in ("failed","cancelled","interrupted","needs_input"))
    except Exception as e:
        print(json.dumps({"error":getattr(e,"data",dict(code=type(e).__name__,message=str(e)))},ensure_ascii=False))
        return 1


if __name__=="__main__":
    sys.exit(main())
