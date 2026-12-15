"""Prepare S-AES Work dispatch arguments; no model call or project mutation."""

from pathlib import Path
import runpy


if __name__ == "__main__":
    script = Path(__file__).resolve().parent / ".agents" / "skills" / "s-aes" / "scripts" / "prepare_dispatch.py"
    runpy.run_path(str(script), run_name="__main__")

