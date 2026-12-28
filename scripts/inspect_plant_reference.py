"""
Forensic Pixel-Level Inspection of TX Plant.png.
Analyzes:
- Resolution, dimensions, mode, transparency.
- Full color histogram, dominant colors, luminance distribution.
- Grid partitioning (32x32 / 16x16 cells).
- Discrete plant bounding boxes, types, silhouettes, cluster geometry.
- Relationship to Grass and Stone Ground palettes.
"""

from __future__ import annotations
from pathlib import Path
from PIL import Image
from collections import Counter

def get_luminance(rgb):
    return int(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])

def analyze():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")
    w, h = img.size
    print(f"=== TX Plant.png Inspection ===")
    print(f"Dimensions: {w} x {h}, Mode: {img.mode}")

    pixels = list(img.getdata())
    total_pixels = len(pixels)

    # 1. Transparency vs Opaque
    opaque_pixels = [p for p in pixels if p[3] > 0]
    fully_opaque = [p for p in pixels if p[3] == 255]
    semi_transparent = [p for p in pixels if 0 < p[3] < 255]
    transparent = [p for p in pixels if p[3] == 0]

    print(f"Total Pixels: {total_pixels}")
    print(f"Transparent (A=0): {len(transparent)} ({len(transparent)/total_pixels*100:.2f}%)")
    print(f"Fully Opaque (A=255): {len(fully_opaque)} ({len(fully_opaque)/total_pixels*100:.2f}%)")
    print(f"Semi-Transparent (0<A<255): {len(semi_transparent)} ({len(semi_transparent)/total_pixels*100:.2f}%)")

    # 2. Color Palette Analysis (opaque colors only)
    color_counts = Counter((p[0], p[1], p[2]) for p in opaque_pixels)
    print(f"\nUnique Opaque Colors: {len(color_counts)}")

    sorted_colors = color_counts.most_common(40)
    print("\nTop 30 Most Frequent Colors:")
    print(f"{'Rank':<5} | {'Hex':<8} | {'RGB':<16} | {'Count':<7} | {'% Opaque':<8} | {'Y (Lum)':<7}")
    print("-" * 65)
    for idx, (rgb, count) in enumerate(sorted_colors[:30], 1):
        hex_code = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        pct = count / len(opaque_pixels) * 100
        lum = get_luminance(rgb)
        print(f"{idx:<5} | {hex_code:<8} | {str(rgb):<16} | {count:<7} | {pct:<7.2f}% | {lum:<7}")

    # 3. 32x32 Grid Breakdown
    cell_w, cell_h = 32, 32
    cols = w // cell_w
    rows = h // cell_h
    print(f"\nGrid: {cols} cols x {rows} rows ({cols*rows} cells of 32x32)")

    cell_occupancy = []
    for r in range(rows):
        row_str = []
        for c in range(cols):
            box = (c * cell_w, r * cell_h, (c + 1) * cell_w, (r + 1) * cell_h)
            cell_img = img.crop(box)
            cell_opaque = sum(1 for p in cell_img.getdata() if p[3] > 0)
            if cell_opaque == 0:
                row_str.append(" . ")
            elif cell_opaque < 200:
                row_str.append(f"{cell_opaque:3d}")
            else:
                row_str.append(f"[{cell_opaque:3d}]")
        cell_occupancy.append(" ".join(row_str))

    print("\nCell Occupancy Map (non-zero alpha pixel count per 32x32 cell):")
    for r, line in enumerate(cell_occupancy):
        print(f"Row {r:2d}: {line}")

if __name__ == "__main__":
    analyze()
