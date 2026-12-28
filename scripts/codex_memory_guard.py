#!/usr/bin/env python3
"""Compatibility entrypoint for existing ZIP and source users."""
from pathlib import Path
import runpy


if __name__ == "__main__":
    bundle = Path(__file__).resolve().parents[1] / "plugins" / "codex-memory-guard"
    runpy.run_path(str(bundle / "scripts" / "codex_memory_guard.py"), run_name="__main__")
