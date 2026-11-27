import os
import sys
sys.path.insert(0, os.path.abspath("."))
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.forensic_motion_engine import MALE_REST_MAP, _render_matrix as render_old
from scripts.prototype_task011_fixes import (
    M_REST_MAP_CORRECTED,
    _render_matrix as render_new,
    build_corrected_female_walk,
    build_corrected_male_walk,
    build_corrected_male_idle,
)
from libresprite_game_mcp.generators.new_original_adventurers_engine import C_MALE_BLACK

OUT_DIR = "game_assets/evaluations/task_011_walk_and_anatomy_fix"
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Male Arm Anatomy Before vs After
old_male = render_old(MALE_REST_MAP, C_MALE_BLACK)[2]
new_male = render_new(M_REST_MAP_CORRECTED, C_MALE_BLACK)[2]

# Create side by side comparison at 4x
scale = 4
comp_anatomy = Image.new("RGBA", (48 * 2 * scale + 40, 64 * scale + 60), (28, 30, 36, 255))
d = ImageDraw.Draw(comp_anatomy)

d.text((20, 15), "BEFORE (Missing Left Arm)", fill=(220, 120, 120, 255))
d.text((48 * scale + 30, 15), "AFTER (Corrected Arm & Hand)", fill=(120, 220, 140, 255))

old_4x = old_male.resize((48 * scale, 64 * scale), Image.Resampling.NEAREST)
new_4x = new_male.resize((48 * scale, 64 * scale), Image.Resampling.NEAREST)

comp_anatomy.paste(old_4x, (15, 45), old_4x)
comp_anatomy.paste(new_4x, (48 * scale + 25, 45), new_4x)

# Highlight red bounding box on old missing arm
# y=33..37, x=18..21 -> in 4x: (15 + 18*4, 45 + 33*4) = (87, 177) to (15 + 22*4, 45 + 38*4) = (103, 197)
d.rectangle([(85, 175), (105, 197)], outline=(240, 80, 80, 255), width=2)
d.text((85, 202), "Missing!", fill=(240, 80, 80, 255))

# Highlight green box on new corrected arm
# (48*scale + 25 + 18*4, 45 + 33*4) = (289, 177) to (309, 197)
d.rectangle([(287, 175), (309, 197)], outline=(80, 240, 120, 255), width=2)
d.text((287, 202), "Connected!", fill=(80, 240, 120, 255))

comp_anatomy.save(os.path.join(OUT_DIR, "male_arm_anatomy_comparison_4x.png"))
print("Saved male_arm_anatomy_comparison_4x.png")
