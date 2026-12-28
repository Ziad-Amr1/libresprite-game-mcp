"""
Cross-platform LibreSprite discovery, application paths and local relay credentials.
"""
from __future__ import annotations

import os
import secrets
import shutil
import sys
from pathlib import Path
from typing import Optional

DEFAULT_PORT = 64823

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
    """Find LibreSprite using an explicit override, known paths or PATH."""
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


def _read_relay_token(path: Path) -> str:
    try:
        return path.read_text(encoding="ascii").strip()
    except UnicodeDecodeError as exc:
        raise RuntimeError(f"Relay token file is not valid ASCII: {path}") from exc


def get_relay_token() -> str:
    """Load or atomically create a persistent, per-user bridge authentication token."""
    token_path = get_libresprite_scripts_dir() / ".libresprite-game-mcp-token"
    try:
        token = _read_relay_token(token_path)
    except FileNotFoundError:
        token = secrets.token_urlsafe(32)
        try:
            descriptor = os.open(str(token_path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            token = _read_relay_token(token_path)
        else:
            with os.fdopen(descriptor, "w", encoding="ascii") as stream:
                stream.write(token + "\n")
    if len(token) < 40 or any(char.isspace() for char in token):
        raise RuntimeError(f"Invalid relay token file: {token_path}")
    try:
        token_path.chmod(0o600)
    except OSError:
        # Windows ACLs, rather than POSIX mode bits, govern access there.
        pass
    return token


def get_default_assets_dir() -> Path:
    """Return the configured asset directory, defaulting to ./game_assets."""
    configured = os.environ.get("LIBRESPRITE_ASSETS_DIR")
    directory = Path(configured).expanduser().resolve() if configured else (Path.cwd() / "game_assets").resolve()
    directory.mkdir(parents=True, exist_ok=True)
    return directory
