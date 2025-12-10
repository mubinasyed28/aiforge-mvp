# sandbox.py
import subprocess
import os, shutil
from pathlib import Path

def run_tests(project_dir: str, timeout=10):
    """
    Run pytest in the generated project and return result.
    Keep this simple and time-limited.
    """
    try:
        completed = subprocess.run(
            ["pytest", "-q", "--disable-warnings"],
            cwd=project_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
            text=True,
            check=False,
        )
        return completed.returncode, completed.stdout
    except subprocess.TimeoutExpired as e:
        return -1, f"TIMEOUT: {e}"
    except Exception as e:
        return -1, f"ERROR: {e}"