import os
import pytest
from PIL import Image
import numpy as np

from libresprite_game_mcp.generators.pose_and_animation_engine import (
    render_female_pose,
    render_male_pose,
    render_female_idle_frame,
    render_male_idle_frame,
    render_female_walk_frame,
    render_male_walk_frame,
    FEMALE_POSES,
    MALE_POSES,
)

DELIVERABLES_DIR = os.path.join(
    "game_assets", "evaluations", "task_009_character_poses_and_animations"
)

class TestPoseAndAnimationEngine:
    def test_pose_names_available(self):
        assert len(FEMALE_POSES) == 3
        assert "relaxed_standing" in FEMALE_POSES
        assert "ready_stance" in FEMALE_POSES
        assert "vigilant_scout" in FEMALE_POSES

        assert len(MALE_POSES) == 3
        assert "rogue_idle" in MALE_POSES
        assert "duelist_stance" in MALE_POSES
        assert "alert_stalking" in MALE_POSES

    def test_female_poses_dimensions_and_content(self):
        for pose_name in FEMALE_POSES:
            sprite, shadow, composite = render_female_pose(pose_name)
            assert isinstance(composite, Image.Image)
            assert composite.size == (48, 64)
            assert composite.mode == "RGBA"
            arr = np.array(composite)
            alpha = arr[:, :, 3]
            # Must have non-trivial opaque content
            assert np.count_nonzero(alpha > 0) > 100
            # Feet must be near baseline y=42..46
            ys, xs = np.where(alpha > 0)
            assert np.max(ys) in (44, 45, 46)

    def test_male_poses_dimensions_and_content(self):
        for pose_name in MALE_POSES:
            sprite, shadow, composite = render_male_pose(pose_name)
            assert isinstance(composite, Image.Image)
            assert composite.size == (48, 64)
            assert composite.mode == "RGBA"
            arr = np.array(composite)
            alpha = arr[:, :, 3]
            assert np.count_nonzero(alpha > 0) > 100
            ys, xs = np.where(alpha > 0)
            assert np.max(ys) in (44, 45, 46)

    def test_female_idle_frames(self):
        frames = [render_female_idle_frame(i)[2] for i in range(8)]
        assert len(frames) == 8
        # Each frame must be 48x64 RGBA
        for i, f in enumerate(frames):
            assert f.size == (48, 64)
            assert f.mode == "RGBA"
            arr = np.array(f)
            ys, xs = np.where(arr[:, :, 3] > 0)
            # Soles remain grounded
            assert np.max(ys) in (45, 46)

        # Check breathing oscillation: frame 3 or 4 should lift the chest/head
        arr0 = np.array(frames[0])
        arr3 = np.array(frames[3])
        y0_min = np.min(np.where(arr0[:, :, 3] > 0)[0])
        y3_min = np.min(np.where(arr3[:, :, 3] > 0)[0])
        assert y3_min <= y0_min

    def test_male_idle_frames(self):
        frames = [render_male_idle_frame(i)[2] for i in range(8)]
        assert len(frames) == 8
        for i, f in enumerate(frames):
            assert f.size == (48, 64)
            assert f.mode == "RGBA"
            arr = np.array(f)
            ys, xs = np.where(arr[:, :, 3] > 0)
            assert np.max(ys) in (45, 46)

    def test_female_walk_frames(self):
        frames = [render_female_walk_frame(i)[2] for i in range(8)]
        assert len(frames) == 8
        for i, f in enumerate(frames):
            assert f.size == (48, 64)
            assert f.mode == "RGBA"
            arr = np.array(f)
            ys, xs = np.where(arr[:, :, 3] > 0)
            # Baseline maintains grounding
            assert np.max(ys) in (45, 46)

    def test_male_walk_frames(self):
        frames = [render_male_walk_frame(i)[2] for i in range(8)]
        assert len(frames) == 8
        for i, f in enumerate(frames):
            assert f.size == (48, 64)
            assert f.mode == "RGBA"
            arr = np.array(f)
            ys, xs = np.where(arr[:, :, 3] > 0)
            assert np.max(ys) in (45, 46)

    def test_exported_deliverables_exist(self):
        expected_files = [
            "task_009_pose_exploration_sheet.png",
            "task_009_pose_exploration_sheet_2x.png",
            "task_009_master_animation_filmstrips.png",
            "task_009_master_animation_filmstrips_2x.png",
            "female_idle_sheet.png",
            "female_walk_sheet.png",
            "male_idle_sheet.png",
            "male_walk_sheet.png",
            "female_idle.gif",
            "female_idle_4x.gif",
            "female_walk.gif",
            "female_walk_4x.gif",
            "male_idle.gif",
            "male_idle_4x.gif",
            "male_walk.gif",
            "male_walk_4x.gif",
        ]
        for fname in expected_files:
            fpath = os.path.join(DELIVERABLES_DIR, fname)
            assert os.path.isfile(fpath), f"Missing deliverable: {fname}"

    def test_gif_animation_frame_counts(self):
        gif_names = [
            "female_idle.gif",
            "female_idle_4x.gif",
            "female_walk.gif",
            "female_walk_4x.gif",
            "male_idle.gif",
            "male_idle_4x.gif",
            "male_walk.gif",
            "male_walk_4x.gif",
        ]
        for gname in gif_names:
            gpath = os.path.join(DELIVERABLES_DIR, gname)
            with Image.open(gpath) as im:
                frames_count = 0
                try:
                    while True:
                        frames_count += 1
                        im.seek(im.tell() + 1)
                except EOFError:
                    pass
                assert frames_count == 8, f"{gname} has {frames_count} frames instead of 8"
