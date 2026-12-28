"""
Cross-platform LibreSprite discovery and application paths.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from typing import Optional

DEFAULT_PORT = 64823

# Standard installation locations. Custom/local paths should be configured with
# LIBRESPRITE_EXE rather than committed into the source tree.
CANDIDATE_PATHS = [
    r"C:\Program Files\LibreSprite\libresprite.exe",
    r"C:\Program Files (x86)\LibreSprite\libresprite.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\LibreSprite\libresprite.exe"),
    os.path.expandvars(r"%APPDATA%\LibreSprite\libresprite.exe"),
    "/usr/bin/libresprite",
    "/usr/local/bin/libresprite",
    "/Applications/LibreSprite.app/Contents/MacOS/libresprite",
]


def find_libresprite_executable() -> Optional[str]:
    """Find a LibreSprite executable using an explicit override, known paths or PATH."""
    env_path = os.environ.get("LIBRESPRITE_EXE")
    if env_path:
        expanded = Path(env_path).expanduser()
        if expanded.is_file():
            return str(expanded.resolve())

    for candidate in CANDIDATE_PATHS:
        path = Path(candidate).expanduser()
        if path.is_file():
            return str(path.resolve())

    discovered = shutil.which("libresprite") or shutil.which("libresprite.exe")
    return str(Path(discovered).resolve()) if discovered else None


def get_libresprite_scripts_dir() -> Path:
    """Return and create the platform-specific LibreSprite scripts directory."""
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
        scripts_dir = base / "LibreSprite" / "scripts"
    elif sys.platform == "darwin":
        scripts_dir = Path.home() / "Library" / "Application Support" / "LibreSprite" / "scripts"
    else:
        scripts_dir = Path.home() / ".config" / "libresprite" / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    return scripts_dir


def get_default_assets_dir() -> Path:
    """Return the default project-local game assets directory."""
    directory = Path.cwd() / "game_assets"
    directory.mkdir(parents=True, exist_ok=True)
    return directory
