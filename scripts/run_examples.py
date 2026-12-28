#!/usr/bin/env python3
"""Run See For Me on every example image and rebuild results/RESULTS.md."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for img in sorted((ROOT / "examples").glob("*.png")):
    print("running", img.name, flush=True)
    subprocess.run([sys.executable, "-m", "seeforme.agent", str(img)], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, "-m", "seeforme.agent", str(ROOT / "examples" / "02_dark_washer_screen.png"),
                "-q", "How many minutes are left, and is the door locked?",
                "-o", str(ROOT / "results" / "02_dark_washer_screen_question")], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, str(ROOT / "scripts" / "make_results_md.py")], cwd=ROOT, check=True)
