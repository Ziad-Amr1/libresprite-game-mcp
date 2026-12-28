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

DELIV_DIR = os.path.join("game_assets", "evaluations", "task_010_animation_forensics")


class TestForensicMotionEngine:
    def test_female_idle_grounding_and_compression(self):
        frames = [render_forensic_female_idle(i)[2] for i in range(8)]
        assert len(frames) == 8
        for i, f in enumerate(frames):
            assert f.size == (48, 64)
            arr = np.array(f)
            ys, xs = np.where(arr[:, :, 3] > 0)
            # Soles remain firmly grounded at baseline
            assert np.max(ys) in (42, 45, 46)

        # F1 and F5 should drop the top of head by 1px
        arr0 = np.array(frames[0])
        arr1 = np.array(frames[1])
        top_0 = np.min(np.where(arr0[:, :, 3] > 0)[0])
        top_1 = np.min(np.where(arr1[:, :, 3] > 0)[0])
        assert top_1 == top_0 + 1, f"F1 top {top_1} must drop +1px relative to F0 top {top_0}"

    def test_male_idle_grounding_and_compression(self):
        frames = [render_forensic_male_idle(i)[2] for i in range(8)]
        assert len(frames) == 8
        for i, f in enumerate(frames):
            assert f.size == (48, 64)
            arr = np.array(f)
            ys, xs = np.where(arr[:, :, 3] > 0)
            assert np.max(ys) in (42, 45, 46)

        arr0 = np.array(frames[0])
        arr1 = np.array(frames[1])
        top_0 = np.min(np.where(arr0[:, :, 3] > 0)[0])
        top_1 = np.min(np.where(arr1[:, :, 3] > 0)[0])
        assert top_1 == top_0 + 1, f"F1 top {top_1} must drop +1px relative to F0 top {top_0}"

    def test_walk_down_compression_and_apex_lift(self):
        for name, fn in [("Female Walk", render_forensic_female_walk), ("Male Walk", render_forensic_male_walk)]:
            # Test sprite layer directly (index 0) to verify foot soles without ground shadow
            sprites = [fn(i)[0] for i in range(8)]
            assert len(sprites) == 8
            
            # F1 Down: compression (bottom hits 43)
            arr1 = np.array(sprites[1])
            bottom_1 = np.max(np.where(arr1[:, :, 3] > 0)[0])
            # F3 Apex: push-off (bottom lifts to 41)
            arr3 = np.array(sprites[3])
            bottom_3 = np.max(np.where(arr3[:, :, 3] > 0)[0])
            
            assert bottom_1 == 43, f"{name}: F1 bottom must compress to y=43, got {bottom_1}"
            assert bottom_3 == 41, f"{name}: F3 apex bottom must lift to y=41, got {bottom_3}"
            assert bottom_1 > bottom_3, f"{name}: F1 bottom ({bottom_1}) must be lower than F3 apex ({bottom_3})"

    def test_all_deliverables_exist_with_8_frames(self):
        expected_gifs = [
            "compare_female_idle_3way_4x.gif",
            "compare_female_walk_3way_4x.gif",
            "compare_male_idle_3way_4x.gif",
            "compare_male_walk_3way_4x.gif",
            "reconstructed_female_idle.gif",
            "reconstructed_female_idle_4x.gif",
            "reconstructed_female_walk.gif",
            "reconstructed_female_walk_4x.gif",
            "reconstructed_male_idle.gif",
            "reconstructed_male_idle_4x.gif",
            "reconstructed_male_walk.gif",
            "reconstructed_male_walk_4x.gif",
        ]
        for gname in expected_gifs:
            gpath = os.path.join(DELIV_DIR, gname)
            assert os.path.isfile(gpath), f"Missing GIF: {gname}"
            with Image.open(gpath) as im:
                cnt = 0
                try:
                    while True:
                        cnt += 1
                        im.seek(im.tell() + 1)
                except EOFError:
                    pass
                assert cnt == 8, f"{gname} has {cnt} frames instead of 8"

    def test_master_filmstrip_sheets_exist(self):
        sheets = [
            "task_010_master_idle_comparison.png",
            "task_010_master_male_idle_comparison.png",
            "task_010_master_walk_comparison.png",
            "task_010_master_male_walk_comparison.png",
            "reconstructed_female_idle_sheet.png",
            "reconstructed_male_idle_sheet.png",
            "reconstructed_female_walk_sheet.png",
            "reconstructed_male_walk_sheet.png",
        ]
        for s in sheets:
            spath = os.path.join(DELIV_DIR, s)
            assert os.path.isfile(spath), f"Missing sheet: {s}"
