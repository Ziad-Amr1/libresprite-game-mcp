"""
Unit tests for libresprite_game_mcp/generators/top_down_object_engine.py.
Verifies Slynyrd Pixelblog 21 & 13 principles:
- Modular canopy tree (48x64) and conifer pine tree (40x64)
- 4-step blocked rocks (small 16x16, medium 32x32, large 48x32)
- Footprint ground contact shadows
- Forest wall composition
"""

import pytest
from PIL import Image

from libresprite_game_mcp.generators.top_down_object_engine import (
    generate_modular_canopy_tree,
    generate_conifer_pine_tree,
    generate_blocked_rock_small,
    generate_blocked_rock_medium,
    generate_blocked_rock_large,
    build_dense_forest_wall,
)


def test_modular_canopy_tree():
    data = generate_modular_canopy_tree()
    assert "sprite" in data and "shadow" in data
    sprite = data["sprite"]
    shadow = data["shadow"]
    assert sprite.size == (48, 64)
    assert shadow.size == (48, 64)
    assert sprite.getbbox() is not None
    assert shadow.getbbox() is not None


def test_conifer_pine_tree():
    data = generate_conifer_pine_tree()
    assert "sprite" in data and "shadow" in data
    sprite = data["sprite"]
    shadow = data["shadow"]
    assert sprite.size == (40, 64)
    assert shadow.size == (40, 64)
    assert sprite.getbbox() is not None
    assert shadow.getbbox() is not None


def test_blocked_rocks():
    # Small (16x16)
    r_s = generate_blocked_rock_small()
    assert r_s["sprite"].size == (16, 16)
    assert r_s["shadow"].size == (16, 16)

    # Medium (32x32)
    r_m = generate_blocked_rock_medium()
    assert r_m["sprite"].size == (32, 32)
    assert r_m["shadow"].size == (32, 32)

    # Large (48x32)
    r_l = generate_blocked_rock_large()
    assert r_l["sprite"].size == (48, 32)
    assert r_l["shadow"].size == (48, 32)


def test_dense_forest_wall():
    wall = build_dense_forest_wall(width=160, height=80)
    assert wall.size == (160, 80)
    assert wall.getbbox() is not None
