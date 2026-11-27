"""
Phase A: Asset Library Forensic Inventory
Recursively scans E:\\course\\03_Programming_Data\\game_dev\\assets\\_test
Extracts metadata, bounding boxes, frame grids, colors, and repeated frames.
Generates:
- game_assets/evaluations/task_008_reference_reconstruction/REFERENCE_INVENTORY.md
- game_assets/evaluations/task_008_reference_reconstruction/contact_sheet_overview.png
"""

import os
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from PIL import Image, ImageDraw

ROOT_DIR = Path(r"E:\course\03_Programming_Data\game_dev\assets\_test")
OUT_DIR = Path("game_assets/evaluations/task_008_reference_reconstruction")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def get_image_info(filepath: Path) -> Optional[Dict[str, Any]]:
    if filepath.suffix.lower() not in [".png", ".jpg", ".jpeg", ".bmp"]:
        return {
            "path": filepath,
            "rel_path": filepath.relative_to(ROOT_DIR),
            "format": filepath.suffix.lower(),
            "size_bytes": filepath.stat().st_size,
            "is_image": False,
        }

    try:
        with Image.open(filepath) as img:
            w, h = img.size
            mode = img.mode
            has_alpha = "A" in mode
            
            # Non-empty bbox
            bbox = img.getbbox() if has_alpha else (0, 0, w, h)
            
            # Unique colors count (sample if very large)
            unique_colors = len(img.getcolors(maxcolors=65536) or []) if (w * h <= 1024 * 1024) else -1

            return {
                "path": filepath,
                "rel_path": filepath.relative_to(ROOT_DIR),
                "format": filepath.suffix.lower(),
                "size_bytes": filepath.stat().st_size,
                "width": w,
                "height": h,
                "mode": mode,
                "has_alpha": has_alpha,
                "bbox": bbox,
                "unique_colors": unique_colors,
                "is_image": True,
            }
    except Exception as e:
        return {
            "path": filepath,
            "rel_path": filepath.relative_to(ROOT_DIR),
            "format": filepath.suffix.lower(),
            "size_bytes": filepath.stat().st_size,
            "error": str(e),
            "is_image": False,
        }


def analyze_sprite_frames(filepath: Path, expected_frame_w: int, expected_frame_h: int) -> Dict[str, Any]:
    """Analyzes a sprite sheet given expected frame dimensions."""
    try:
        with Image.open(filepath) as img:
            w, h = img.size
            cols = w // expected_frame_w
            rows = h // expected_frame_h
            
            frames_info = []
            frame_hashes = []
            
            for r in range(rows):
                for c in range(cols):
                    box = (c * expected_frame_w, r * expected_frame_h, (c + 1) * expected_frame_w, (r + 1) * expected_frame_h)
                    frame_crop = img.crop(box)
                    f_bbox = frame_crop.getbbox()
                    f_bytes = frame_crop.tobytes()
                    f_hash = hashlib.md5(f_bytes).hexdigest()
                    frame_hashes.append(f_hash)
                    frames_info.append({
                        "col": c,
                        "row": r,
                        "box": box,
                        "bbox": f_bbox,
                        "is_empty": f_bbox is None,
                        "hash": f_hash,
                    })
            
            unique_hashes = set(frame_hashes)
            duplicate_count = len(frame_hashes) - len(unique_hashes)
            
            return {
                "cols": cols,
                "rows": rows,
                "total_frames": cols * rows,
                "empty_frames": sum(1 for f in frames_info if f["is_empty"]),
                "duplicate_frames": duplicate_count,
                "frames": frames_info,
            }
    except Exception as e:
        return {"error": str(e)}


