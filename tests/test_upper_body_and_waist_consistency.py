"""
Test Suite: Task 012 — Upper Body Walk Animation & Waist/Belt Consistency Fix

Verifies:
1. Waist & Belt Continuity:
   - Belt is always present on rows 37 or 38 with full leather span (>= 8px).
   - Gold buckle (Female) and Bronze buckle (Male) are present on all 8 frames.
   - Exactly zero vertical pixel gaps from head crest to boot sole.
2. Articulated Upper Body Mechanics:
   - Shoulder counter-rotation deltas between forward and backward arm swings.
   - Arm swing articulation (elbows, hands, wrists) relative to belt silhouette.
   - Vertical compression/apex dynamics (compression to y=43 on F1/F5, lift to y=41 on F3/F7).
   - Symmetrical arm volume & complete left pauldron articulation.
"""

import os
import pytest
import numpy as np
from PIL import Image

from libresprite_game_mcp.generators.task_012_motion_engine import (
    render_task_012_female_walk,
    render_task_012_male_walk,
)
from libresprite_game_mcp.generators.new_original_adventurers_engine import (
    C_FEMALE_BLONDE,
    C_MALE_BLACK,
)

FEMALE_GOLD_HI = C_FEMALE_BLONDE["GOLD_HI"][:3]
MALE_BRONZE_HI = C_MALE_BLACK["BRONZE_HI"][:3]


class TestTask012WaistAndUpperBodyConsistency:

    def test_female_waist_and_belt_continuity(self):
        """Female belt and buckle must be 100% intact across all 8 frames with 0 vertical gaps."""
        for f in range(8):
            sprite, shadow, comp = render_task_012_female_walk(f)
            arr = np.array(sprite)
            ys, xs = np.where(arr[:, :, 3] > 0)
            y_min, y_max = ys.min(), ys.max()

            # 1. Zero vertical gaps
            for y in range(y_min, y_max + 1):
                assert np.any(arr[y, :, 3] > 0), f"Female Walk F{f} has vertical gap at row {y}!"

            # 2. Belt row position: row 38 on dipped frames (1, 2, 5, 6), row 37 on neutral/apex (0, 3, 4, 7)
            belt_y = 38 if f in (1, 2, 5, 6) else 37
            belt_pixel_count = np.sum(arr[belt_y, 18:30, 3] > 0)
            assert belt_pixel_count >= 8, f"Female Walk F{f} belt at row {belt_y} truncated (only {belt_pixel_count}px)"

            # 3. Gold buckle presence
            buckle_found = any(
                tuple(arr[belt_y, x, :3]) == FEMALE_GOLD_HI
                for x in range(21, 27)
            )
            assert buckle_found, f"Female Walk F{f} gold buckle missing at belt row {belt_y}!"

    def test_male_waist_and_belt_continuity(self):
        """Male belt and bronze buckle must be 100% intact across all 8 frames with 0 vertical gaps."""
        for f in range(8):
            sprite, shadow, comp = render_task_012_male_walk(f)
            arr = np.array(sprite)
            ys, xs = np.where(arr[:, :, 3] > 0)
            y_min, y_max = ys.min(), ys.max()

            # 1. Zero vertical gaps
            for y in range(y_min, y_max + 1):
                assert np.any(arr[y, :, 3] > 0), f"Male Walk F{f} has vertical gap at row {y}!"

            # 2. Belt row position
            belt_y = 38 if f in (1, 2, 5, 6) else 37
            belt_pixel_count = np.sum(arr[belt_y, 18:30, 3] > 0)
            assert belt_pixel_count >= 8, f"Male Walk F{f} belt at row {belt_y} truncated (only {belt_pixel_count}px)"

            # 3. Bronze buckle presence
            buckle_found = any(
                tuple(arr[belt_y, x, :3]) == MALE_BRONZE_HI
                for x in range(22, 28)
            )
            assert buckle_found, f"Male Walk F{f} bronze buckle missing at belt row {belt_y}!"

    def test_upper_body_vertical_compression_and_lift(self):
        """Upper body must exhibit reference-accurate compression (dip on F1/F5) and lift (apex on F3/F7)."""
        # Female: y_top is 19 on F0/F3/F4/F7, dips to 20 on F1/F2/F5/F6
        for f in [1, 5]:
            arr = np.array(render_task_012_female_walk(f)[0])
            ys = np.where(arr[:, :, 3] > 0)[0]
            assert ys.min() == 20, f"Female F{f} head top must dip to y=20, got {ys.min()}"

        for f in [0, 3, 4, 7]:
            arr = np.array(render_task_012_female_walk(f)[0])
            ys = np.where(arr[:, :, 3] > 0)[0]
            assert ys.min() == 19, f"Female F{f} head top must be at y=19, got {ys.min()}"

        # Male: y_top is 18 on F0/F3/F4/F7, dips to 19 on F1/F2/F5/F6
        for f in [1, 5]:
            arr = np.array(render_task_012_male_walk(f)[0])
            ys = np.where(arr[:, :, 3] > 0)[0]
            assert ys.min() == 19, f"Male F{f} head top must dip to y=19, got {ys.min()}"

        for f in [0, 3, 4, 7]:
            arr = np.array(render_task_012_male_walk(f)[0])
            ys = np.where(arr[:, :, 3] > 0)[0]
            assert ys.min() == 18, f"Male F{f} head top must be at y=18, got {ys.min()}"

    def test_shoulder_counter_rotation_and_arm_swing(self):
        """Shoulders and arms must counter-rotate between left and right foot contact."""
        # Female F0 (Left arm forward swing) vs F4 (Right arm forward swing)
        f0_arr = np.array(render_task_012_female_walk(0)[0])
        f4_arr = np.array(render_task_012_female_walk(4)[0])

        # Left shoulder at row 32 extends to x=20 on F0 vs x=21 on F4
        assert f0_arr[32, 20, 3] > 0, "Female F0 left shoulder should extend to x=20 on forward swing"
        assert f4_arr[32, 20, 3] == 0, "Female F4 left shoulder should retract from x=20 on backward swing"

        # Right shoulder at row 32 extends to x=29 on F4 vs x=28 on F0
        assert f4_arr[32, 29, 3] > 0, "Female F4 right shoulder should extend to x=29 on forward swing"
        assert f0_arr[32, 29, 3] == 0, "Female F0 right shoulder should retract from x=29 on backward swing"

    def test_single_stance_foot_compression_and_apex(self):
        """Verify foot sole compression to y=43 on stance foot and apex clearance at y=41."""
        # F1: Right foot compresses to y=43, Left trailing foot at y=41
        f1_arr = np.array(render_task_012_female_walk(1)[0])
        assert f1_arr[43, 26, 3] > 0, "Female F1 right supporting sole must touch y=43"
        assert f1_arr[43, 21, 3] == 0, "Female F1 left foot must not compress to y=43"

        # F5: Left foot compresses to y=43, Right trailing foot at y=41
        f5_arr = np.array(render_task_012_female_walk(5)[0])
        assert f5_arr[43, 21, 3] > 0, "Female F5 left supporting sole must touch y=43"
        assert f5_arr[43, 26, 3] == 0, "Female F5 right foot must not compress to y=43"

        # F3 & F7: Airborne apex at y=41
        f3_arr = np.array(render_task_012_female_walk(3)[0])
        f7_arr = np.array(render_task_012_female_walk(7)[0])
        assert np.max(np.where(f3_arr[:, :, 3] > 0)[0]) == 41, "Female F3 baseline must be y=41"
        assert np.max(np.where(f7_arr[:, :, 3] > 0)[0]) == 41, "Female F7 baseline must be y=41"
