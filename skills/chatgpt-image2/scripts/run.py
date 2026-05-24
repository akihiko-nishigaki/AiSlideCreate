#!/usr/bin/env python3
"""
Wrapper script for chatgpt-image2 skill.
Auto-manages venv and patchright dependency.

Usage:
    python scripts/run.py <script_name> [args...]

Example:
    python scripts/run.py image_generator.py --prompt "sunset"
"""

import os
import sys
import subprocess
from pathlib import Path

# Force UTF-8 output on Windows (cp932 can't print emojis)
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

SKILL_ROOT = Path(__file__).parent.parent.absolute()
VENV_DIR = SKILL_ROOT / ".venv"
SCRIPTS_DIR = SKILL_ROOT / "scripts"


def setup_venv():
    if VENV_DIR.exists():
        return True
    print(f"📦 Creating venv at {VENV_DIR}...")
    try:
        subprocess.run(
            [sys.executable, "-m", "venv", str(VENV_DIR)],
            check=True, capture_output=True,
        )
        print("✓ Venv created")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create venv: {e.stderr.decode()}", file=sys.stderr)
        return False


def install_dependencies():
    requirements_file = SKILL_ROOT / "requirements.txt"
    if not requirements_file.exists():
        return True

    marker = VENV_DIR / ".installed"
    if marker.exists():
        return True

    print(f"📦 Installing deps from {requirements_file}...")
    if sys.platform == "win32":
        pip_path = VENV_DIR / "Scripts" / "pip.exe"
        py_path = VENV_DIR / "Scripts" / "python.exe"
    else:
        pip_path = VENV_DIR / "bin" / "pip"
        py_path = VENV_DIR / "bin" / "python"

    try:
        subprocess.run(
            [str(pip_path), "install", "-r", str(requirements_file)],
            check=True, capture_output=True,
        )
        subprocess.run(
            [str(py_path), "-m", "patchright", "install", "chromium"],
            check=True, capture_output=True,
        )
        marker.write_text("installed")
        print("✓ Dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        err = e.stderr.decode() if e.stderr else str(e)
        print(f"❌ Failed to install deps: {err}", file=sys.stderr)
        return False


def run_script(script_name, args):
    if sys.platform == "win32":
        py_path = VENV_DIR / "Scripts" / "python.exe"
    else:
        py_path = VENV_DIR / "bin" / "python"

    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        print(f"❌ Script not found: {script_path}", file=sys.stderr)
        return 1

    try:
        result = subprocess.run(
            [str(py_path), str(script_path)] + args,
            cwd=SKILL_ROOT,
            env={
                **os.environ,
                "PYTHONPATH": str(SKILL_ROOT),
                "PYTHONIOENCODING": "utf-8",
            },
        )
        return result.returncode
    except Exception as e:
        print(f"❌ Failed to run script: {e}", file=sys.stderr)
        return 1


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/run.py <script_name> [args...]", file=sys.stderr)
        print("\nAvailable scripts:", file=sys.stderr)
        for s in SCRIPTS_DIR.glob("*.py"):
            if s.name != "run.py":
                print(f"  - {s.name}", file=sys.stderr)
        return 1

    script_name = sys.argv[1]
    script_args = sys.argv[2:]

    if not setup_venv():
        return 1
    if not install_dependencies():
        return 1
    return run_script(script_name, script_args)


if __name__ == "__main__":
    sys.exit(main())