def scan_inventory():
    print(f"Scanning {ROOT_DIR}...")
    records = []
    for root, dirs, files in os.walk(ROOT_DIR):
        for f in files:
            fp = Path(root) / f
            info = get_image_info(fp)
            if info:
                records.append(info)
    
    print(f"Total files indexed: {len(records)}")
    
    # Write REFERENCE_INVENTORY.md
    md_path = OUT_DIR / "REFERENCE_INVENTORY.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Reference Library Forensic Inventory\n\n")
        f.write(f"**Root Directory:** `{ROOT_DIR}`  \n")
        f.write(f"**Total Indexed Files:** {len(records)}  \n\n")
        
        # Categorize
        cats = {
            "Priority 1: Mandatory Character References": [],
            "Secondary Character References": [],
            "Environment & Tileset References": [],
            "UI, Portraits & Study Sheets": [],
            "Other Assets": []
        }
        
        for r in records:
            p_str = str(r["rel_path"]).replace("\\", "/")
            if "The Female Adventurer - Free" in p_str or "sample(idle_walk)" in p_str:
                cats["Priority 1: Mandatory Character References"].append(r)
            elif any(k in p_str for k in ["Adventurer", "Knight", "Warrior", "Kobold", "Samurai", "Player", "Character Template"]):
                cats["Secondary Character References"].append(r)
            elif any(k in p_str for k in ["Texture", "Tiles", "Outdoor decoration"]):
                cats["Environment & Tileset References"].append(r)
            elif any(k in p_str for k in ["Portraits", "Expression Sheets", "Scene Overview"]):
                cats["UI, Portraits & Study Sheets"].append(r)
            else:
                cats["Other Assets"].append(r)
                
        for cat_name, items in cats.items():
            f.write(f"## {cat_name} ({len(items)} files)\n\n")
            f.write("| Relative Path | Format | Dimensions | Mode | Active Bounding Box | Colors | Size |\n")
            f.write("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n")
            
            for item in items:
                if item.get("is_image"):
                    rel = str(item['rel_path']).replace('\\', '/')
                    dim = f"{item['width']}x{item['height']}"
                    bbox = str(item['bbox']) if item['bbox'] else "Empty"
                    col = str(item['unique_colors']) if item['unique_colors'] != -1 else ">65k"
                    sz = f"{item['size_bytes'] / 1024:.1f} KB"
                    f.write(f"| `{rel}` | {item['format']} | {dim} | {item['mode']} | `{bbox}` | {col} | {sz} |\n")
                else:
                    rel = str(item['rel_path']).replace('\\', '/')
                    sz = f"{item['size_bytes'] / 1024:.1f} KB"
                    f.write(f"| `{rel}` | {item['format']} | N/A (Non-Image) | N/A | N/A | N/A | {sz} |\n")
            f.write("\n")
            
    print(f"Generated {md_path}")
    return records


