"""
Validated subprocess wrapper for the LibreSprite command-line interface.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Union

from libresprite_game_mcp.config import find_libresprite_executable

_ALLOWED_SHEET_TYPES = {"packed", "horizontal", "vertical", "rows"}


class LibreSpriteCLI:
    """Runs bounded, non-shell LibreSprite CLI commands."""

    def __init__(self, exe_path: Optional[str] = None):
        self.exe_path = exe_path or find_libresprite_executable()

    def is_available(self) -> bool:
        return bool(self.exe_path and Path(self.exe_path).is_file())

    def run_command(self, args: List[str], timeout: int = 30) -> subprocess.CompletedProcess:
        if not self.is_available():
            raise FileNotFoundError(
                "LibreSprite executable not found. Set LIBRESPRITE_EXE or add it to PATH."
            )
        if not isinstance(timeout, int) or timeout < 1 or timeout > 600:
            raise ValueError("timeout must be an integer between 1 and 600 seconds.")

        command = [self.exe_path] + [str(arg) for arg in args]
        try:
            return subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout,
                check=False,
                shell=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError(
                f"LibreSprite command exceeded its {timeout}s timeout."
            ) from exc

    def get_version(self) -> str:
        process = self.run_command(["--version"], timeout=10)
        output = process.stdout.strip() or process.stderr.strip()
        if process.returncode != 0:
            raise RuntimeError(output or f"LibreSprite --version failed ({process.returncode}).")
        return output or "LibreSprite (version unavailable)"

    def export_sprite_sheet(
        self,
        input_file: Union[str, Path],
        sheet_png: Union[str, Path],
        data_json: Optional[Union[str, Path]] = None,
        sheet_type: str = "packed",
        border_padding: int = 1,
        shape_padding: int = 1,
        inner_padding: int = 0,
        trim: bool = False,
        scale: int = 1,
        format_type: str = "json-hash",
        frame_tag: Optional[str] = None,
        split_layers: bool = False,
        list_tags: bool = True,
        list_layers: bool = True,
    ) -> Dict[str, Union[str, int]]:
        """Compile a sprite atlas using LibreSprite's native batch engine."""
        input_path = Path(input_file).expanduser().resolve()
        if not input_path.is_file():
            raise FileNotFoundError(f"Input sprite file not found: {input_path}")
        if input_path.suffix.lower() not in {".ase", ".aseprite"}:
            raise ValueError("input_file must end in .ase or .aseprite.")
        if sheet_type not in _ALLOWED_SHEET_TYPES:
            raise ValueError(f"sheet_type must be one of: {', '.join(sorted(_ALLOWED_SHEET_TYPES))}.")
        for label, value in (
            ("border_padding", border_padding),
            ("shape_padding", shape_padding),
            ("inner_padding", inner_padding),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 128:
                raise ValueError(f"{label} must be an integer between 0 and 128.")
        if isinstance(scale, bool) or not isinstance(scale, int) or not 1 <= scale <= 16:
            raise ValueError("scale must be an integer between 1 and 16.")

        sheet_path = Path(sheet_png).expanduser().resolve()
        sheet_path.parent.mkdir(parents=True, exist_ok=True)
        arguments = ["-b", str(input_path)]
        if scale > 1:
            arguments += ["--scale", str(scale)]
        if trim:
            arguments.append("--trim")
        if border_padding:
            arguments += ["--border-padding", str(border_padding)]
        if shape_padding:
            arguments += ["--shape-padding", str(shape_padding)]
        if inner_padding:
            arguments += ["--inner-padding", str(inner_padding)]
        if sheet_type == "packed":
            arguments.append("--sheet-pack")
        else:
            arguments += ["--sheet-type", sheet_type]
        if split_layers:
            arguments.append("--split-layers")
        if frame_tag:
            arguments += ["--frame-tag", str(frame_tag)]
        if list_tags:
            arguments.append("--list-tags")
        if list_layers:
            arguments.append("--list-layers")
        arguments += ["--sheet", str(sheet_path)]

        data_path = None
        if data_json:
            data_path = Path(data_json).expanduser().resolve()
            data_path.parent.mkdir(parents=True, exist_ok=True)
            arguments += ["--data", str(data_path), "--format", format_type]

        process = self.run_command(arguments, timeout=60)
        if process.returncode != 0:
            detail = process.stderr.strip() or process.stdout.strip()
            raise RuntimeError(
                f"LibreSprite sprite-sheet export failed (exit {process.returncode}): {detail}"
            )
        if not sheet_path.is_file():
            raise RuntimeError("LibreSprite reported success but did not create the sprite sheet.")
        if data_path and not data_path.is_file():
            raise RuntimeError("LibreSprite reported success but did not create the metadata JSON.")

        return {
            "status": "success",
            "mode": "libresprite_cli",
            "sheet_path": str(sheet_path),
            "data_path": str(data_path) if data_path else "",
            "returncode": process.returncode,
        }

    def execute_script(self, script_path: Union[str, Path], timeout: int = 30) -> str:
        """Execute a trusted local LibreSprite script in batch mode."""
        script = Path(script_path).expanduser().resolve()
        if not script.is_file():
            raise FileNotFoundError(f"Script not found: {script}")
        process = self.run_command(["-b", "--script", str(script)], timeout=timeout)
        if process.returncode != 0:
            raise RuntimeError(process.stderr.strip() or process.stdout.strip())
        return process.stdout + ("\n" + process.stderr if process.stderr else "")
