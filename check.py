"""Offline regression check. Run from this project directory."""
import json, subprocess, sys
from pathlib import Path
import run


def data(name):
    return json.loads(Path(name).read_text())


assert subprocess.run([sys.executable,'run.py','--metric','roc_auc'],stdout=subprocess.DEVNULL).returncode==1
subprocess.run([sys.executable,'run.py'],check=True,stdout=subprocess.DEVNULL)
print("Regression check passed")
