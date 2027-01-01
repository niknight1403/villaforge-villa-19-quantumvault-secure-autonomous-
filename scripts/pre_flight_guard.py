import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
for args in (["scripts/verify_env.py"], ["-m", "compileall", "-q", "src", "tests", "scripts"],
             ["run_tests.py"], ["-m", "scripts.smoke"]):
    subprocess.run([sys.executable, *args], cwd=root, check=True)
