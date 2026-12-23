"""OS leases and subprocess containment for a single local workspace."""
import os
import subprocess
import signal
import sys
from contextlib import contextmanager

if os.name == "nt":
    from .windows import process_tree, gpu_slot
else:
    import fcntl

    @contextmanager
    def gpu_slot(path):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("ab") as fd:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                yield False
                return
            yield True

    @contextmanager
    def process_tree(command, handshake=True, **kwargs):
        # The stage cannot start until its process-group guardian is listening.
        # A pipe closes on abrupt worker death as well as normal shutdown.
        proc = subprocess.Popen(command, stdin=subprocess.PIPE, start_new_session=True, **kwargs)
        watcher = None
        try:
            guardian = """import os,signal,sys
sys.stdin.buffer.read()
try:
    os.killpg(int(sys.argv[1]),signal.SIGKILL)
except ProcessLookupError:
    pass
"""
            watcher = subprocess.Popen(
                [sys.executable, "-c", guardian, str(proc.pid)],
                start_new_session=True,
                stdin=subprocess.PIPE,
            )
            if handshake:
                proc.stdin.write(b"1")
            proc.stdin.close()
            yield proc
        finally:
            if watcher:
                watcher.stdin.close()
                watcher.wait()
            elif proc.poll() is None:
                proc.kill()
            proc.stdin.close()
            proc.wait()
