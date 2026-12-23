"""Detached task entry. Only the lock owner may run GPU stages."""
from pathlib import Path
import sys
import os
import subprocess
import time
from .core import Error, HOME, ROOT, read, write
from .process import gpu_slot


def worker(run):
    from .api import work

    with gpu_slot(run / "worker.lock") as owned:
        if not owned:
            raise Error("WORKER_BUSY", run.name)
        spec = read(run / "run.json")
        if spec["state"] != "running" or "pid" in spec:
            raise Error("ALREADY_STARTED", run.name)
        slot = HOME / "locks" / ("gpu" + str(spec["gpu"]) + ".lock")
        owner = slot.with_suffix(".json")
        with gpu_slot(slot) as acquired:
            if not acquired:
                current = read(owner).get("run_id") if owner.exists() else None
                spec.update(
                    state="failed",
                    finished=time.time(),
                    error=dict(
                        code="GPU_BUSY", run_id=current, message="GPU already has an active job"
                    ),
                )
                write(run / "run.json", spec)
                return spec
            write(owner, dict(run_id=run.name))
            spec["pid"] = os.getpid()
            write(run / "run.json", spec)
            return work(run)


def start(run, background):
    if not background:
        record = worker(run)
    else:
        flags = (
            {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS}
            if os.name == "nt"
            else {"start_new_session": True}
        )
        with (run / "worker.log").open("wb") as log:
            proc = subprocess.Popen(
                [sys.executable, "-m", "gaussianlab.worker", str(run)],
                cwd=ROOT,
                env=dict(os.environ, GAUSSIANLAB_HOME=str(HOME)),
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                **flags,
            )
        deadline = time.monotonic() + 15
        while True:
            record = read(run / "run.json")
            if record.get("pid") or record["state"] != "running":
                break
            if proc.poll() is not None:
                record = read(run / "run.json")
                if record["state"] == "running":
                    record.update(
                        state="failed",
                        error=dict(code="WORKER_LAUNCH_FAILED", message=str(run / "worker.log")),
                    )
                    write(run / "run.json", record)
                break
            if time.monotonic() > deadline:
                raise Error(
                    "START_TIMEOUT", "Check worker.log and status before retrying", run_id=run.name
                )
            time.sleep(0.06)
    if record.get("error", {}).get("code") == "GPU_BUSY":
        raise Error("GPU_BUSY", "GPU already has an active job", run_id=record["error"]["run_id"])
    return record


if __name__ == "__main__":
    worker(Path(sys.argv[1]))
