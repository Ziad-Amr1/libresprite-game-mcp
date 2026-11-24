"""
Generation Script for Fragments 64x64 Characters.
Builds full production-grade 64x64 character suites for 'Fragments'
and mirrors them to the active Unity project.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from libresprite_game_mcp.generators.fragments_character_generator_64 import (
    FRAGMENTS_CHARACTERS_64,
    export_fragments_character_suite_64,
)

WORKSPACE_ROOT = Path("e:/course/03_Programming_Data/AI/Projects/libresprite")
OUTPUT_DIR_64 = WORKSPACE_ROOT / "game_assets" / "fragments_64"
UNITY_PROJECT_DIR = Path("E:/course/03_Programming_Data/game_dev/projects/Fragments")
UNITY_CHARACTERS_64 = UNITY_PROJECT_DIR / "Assets" / "Art" / "Characters_64"
UNITY_CHARACTERS_MAIN = UNITY_PROJECT_DIR / "Assets" / "Art" / "Characters"

def generate_all():
    print("=" * 70)
    print("GENERATING NATIVE 64x64 CHARACTER SUITES FOR 'FRAGMENTS'")
    print("=" * 70)

    OUTPUT_DIR_64.mkdir(parents=True, exist_ok=True)
    summary = {}

    for char_id, info in FRAGMENTS_CHARACTERS_64.items():
        print(f"\n[+] Generating {info['name']} ({char_id}) at 64x64 native...")
        target_dir = OUTPUT_DIR_64 / char_id
        res = export_fragments_character_suite_64(char_id, target_dir, scale=4)
        summary[char_id] = res

        print(f"    - Aseprite: {res['aseprite']}")
        print(f"    - SpriteSheet: {res['sheet_png']}")
        print(f"    - Metadata: {res['sheet_json']}")
        print(f"    - Preview GIF (400%): {res['preview_gif']}")
        for k, v in res.items():
            if k not in ("aseprite", "sheet_png", "sheet_json", "preview_gif"):
                print(f"    - Clip [{k}]: {v}")

        # Mirror to Unity Characters_64 and Characters
        if UNITY_PROJECT_DIR.exists():
            unity_char_dir_64 = UNITY_CHARACTERS_64 / char_id
            unity_char_dir_64.mkdir(parents=True, exist_ok=True)
            for f in target_dir.iterdir():
                if f.is_file():
                    shutil.copy2(f, unity_char_dir_64 / f.name)

            unity_char_dir_main = UNITY_CHARACTERS_MAIN / char_id
            unity_char_dir_main.mkdir(parents=True, exist_ok=True)
            for f in target_dir.iterdir():
                if f.is_file():
                    shutil.copy2(f, unity_char_dir_main / f.name)
            print(f"    -> Mirrored to Unity: {unity_char_dir_64} & {unity_char_dir_main}")

    print("\n" + "=" * 70)
    print("SUCCESS: ALL 5 CHARACTERS GENERATED & EXPORTED AT 64x64 NATIVE RESOLUTION")
    print("=" * 70)

if __name__ == "__main__":
    generate_all()
