"""Lab 05 depends on stubborn_model.py surviving SIGTERM and dying to SIGKILL."""
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX signals; the labs are Linux-only")

SCRIPT = Path(__file__).resolve().parent.parent / "stubborn_model.py"


def wait_for_line(proc, needle, timeout=10):
    deadline = time.monotonic() + timeout
    lines = []
    while time.monotonic() < deadline:
        line = proc.stdout.readline()
        lines.append(line)
        if needle in line:
            return lines
    raise AssertionError(f"{needle!r} not printed; got {lines}")


def test_worker_ignores_sigterm_but_dies_to_sigkill():
    proc = subprocess.Popen(
        [sys.executable, "-u", str(SCRIPT)],
        stdout=subprocess.PIPE, text=True,
    )
    try:
        out = wait_for_line(proc, "PID:")
        assert f"PID: {proc.pid}" in "".join(out)

        proc.send_signal(signal.SIGTERM)
        wait_for_line(proc, "SIGTERM received, but I am ignoring it!")
        time.sleep(0.5)
        assert proc.poll() is None, "worker exited on SIGTERM; lab 05 needs it to survive"

        proc.send_signal(signal.SIGKILL)
        assert proc.wait(timeout=5) == -signal.SIGKILL
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.stdout.close()
