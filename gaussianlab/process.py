import os
import subprocess
import signal
from contextlib import contextmanager

if os.name=="nt":
    from .windows import process_tree
else:
    @contextmanager
    def process_tree(command,**kwargs):
        proc=subprocess.Popen(command,stdin=subprocess.PIPE,start_new_session=True,**kwargs)
        try:
            proc.stdin.write(b"1")
            proc.stdin.close()
            yield proc
        finally:
            try:
                os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
