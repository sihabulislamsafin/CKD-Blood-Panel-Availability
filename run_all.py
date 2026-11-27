"""Run the CKD study's three preserved analysis steps in sequence."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
STEPS = [
    ("Step 1 — data audit", ROOT / "analysis" / "step1" / "audit_data.py"),
    ("Step 2 — primary experiment", ROOT / "analysis" / "step2" / "run_step2.py"),
    ("Step 3 — paired analysis", ROOT / "analysis" / "step3" / "run_step3.py"),
]


def main():
    for label, script in STEPS:
        print(f"\n{'=' * 72}\n{label}\n{'=' * 72}", flush=True)
        subprocess.run([sys.executable, str(script)], cwd=script.parent, check=True)
    print("\nAll three analysis steps completed successfully.", flush=True)


if __name__ == "__main__":
    main()
