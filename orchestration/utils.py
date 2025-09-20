import os
import subprocess
from typing import List, Dict, Optional

def run(cmd: List[str], env: Optional[Dict[str, str]] = None, cwd: Optional[str] = None) -> None:
    """
    Run a shell command, stream output, raise if non-zero exit.
    """
    final_env = os.environ.copy()
    if env:
        final_env.update(env)
    process = subprocess.Popen(
        cmd, cwd=cwd, env=final_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    assert process.stdout is not None
    for line in process.stdout:
        print(line.rstrip())
    code = process.wait()
    if code != 0:
        raise RuntimeError(f"Command failed ({code}): {' '.join(cmd)}")
