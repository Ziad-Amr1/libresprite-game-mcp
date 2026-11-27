"""
Task 008 Forensics:
Extracts exact measurable pixel metrics for:
1. The Female Adventurer - Free (Idle, Walk, Shadow)
2. sample(idle_walk) (Idle, Walk)
3. Texture environment references (TX Plant, TX Tileset Grass, TX Tileset Stone Ground)
"""

from pathlib import Path
from PIL import Image
import numpy as np

ROOT = Path(r"E:\course\03_Programming_Data\game_dev\assets\_test")

def analyze_character_frames(sheet_path: Path, frame_w: int, frame_h: int, label: str):
    print(f"\n=======================================================")
    print(f"ANALYZING: {label} ({sheet_path.name})")
    print(f"=======================================================")
    img = Image.open(sheet_path).convert("RGBA")
    w, h = img.size
    cols = w // frame_w
    rows = h // frame_h
    print(f"Sheet Size: {w}x{h} | Grid: {cols} cols x {rows} rows | Frame: {frame_w}x{frame_h}")
    
    # Analyze row 0 (typically Down) and row 1 (Right-Down / Side)
    for r in range(min(rows, 3)):
        print(f"\n--- ROW {r} (Direction Index {r}) ---")
        row_bboxes = []
        head_tops = []
        foot_bottoms = []
        widths = []
        heights = []
        
        for c in range(cols):
            box = (c * frame_w, r * frame_h, (c + 1) * frame_w, (r + 1) * frame_h)
            frame = img.crop(box)
            bbox = frame.getbbox()
            if bbox:
                # relative to frame (0..frame_w, 0..frame_h)
                x0, y0, x1, y1 = bbox
                fw = x1 - x0
                fh = y1 - y0
                row_bboxes.append((x0, y0, x1, y1))
                head_tops.append(y0)
                foot_bottoms.append(y1)
                widths.append(fw)
                heights.append(fh)
                print(f"  Frame {c}: bbox=({x0}, {y0}, {x1}, {y1}) | W={fw}, H={fh} | Ground Contact y={y1}")
        
        if head_tops:
            min_top, max_top = min(head_tops), max(head_tops)
            min_bot, max_bot = min(foot_bottoms), max(foot_bottoms)
            avg_w = sum(widths) / len(widths)
            avg_h = sum(heights) / len(heights)
            bob_range = max_top - min_top
            print(f"  >> Summary Row {r}: Avg Visible Size={avg_w:.1f}x{avg_h:.1f} | Head Top Bob Range={bob_range}px ({min_top}..{max_top}) | Foot Ground Range={min_bot}..{max_bot}")


def extract_color_palette(sheet_path: Path, label: str):
    img = Image.open(sheet_path).convert("RGBA")
    colors = img.getcolors(maxcolors=65536)
    # filter out alpha == 0
    solid_colors = [c for c in colors if c[1][3] > 0]
    # sort by frequency
    solid_colors.sort(key=lambda x: x[0], reverse=True)
    
    print(f"\n--- PALETTE BREAKDOWN: {label} ({len(solid_colors)} unique solid colors) ---")
    for count, (r, g, b, a) in solid_colors[:25]:
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        hex_code = f"#{r:02x}{g:02x}{b:02x}"
        print(f"  {hex_code} (RGBA: {r:3d},{g:3d},{b:3d},{a:3d}) | Lum: {lum:5.1f} | Pixels: {count:5d}")


def run():
    # 1. The Female Adventurer
    fa_idle = ROOT / "The Female Adventurer - Free/Idle/Idle.png"
    fa_walk = ROOT / "The Female Adventurer - Free/Walk/walk.png"
    analyze_character_frames(fa_idle, 48, 64, "Female Adventurer - Idle")
    analyze_character_frames(fa_walk, 48, 64, "Female Adventurer - Walk")
    extract_color_palette(fa_idle, "Female Adventurer Palette")
    
    # 2. sample(idle_walk)
    sw_idle = ROOT / "sample(idle_walk)/idle/sprite sheets/idle.png"
    sw_walk = ROOT / "sample(idle_walk)/walk/sprite sheets/walk.png"
    analyze_character_frames(sw_idle, 46, 55, "sample(idle_walk) - Idle")
    analyze_character_frames(sw_walk, 45, 58, "sample(idle_walk) - Walk")
    extract_color_palette(sw_idle, "sample(idle_walk) Palette")


if __name__ == "__main__":
    run()
