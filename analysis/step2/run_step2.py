"""Run the notebook's Python cells in order using the current interpreter."""
import json
import os
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    os.chdir(root)
    path = root / "02_ckd_experiment.ipynb"
    notebook = json.loads(path.read_text(encoding="utf-8"))
    context = {"__name__": "__main__"}
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            code = compile("".join(cell["source"]), f"{path.name}:{cell['id']}", "exec")
            exec(code, context)


if __name__ == "__main__":
    main()
