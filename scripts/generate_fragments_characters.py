"""
Generates all bespoke pixel art characters for Fragments.
Exports to game_assets/fragments/ and mirrors directly into:
E:/course/03_Programming_Data/game_dev/projects/Fragments/Assets/Art/Characters/
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from libresprite_game_mcp.generators.fragments_character_generator import (
    FRAGMENTS_CHARACTERS,
    export_fragments_character_suite,
)

def main():
    repo_out = Path("game_assets/fragments")
    unity_out = Path("E:/course/03_Programming_Data/game_dev/projects/Fragments/Assets/Art/Characters")

    print(f"============================================================")
    print(f"Generating Characters for FRAGMENTS")
    print(f"Output repo: {repo_out}")
    print(f"Unity target: {unity_out}")
    print(f"============================================================")

    results = []
    for char_id in FRAGMENTS_CHARACTERS:
        print(f"\n[+] Generating {char_id}...")
        char_repo_dir = repo_out / char_id
        res = export_fragments_character_suite(
            char_id=char_id,
            output_dir=char_repo_dir,
            export_unity_copy_dir=unity_out,
        )
        print(f"    - Name: {res['name']}")
        print(f"    - Frames: {res['total_frames']} across {res['animations']}")
        print(f"    - Sprite sheet: {res['sheet_png']}")
        print(f"    - Preview: {res['preview_gif']}")
        if "unity_export_dir" in res:
            print(f"    - Mirrored to Unity: {res['unity_export_dir']}")
        results.append(res)

    print("\n============================================================")
    print(f"Successfully generated all {len(results)} Fragments characters!")
    print("============================================================")

if __name__ == "__main__":
    main()