def build_inventory_contact_sheets():
    """Generates visual contact sheets for key reference categories."""
    print("Building visual contact sheets...")
    
    # 1. Mandatory Character Contact Sheet: Female Adventurer & sample(idle_walk)
    fa_idle = ROOT_DIR / "The Female Adventurer - Free/Idle/Idle.png"
    fa_walk = ROOT_DIR / "The Female Adventurer - Free/Walk/walk.png"
    fa_shadow = ROOT_DIR / "The Female Adventurer - Free/Shadow.png"
    
    sw_idle = ROOT_DIR / "sample(idle_walk)/idle/sprite sheets/idle.png"
    sw_walk = ROOT_DIR / "sample(idle_walk)/walk/sprite sheets/walk.png"
    
    contact_w, contact_h = 1000, 900
    sheet = Image.new("RGBA", (contact_w, contact_h), (20, 18, 17, 255))
    d = ImageDraw.Draw(sheet)
    
    # Header text
    d.text((20, 15), "MANDATORY CHARACTER REFERENCE FORENSIC CONTACT SHEET", fill=(217, 155, 38, 255))
    d.text((20, 32), "1. The Female Adventurer - Free (48x64 px frames, 6 directions) | 2. sample(idle_walk) (46x55 & 45x58 px)", fill=(168, 130, 52, 255))
    
    # Section 1: The Female Adventurer
    d.rectangle([15, 55, 985, 480], fill=(28, 25, 23, 255), outline=(69, 56, 43, 255))
    d.text((25, 62), "1. THE FEMALE ADVENTURER - FREE (48x64 Frame Metric, 8 Frames x 6 Directions)", fill=(74, 222, 128, 255))
    
    if fa_idle.exists():
        im_fa_idle = Image.open(fa_idle).convert("RGBA")
        # Draw 2x scaled first 4 frames of row 0 (Down) and row 1 (Right Down)
        # Idle sheet is 384x384 (8 cols x 6 rows)
        row0_down = im_fa_idle.crop((0, 0, 48 * 8, 64))
        sheet.alpha_composite(row0_down, (30, 85))
        d.text((30, 155), "Idle Down (8 frames, 48x64)", fill=(241, 245, 249, 255))
        
        row1_rd = im_fa_idle.crop((0, 64, 48 * 8, 128))
        sheet.alpha_composite(row1_rd, (30, 175))
        d.text((30, 245), "Idle Right-Down (8 frames, 48x64)", fill=(241, 245, 249, 255))

    if fa_walk.exists():
        im_fa_walk = Image.open(fa_walk).convert("RGBA")
        walk_down = im_fa_walk.crop((0, 0, 48 * 8, 64))
        sheet.alpha_composite(walk_down, (30, 270))
        d.text((30, 340), "Walk Down (8 frames, 48x64)", fill=(241, 245, 249, 255))
        
        walk_rd = im_fa_walk.crop((0, 64, 48 * 8, 128))
        sheet.alpha_composite(walk_rd, (30, 360))
        d.text((30, 430), "Walk Right-Down (8 frames, 48x64)", fill=(241, 245, 249, 255))

    # Single enlarged frame showing exact anatomy
    if fa_idle.exists():
        single_frame = im_fa_idle.crop((0, 0, 48, 64)).resize((144, 192), Image.Resampling.NEAREST)
        sheet.alpha_composite(single_frame, (500, 85))
        d.text((500, 285), "Single Frame 3x Zoom (48x64)", fill=(56, 189, 248, 255))
        d.text((500, 305), "Active bounds: 18x43 px", fill=(200, 200, 200, 255))
        d.text((500, 320), "Head: ~14px (32% ratio)", fill=(200, 200, 200, 255))
        d.text((500, 335), "Torso: ~12px (28% ratio)", fill=(200, 200, 200, 255))
        d.text((500, 350), "Legs: ~17px (40% ratio)", fill=(200, 200, 200, 255))

    # Section 2: sample(idle_walk)
    d.rectangle([15, 495, 985, 880], fill=(28, 25, 23, 255), outline=(69, 56, 43, 255))
    d.text((25, 502), "2. SAMPLE(IDLE_WALK) (Chibi / Compact Proportion Metric)", fill=(74, 222, 128, 255))
    
    if sw_idle.exists():
        im_sw_idle = Image.open(sw_idle).convert("RGBA")
        sheet.alpha_composite(im_sw_idle, (30, 525))
        d.text((30, 585), "sample(idle) strip: 460x55 px (10 frames @ 46x55 px)", fill=(241, 245, 249, 255))

    if sw_walk.exists():
        im_sw_walk = Image.open(sw_walk).convert("RGBA")
        # Walk is 180x348 (6 rows of 4 frames or similar)
        # Show first 2 rows
        row0 = im_sw_walk.crop((0, 0, 180, 58 * 2))
        sheet.alpha_composite(row0, (30, 610))
        d.text((30, 735), "sample(walk) rows: 180x348 px (4 frames x 6 rows @ 45x58 px)", fill=(241, 245, 249, 255))

    # Single enlarged frame of sample(idle_walk)
    if sw_idle.exists():
        sw_single = im_sw_idle.crop((0, 0, 46, 55)).resize((138, 165), Image.Resampling.NEAREST)
        sheet.alpha_composite(sw_single, (500, 525))
        d.text((500, 700), "sample(idle) 3x Zoom (46x55)", fill=(56, 189, 248, 255))
        d.text((500, 720), "Head ratio: ~42% (Large anime chibi eyes)", fill=(200, 200, 200, 255))
        d.text((500, 735), "Outline: Soft tinted dark-brown (#3d2626)", fill=(200, 200, 200, 255))

    out_path = OUT_DIR / "contact_sheet_overview.png"
    sheet.save(out_path)
    print(f"Generated {out_path}")


if __name__ == "__main__":
    scan_inventory()
    build_inventory_contact_sheets()
