import os
import pytest
from PIL import Image
import numpy as np

from libresprite_game_mcp.generators.forensic_motion_engine import (
    render_forensic_female_idle,
    render_forensic_male_idle,
    render_forensic_female_walk,
    render_forensic_male_walk,
)

DELIV_DIR = os.path.join("game_assets", "evaluations", "task_011_walk_and_anatomy_fix")


class TestTask011WalkAndAnatomyFix:
    def test_male_left_arm_presence_across_all_idle_frames(self):
        for i in range(8):
            sprite = render_forensic_male_idle(i)[0]
            arr = np.array(sprite)
            # Left arm bounding box (x=18..21, y=32..37)
            l_arm_cnt = np.count_nonzero(arr[32:38, 18:22, 3] > 0)
            r_arm_cnt = np.count_nonzero(arr[32:38, 27:31, 3] > 0)
            assert l_arm_cnt >= 15, f"Male Idle F{i} left arm must have at least 15px, got {l_arm_cnt}"
            assert r_arm_cnt >= 15, f"Male Idle F{i} right arm must have at least 15px, got {r_arm_cnt}"

    def test_male_left_arm_presence_across_all_walk_frames(self):
        for i in range(8):
            sprite = render_forensic_male_walk(i)[0]
            arr = np.array(sprite)
            l_arm_cnt = np.count_nonzero(arr[32:38, 18:22, 3] > 0)
            r_arm_cnt = np.count_nonzero(arr[32:38, 27:31, 3] > 0)
            assert l_arm_cnt >= 15, f"Male Walk F{i} left arm must have at least 15px, got {l_arm_cnt}"
            assert r_arm_cnt >= 15, f"Male Walk F{i} right arm must have at least 15px, got {r_arm_cnt}"

    def test_single_stance_compression_walk_mechanics(self):
        for name, fn in [("Female Walk", render_forensic_female_walk), ("Male Walk", render_forensic_male_walk)]:
            # Frame 1: ONLY right foot compresses to y=43; left foot must NOT touch y=43
            f1_sprite = fn(1)[0]
            arr1 = np.array(f1_sprite)
            # Left foot (x=18..23, y=43)
            l_foot_y43 = np.count_nonzero(arr1[43, 18:24, 3] > 0)
            # Right foot (x=24..30, y=43)
            r_foot_y43 = np.count_nonzero(arr1[43, 24:30, 3] > 0)
            assert r_foot_y43 > 0, f"{name} F1 right foot must compress to y=43"
            assert l_foot_y43 == 0, f"{name} F1 left foot must NOT touch y=43 (no duck-squat!)"

            # Frame 5: ONLY left foot compresses to y=43; right foot must NOT touch y=43
            f5_sprite = fn(5)[0]
            arr5 = np.array(f5_sprite)
            l_foot_y43_f5 = np.count_nonzero(arr5[43, 18:24, 3] > 0)
            r_foot_y43_f5 = np.count_nonzero(arr5[43, 24:30, 3] > 0)
            assert l_foot_y43_f5 > 0, f"{name} F5 left foot must compress to y=43"
            assert r_foot_y43_f5 == 0, f"{name} F5 right foot must NOT touch y=43 (no duck-squat!)"

    def test_passing_knee_floor_clearance(self):
        for name, fn in [("Female Walk", render_forensic_female_walk), ("Male Walk", render_forensic_male_walk)]:
            # Frame 2: Left passing foot clears floor (no pixels at y=41..43 for left leg)
            f2_sprite = fn(2)[0]
            arr2 = np.array(f2_sprite)
            l_pass_y41_43 = np.count_nonzero(arr2[41:44, 18:24, 3] > 0)
            assert l_pass_y41_43 == 0, f"{name} F2 passing left foot must clear floor at y=41..43"

            # Frame 6: Right passing foot clears floor (no pixels at y=41..43 for right leg)
            f6_sprite = fn(6)[0]
            arr6 = np.array(f6_sprite)
            r_pass_y41_43 = np.count_nonzero(arr6[41:44, 24:30, 3] > 0)
            assert r_pass_y41_43 == 0, f"{name} F6 passing right foot must clear floor at y=41..43"

    def test_apex_airborne_push_off(self):
        for name, fn in [("Female Walk", render_forensic_female_walk), ("Male Walk", render_forensic_male_walk)]:
            # Frames 3 and 7: neither foot touches y=42 or y=43
            for f_idx in (3, 7):
                sprite = fn(f_idx)[0]
                arr = np.array(sprite)
                y42_43_cnt = np.count_nonzero(arr[42:44, :, 3] > 0)
                assert y42_43_cnt == 0, f"{name} F{f_idx} apex must be airborne off y=42..43"

    def test_all_deliverables_exist_with_exact_8_frames(self):
        gifs = [
            "compare_female_walk_3way_4x.gif",
            "compare_male_walk_3way_4x.gif",
            "corrected_female_walk.gif",
            "corrected_female_walk_4x.gif",
            "corrected_male_walk.gif",
            "corrected_male_walk_4x.gif",
            "corrected_female_idle.gif",
            "corrected_female_idle_4x.gif",
            "corrected_male_idle.gif",
            "corrected_male_idle_4x.gif",
        ]
        for gname in gifs:
            p = os.path.join(DELIV_DIR, gname)
            assert os.path.isfile(p), f"Missing GIF: {gname}"
            with Image.open(p) as im:
                cnt = 0
                try:
                    while True:
                        cnt += 1
                        im.seek(im.tell() + 1)
                except EOFError:
                    pass
                assert cnt == 8, f"{gname} must have 8 frames, got {cnt}"

    def test_sheets_and_anatomy_comparison_exist(self):
        files = [
            "male_arm_anatomy_comparison_4x.png",
            "corrected_female_walk_sheet.png",
            "corrected_male_walk_sheet.png",
            "corrected_female_idle_sheet.png",
            "corrected_male_idle_sheet.png",
            "task_011_master_female_walk_comparison.png",
            "task_011_master_male_walk_comparison.png",
        ]
        for f in files:
            p = os.path.join(DELIV_DIR, f)
            assert os.path.isfile(p), f"Missing file: {f}"
