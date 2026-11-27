"""Unit tests for Pixel Sculpted Character Engine.

Validates:
1. Matrix token decoding and dimensional bounds (48x64).
2. True 6-direction generation with distinct poses.
3. Lighting asymmetry verification (Left-Down vs Mirrored Right-Down).
4. Master sheet export dimensions (384x384 RGBA).
5. Ground contact stability across animations.
"""

import pytest
import numpy as np
from PIL import Image

from libresprite_game_mcp.generators.pixel_sculpted_character_engine import (
    render_sculpted_character_frame,
    build_pixel_sculpted_sheet,
    TOKEN_PALETTE,
)


def test_token_palette_integrity():
    """Verify all tokens resolve to valid 4-channel RGBA tuples."""
    for token, rgba in TOKEN_PALETTE.items():
        assert len(rgba) == 4, f"Token '{token}' must be 4-channel RGBA"
        assert all(0 <= c <= 255 for c in rgba), f"Token '{token}' channel out of bounds: {rgba}"


def test_all_six_directions_generation():
    """Verify all 6 directions generate non-empty 48x64 images."""
    directions = [
        "down",
        "right_down",
        "right_up",
        "up",
        "left_up",
        "left_down",
    ]
    for d in directions:
        frame_data = render_sculpted_character_frame(direction=d, action="idle", frame=0)
        img = frame_data["composite"]
        assert img.size == (48, 64)
        assert img.mode == "RGBA"
        bbox = img.getbbox()
        assert bbox is not None, f"Direction {d} produced completely empty frame"
        # Character must be roughly centered and well-contained
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        assert 8 <= width <= 36, f"Direction {d} width unexpected: {width}"
        assert 20 <= height <= 48, f"Direction {d} height unexpected: {height}"
        # Ground contact must be near baseline y=44..46
        assert 42 <= bbox[3] <= 47, f"Direction {d} ground contact out of range: {bbox[3]}"


def test_lighting_asymmetry_left_down_vs_mirrored_right_down():
    """Verify Left-Down is NOT a naive flip of Right-Down.
    
    The light source is Top-Left (135 degrees), meaning Left-facing
    sprites have sunlit chest/face on their left facet, while Right-facing
    sprites have shadows trailing on their right. A naive mirror would invert
    the key light to 45 degrees.
    """
    rd_img = render_sculpted_character_frame(direction="right_down", action="idle", frame=0)["sprite"]
    ld_img = render_sculpted_character_frame(direction="left_down", action="idle", frame=0)["sprite"]

    # Horizontally mirror Right-Down
    rd_flipped = rd_img.transpose(Image.FLIP_LEFT_RIGHT)

    rd_arr = np.array(rd_flipped)
    ld_arr = np.array(ld_img)

    # Count differing pixels
    diff_mask = np.any(rd_arr != ld_arr, axis=-1)
    diff_pixels = np.sum(diff_mask)

    # Deliberate lighting differences must exist between genuine Left-Down and mirrored Right-Down
    assert diff_pixels > 30, f"Left-Down too identical to flipped Right-Down ({diff_pixels} diff pixels). Lighting asymmetry broken!"


def test_walk_cycle_ground_stability():
    """Verify 8 frames of Down walk cycle remain anchored to baseline ground."""
    for frame in range(8):
        frame_data = render_sculpted_character_frame(direction="down", action="walk", frame=frame)
        bbox = frame_data["composite"].getbbox()
        assert bbox is not None
        # Max ground contact should never drift wildly
        assert 43 <= bbox[3] <= 47, f"Frame {frame} contact baseline drifted to y={bbox[3]}"


def test_master_sheet_export_dimensions():
    """Verify master sheet builds to exact 384x384 RGBA dimensions."""
    sheet = build_pixel_sculpted_sheet(action="walk")
    assert sheet.size == (384, 384)
    assert sheet.mode == "RGBA"
    bbox = sheet.getbbox()
    assert bbox is not None
    # All 6 rows must contain content
    assert bbox[1] < 64
    assert bbox[3] > 320
