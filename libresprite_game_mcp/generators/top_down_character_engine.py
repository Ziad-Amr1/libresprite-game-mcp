"""
Top-Down Character Engine:
Implements the core character sprite design and animation principles
from Slynyrd Pixelblog 22 (Top-Down Character Sprites).

Core Visual Techniques Enforced:
1. Condensed Proportions (The 1/3 to 1/2 Head Rule):
   - In 3/4 top-down perspective, characters are viewed slightly from above.
   - The head accounts for ~40% of the active sprite height, maximizing facial
     readability, hair silhouette, and emotional connection.
   - Proportions stack:
     - Head: y = 4..13 (10px)
     - Torso / Belt: y = 14..21 (8px)
     - Legs / Boots: y = 22..28 (7px)
     - Active footprint: 24-26px height within 32x32 tile bounding box.
2. The Dummy Base Blockout:
   - Simplified geometric silhouette establishing volume and joint pivot points
     before rendering clothing, armor, and fine accessories.
3. Directional Economy (3-to-4 Direction Setup):
   - 3 unique drawn orientations:
     - Down (Facing Forward / South)
     - Up (Facing Backward / North)
     - Side (Profile / East)
   - The Mirror Symmetry Trick: West is generated via horizontal reflection of East,
     cutting animation workload in half while maintaining pixel-perfect symmetry.
4. Top-Down Foreshortened Walk Cycle:
   - 4-frame cyclical loop (Stride A, Pass/Bounce, Stride B, Pass/Return).
   - Downward movement foreshortens legs stepping towards the camera.
   - Upward movement foreshortens legs stepping away, partially occluded by tunic hem.
   - Vertical bounce: 1px head/torso bob on passing frames.
5. Grounding Footprint Shadow:
   - Subtle 12x4 px grounding shadow beneath the feet.
   - Anchors sprite to terrain tiles (grass meadow, stone path, dirt) without floating.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from PIL import Image, ImageDraw, ImageOps

from libresprite_game_mcp.core.palettes import hex_to_rgba

# Calibrated Adventurer Character Palette
PALETTE_HERO = {
    # Skin
    "skin_hi": hex_to_rgba("#e5c5b5"),
    "skin_base": hex_to_rgba("#d2aa99"),
    "skin_shadow": hex_to_rgba("#b88b72"),
    # Hair (Chestnut brown)
    "hair_hi": hex_to_rgba("#7b5c2a"),
    "hair_base": hex_to_rgba("#563915"),
    "hair_shadow": hex_to_rgba("#3d270e"),
    # Tunic / Trousers (Adventurer Blue)
    "tunic_hi": hex_to_rgba("#4a7a96"),
    "tunic_base": hex_to_rgba("#31526b"),
    "tunic_shadow": hex_to_rgba("#1d3345"),
    # Leather (Belt & Boots)
    "leather_hi": hex_to_rgba("#82542a"),
    "leather_base": hex_to_rgba("#5c3818"),
    "leather_shadow": hex_to_rgba("#38200b"),
    # Gold Buckle / Accent
    "gold_hi": hex_to_rgba("#facc15"),
    "gold_base": hex_to_rgba("#d99b26"),
    # Steel Sword / Buckle
    "steel_hi": hex_to_rgba("#deeed6"),
    "steel_base": hex_to_rgba("#8595a1"),
    "steel_shadow": hex_to_rgba("#4e4a4e"),
    # Eye / Outlines
    "dark_outline": hex_to_rgba("#1a1514"),
    "white": hex_to_rgba("#ffffff"),
    # Dummy blockout color
    "dummy_base": hex_to_rgba("#6b7280"),
    "dummy_hi": hex_to_rgba("#9ca3af"),
    "dummy_shadow": hex_to_rgba("#4b5563"),
}

# Footprint Shadow: Soft ground contact ellipse
SHADOW_COLOR = (26, 21, 20, 140)


def create_footprint_shadow(width: int = 32, height: int = 32, cx: int = 16, cy: int = 28) -> Image.Image:
    """Creates a subtle grounding footprint shadow beneath the character's feet."""
    sh = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    # 12x4 px ellipse
    d.ellipse([cx - 6, cy - 2, cx + 5, cy + 1], fill=SHADOW_COLOR)
    return sh


# =============================================================================
# 1. THE DUMMY BASE SILHOUETTE (BLOCKOUT TECHNIQUE)
# =============================================================================

def generate_dummy_sprite(direction: str = "down", size: int = 32) -> Image.Image:
    """
    Renders the simplified anatomical 'dummy' base sprite from Slynyrd Pixelblog 22.
    Demonstrates the condensed 1/3-to-1/2 head-to-body proportion stack:
    - Head: 10px tall (y=4..13)
    - Torso: 8px tall (y=14..21)
    - Legs: 7px tall (y=22..28)
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = size // 2  # 16

    col_base = PALETTE_HERO["dummy_base"]
    col_hi = PALETTE_HERO["dummy_hi"]
    col_sh = PALETTE_HERO["dummy_shadow"]

    if direction == "down":
        # 1. Head (10x9 oval, y=4..13)
        d.rectangle([cx - 4, 4, cx + 3, 13], fill=col_base)
        d.rectangle([cx - 5, 6, cx + 4, 12], fill=col_base)
        # Top highlight
        d.rectangle([cx - 3, 4, cx + 2, 5], fill=col_hi)
        # Chin shadow
        d.rectangle([cx - 3, 13, cx + 2, 13], fill=col_sh)

        # 2. Torso (8x7, y=14..21)
        d.rectangle([cx - 4, 14, cx + 3, 21], fill=col_base)
        d.rectangle([cx - 3, 14, cx + 2, 15], fill=col_hi)
        # Arm nubs
        d.rectangle([cx - 6, 15, cx - 5, 20], fill=col_base)
        d.rectangle([cx + 4, 15, cx + 5, 20], fill=col_base)

        # 3. Legs & Feet (y=22..28)
        # Left leg
        d.rectangle([cx - 4, 22, cx - 2, 28], fill=col_base)
        d.point((cx - 4, 28), fill=col_sh)
        d.point((cx - 3, 28), fill=col_sh)
        # Right leg
        d.rectangle([cx + 1, 22, cx + 3, 28], fill=col_base)
        d.point((cx + 1, 28), fill=col_sh)
        d.point((cx + 2, 28), fill=col_sh)

    elif direction == "up":
        # Rear view dummy (head slightly wider at base, torso backplate, legs)
        d.rectangle([cx - 4, 4, cx + 3, 13], fill=col_base)
        d.rectangle([cx - 5, 6, cx + 4, 12], fill=col_base)
        d.rectangle([cx - 3, 4, cx + 2, 5], fill=col_hi)

        # Torso back
        d.rectangle([cx - 4, 14, cx + 3, 21], fill=col_base)
        d.rectangle([cx - 6, 15, cx - 5, 20], fill=col_sh)
        d.rectangle([cx + 4, 15, cx + 5, 20], fill=col_sh)

        # Rear legs
        d.rectangle([cx - 4, 22, cx - 2, 28], fill=col_base)
        d.rectangle([cx + 1, 22, cx + 3, 28], fill=col_base)

    elif direction in ("east", "side"):
        # Profile dummy: forward head lean, side torso, staggered limbs
        # Head (shifted slightly right)
        d.rectangle([cx - 4, 4, cx + 3, 13], fill=col_base)
        d.rectangle([cx - 3, 5, cx + 4, 12], fill=col_base)
        d.rectangle([cx - 2, 4, cx + 2, 5], fill=col_hi)

        # Torso side
        d.rectangle([cx - 3, 14, cx + 2, 21], fill=col_base)
        # Center arm
        d.rectangle([cx - 1, 15, cx + 1, 21], fill=col_hi)

        # Profile legs (front and back)
        d.rectangle([cx - 2, 22, cx + 1, 28], fill=col_base)
        d.point((cx + 2, 28), fill=col_sh)  # Toe forward

    elif direction == "west":
        side = generate_dummy_sprite("east", size)
        return ImageOps.mirror(side)

    return img


# =============================================================================
# 2. TOP-DOWN ADVENTURER HERO SPRITE GENERATOR
# =============================================================================

def render_top_down_hero_frame(
    direction: str = "down",
    action: str = "idle",
    frame: int = 0,
    size: int = 32,
) -> Dict[str, Image.Image]:
    """
    Renders a fully detailed Top-Down Adventurer Hero adhering to Pixelblog 22:
    - Condensed 1/3-to-1/2 head proportions.
    - 4-direction turnaround (Down, Up, East, West via mirror).
    - Walk cycle with foreshortened stride depth and vertical bounce.
    - Separate shadow layer and composite layer.
    """
    if direction == "west":
        # THE MIRROR SYMMETRY TRICK:
        # Generate east-facing frame and horizontally reflect!
        res_east = render_top_down_hero_frame("east", action, frame, size)
        return {
            "shadow": res_east["shadow"],
            "sprite": ImageOps.mirror(res_east["sprite"]),
            "composite": ImageOps.mirror(res_east["composite"]),
        }

    sprite = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(sprite)
    cx = size // 2  # 16

    # Calculate walk cycle offsets
    # 4-frame walk cycle:
    # 0: Stride A (Left leg forward, right leg back)
    # 1: Pass A (Passing feet, 1px upward bounce)
    # 2: Stride B (Right leg forward, left leg back)
    # 3: Pass B (Passing feet, neutral baseline)
    bob_y = 0
    leg_l_dy = 0
    leg_r_dy = 0
    arm_l_dy = 0
    arm_r_dy = 0

    if action == "walk":
        f = frame % 4
        if f == 0:
            # Stride A
            bob_y = 0
            leg_l_dy = 1
            leg_r_dy = -1
            arm_l_dy = -1
            arm_r_dy = 1
        elif f == 1:
            # Pass A (bounce up 1px)
            bob_y = -1
            leg_l_dy = 0
            leg_r_dy = 0
            arm_l_dy = 0
            arm_r_dy = 0
        elif f == 2:
            # Stride B
            bob_y = 0
            leg_l_dy = -1
            leg_r_dy = 1
            arm_l_dy = 1
            arm_r_dy = -1
        elif f == 3:
            # Pass B
            bob_y = 0
            leg_l_dy = 0
            leg_r_dy = 0
            arm_l_dy = 0
            arm_r_dy = 0
    elif action == "idle":
        # Subtle 2-frame breathing: 0=neutral, 1=inhale (-1px torso)
        if frame % 2 == 1:
            bob_y = 0

    # -------------------------------------------------------------------------
    # DIRECTION: DOWN (Facing Forward / South)
    # -------------------------------------------------------------------------
    if direction == "down":
        # 1. Legs & Boots (y=22..28 + leg_dy)
        # Left Leg
        ly = 22 + leg_l_dy
        d.rectangle([cx - 4, ly, cx - 2, ly + 4], fill=PALETTE_HERO["tunic_shadow"])
        d.rectangle([cx - 4, ly + 5, cx - 2, ly + 6], fill=PALETTE_HERO["leather_base"])
        d.point((cx - 4, ly + 6), fill=PALETTE_HERO["leather_hi"])
        d.point((cx - 2, ly + 6), fill=PALETTE_HERO["leather_shadow"])

        # Right Leg
        ry = 22 + leg_r_dy
        d.rectangle([cx + 1, ry, cx + 3, ry + 4], fill=PALETTE_HERO["tunic_shadow"])
        d.rectangle([cx + 1, ry + 5, cx + 3, ry + 6], fill=PALETTE_HERO["leather_base"])
        d.point((cx + 1, ry + 6), fill=PALETTE_HERO["leather_hi"])
        d.point((cx + 3, ry + 6), fill=PALETTE_HERO["leather_shadow"])

        # 2. Torso & Arms (y=14..21 + bob_y)
        ty = 14 + bob_y
        # Tunic body
        d.rectangle([cx - 4, ty, cx + 3, ty + 5], fill=PALETTE_HERO["tunic_base"])
        d.rectangle([cx - 3, ty, cx + 2, ty + 1], fill=PALETTE_HERO["tunic_hi"])
        # Leather belt
        d.rectangle([cx - 4, ty + 6, cx + 3, ty + 7], fill=PALETTE_HERO["leather_base"])
        d.point((cx - 1, ty + 6), fill=PALETTE_HERO["gold_hi"])
        d.point((cx, ty + 6), fill=PALETTE_HERO["gold_base"])

        # Left Arm / Hand
        ay_l = ty + 1 + arm_l_dy
        d.rectangle([cx - 6, ay_l, cx - 5, ay_l + 4], fill=PALETTE_HERO["tunic_base"])
        d.rectangle([cx - 6, ay_l + 4, cx - 5, ay_l + 5], fill=PALETTE_HERO["skin_base"])

        # Right Arm / Hand
        ay_r = ty + 1 + arm_r_dy
        d.rectangle([cx + 4, ay_r, cx + 5, ay_r + 4], fill=PALETTE_HERO["tunic_base"])
        d.rectangle([cx + 4, ay_r + 4, cx + 5, ay_r + 5], fill=PALETTE_HERO["skin_base"])

        # 3. Head & Face (y=4..13 + bob_y)
        hy = 4 + bob_y
        # Face skin base
        d.rectangle([cx - 4, hy + 3, cx + 3, hy + 9], fill=PALETTE_HERO["skin_base"])
        d.rectangle([cx - 3, hy + 9, cx + 2, hy + 9], fill=PALETTE_HERO["skin_shadow"])
        # Eyes (2px dark, 1px highlight)
        d.point((cx - 3, hy + 5), fill=PALETTE_HERO["dark_outline"])
        d.point((cx - 2, hy + 5), fill=PALETTE_HERO["dark_outline"])
        d.point((cx + 1, hy + 5), fill=PALETTE_HERO["dark_outline"])
        d.point((cx + 2, hy + 5), fill=PALETTE_HERO["dark_outline"])
        d.point((cx - 3, hy + 5), fill=PALETTE_HERO["white"])
        d.point((cx + 1, hy + 5), fill=PALETTE_HERO["white"])

        # Hair (bangs & top canopy)
        d.rectangle([cx - 5, hy, cx + 4, hy + 3], fill=PALETTE_HERO["hair_base"])
        d.rectangle([cx - 4, hy, cx + 3, hy + 1], fill=PALETTE_HERO["hair_hi"])
        # Hair side tufts
        d.rectangle([cx - 5, hy + 2, cx - 5, hy + 6], fill=PALETTE_HERO["hair_base"])
        d.rectangle([cx + 4, hy + 2, cx + 4, hy + 6], fill=PALETTE_HERO["hair_base"])
        d.point((cx - 1, hy + 3), fill=PALETTE_HERO["hair_base"])  # Center fringe

    # -------------------------------------------------------------------------
    # DIRECTION: UP (Facing Backward / North)
    # -------------------------------------------------------------------------
    elif direction == "up":
        # 1. Legs (foreshortened away from camera)
        ly = 22 + leg_l_dy
        d.rectangle([cx - 4, ly, cx - 2, ly + 5], fill=PALETTE_HERO["tunic_shadow"])
        d.rectangle([cx - 4, ly + 4, cx - 2, ly + 5], fill=PALETTE_HERO["leather_base"])

        ry = 22 + leg_r_dy
        d.rectangle([cx + 1, ry, cx + 3, ry + 5], fill=PALETTE_HERO["tunic_shadow"])
        d.rectangle([cx + 1, ry + 4, cx + 3, ry + 5], fill=PALETTE_HERO["leather_base"])

        # 2. Torso Back (y=14..21 + bob_y)
        ty = 14 + bob_y
        d.rectangle([cx - 4, ty, cx + 3, ty + 6], fill=PALETTE_HERO["tunic_base"])
        d.rectangle([cx - 3, ty, cx + 2, ty + 1], fill=PALETTE_HERO["tunic_hi"])
        # Back belt
        d.rectangle([cx - 4, ty + 6, cx + 3, ty + 7], fill=PALETTE_HERO["leather_shadow"])

        # Arms
        ay_l = ty + 1 + arm_l_dy
        d.rectangle([cx - 6, ay_l, cx - 5, ay_l + 4], fill=PALETTE_HERO["tunic_shadow"])
        ay_r = ty + 1 + arm_r_dy
        d.rectangle([cx + 4, ay_r, cx + 5, ay_r + 4], fill=PALETTE_HERO["tunic_shadow"])

        # 3. Head Back (Hair covers entire back of head)
        hy = 4 + bob_y
        d.rectangle([cx - 5, hy, cx + 4, hy + 9], fill=PALETTE_HERO["hair_base"])
        d.rectangle([cx - 4, hy, cx + 3, hy + 2], fill=PALETTE_HERO["hair_hi"])
        d.rectangle([cx - 4, hy + 7, cx + 3, hy + 9], fill=PALETTE_HERO["hair_shadow"])

    # -------------------------------------------------------------------------
    # DIRECTION: EAST (Profile / Three-Quarters)
    # -------------------------------------------------------------------------
    elif direction in ("east", "side"):
        # 1. Profile Legs
        # Back leg (left)
        bly = 22 + leg_l_dy
        d.rectangle([cx - 3, bly, cx - 1, bly + 5], fill=PALETTE_HERO["tunic_shadow"])
        d.rectangle([cx - 3, bly + 4, cx - 1, bly + 6], fill=PALETTE_HERO["leather_shadow"])

        # Front leg (right)
        fly = 22 + leg_r_dy
        d.rectangle([cx, fly, cx + 2, fly + 5], fill=PALETTE_HERO["tunic_base"])
        d.rectangle([cx, fly + 4, cx + 3, fly + 6], fill=PALETTE_HERO["leather_base"])

        # 2. Torso Profile (y=14..21 + bob_y)
        ty = 14 + bob_y
        d.rectangle([cx - 3, ty, cx + 2, ty + 6], fill=PALETTE_HERO["tunic_base"])
        d.rectangle([cx - 3, ty + 6, cx + 2, ty + 7], fill=PALETTE_HERO["leather_base"])
        d.point((cx + 2, ty + 6), fill=PALETTE_HERO["gold_hi"])

        # Arm (swinging in profile)
        ay = ty + 1 + arm_r_dy
        d.rectangle([cx - 1, ay, cx + 1, ay + 4], fill=PALETTE_HERO["tunic_hi"])
        d.rectangle([cx - 1, ay + 4, cx + 1, ay + 5], fill=PALETTE_HERO["skin_base"])

        # 3. Head Profile
        hy = 4 + bob_y
        # Face profile
        d.rectangle([cx - 2, hy + 3, cx + 3, hy + 9], fill=PALETTE_HERO["skin_base"])
        d.point((cx + 4, hy + 6), fill=PALETTE_HERO["skin_base"])  # Nose tip
        d.point((cx + 2, hy + 5), fill=PALETTE_HERO["dark_outline"])  # Profile eye
        d.point((cx + 2, hy + 5), fill=PALETTE_HERO["white"])

        # Hair (crest & back mane)
        d.rectangle([cx - 5, hy, cx + 3, hy + 3], fill=PALETTE_HERO["hair_base"])
        d.rectangle([cx - 4, hy, cx + 1, hy + 1], fill=PALETTE_HERO["hair_hi"])
        d.rectangle([cx - 5, hy + 2, cx - 3, hy + 8], fill=PALETTE_HERO["hair_shadow"])

    # Footprint shadow (always grounded at cy=28 regardless of bob_y)
    shadow = create_footprint_shadow(size, size, cx, cy=28)

    # Composite sprite over shadow
    composite = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))

    return {
        "shadow": shadow,
        "sprite": sprite,
        "composite": composite,
    }


def build_character_walk_strip(direction: str = "down", size: int = 32) -> Image.Image:
    """Builds a horizontal 4-frame animation strip for the specified direction."""
    strip = Image.new("RGBA", (size * 4, size), (0, 0, 0, 0))
    for f in range(4):
        frame_data = render_top_down_hero_frame(direction, action="walk", frame=f, size=size)
        strip.alpha_composite(frame_data["composite"], (f * size, 0))
    return strip


def build_4direction_turnaround(size: int = 32) -> Image.Image:
    """
    Builds a 4-direction turnaround preview:
    [Down (South), East (Right), Up (North), West (Left / Mirrored East)].
    """
    turnaround = Image.new("RGBA", (size * 4, size), (0, 0, 0, 0))
    directions = ["down", "east", "up", "west"]
    for i, d in enumerate(directions):
        frame_data = render_top_down_hero_frame(d, action="idle", frame=0, size=size)
        turnaround.alpha_composite(frame_data["composite"], (i * size, 0))
    return turnaround


# =============================================================================
# 3. REFERENCE-DRIVEN ADVENTURER ENGINE (48x64 FRAME METRIC, 8-FRAME ANIMATION)
# =============================================================================

# Palette for the reconstructed original Adventurer character
PALETTE_ADVENTURER_RECON = {
    # Skin
    "skin_hi": hex_to_rgba("#f2e9f2"),
    "skin_base": hex_to_rgba("#e5c5b5"),
    "skin_mid": hex_to_rgba("#d2aa99"),
    "skin_shadow": hex_to_rgba("#b88b72"),
    # Auburn Hair
    "hair_hi": hex_to_rgba("#b3643d"),
    "hair_base": hex_to_rgba("#854c30"),
    "hair_shadow": hex_to_rgba("#542d19"),
    # Royal Violet / Indigo Tunic & Cloak
    "tunic_hi": hex_to_rgba("#5672b8"),
    "tunic_base": hex_to_rgba("#3b5085"),
    "tunic_shadow": hex_to_rgba("#233154"),
    "tunic_deep": hex_to_rgba("#141b2e"),
    # Leather Gear (Belt, Straps & Boots)
    "leather_hi": hex_to_rgba("#78432a"),
    "leather_base": hex_to_rgba("#522c19"),
    "leather_shadow": hex_to_rgba("#33180b"),
    # Gold Trim & Buckle
    "gold_hi": hex_to_rgba("#facc15"),
    "gold_base": hex_to_rgba("#d99b26"),
    # Outlines (Tinted Dark Plum / Slate)
    "tinted_outline": hex_to_rgba("#1e1424"),
    "sole_black": hex_to_rgba("#000000"),
    "eye_dot": hex_to_rgba("#140d1a"),
    "white": hex_to_rgba("#ffffff"),
}


def render_reference_adventurer_frame(
    direction: str = "down",
    action: str = "idle",
    frame: int = 0,
    frame_w: int = 48,
    frame_h: int = 64,
) -> Dict[str, Image.Image]:
    """
    Renders an original Top-Down Adventurer character adhering to the exact
    48x64 px frame metric, proportions, and 8-frame animation dynamics of
    'The Female Adventurer - Free' reference asset.

    Metrics:
    - Frame Dimensions: 48x64 px.
    - Ground Contact Baseline: Fixed firmly at y = 44 px.
    - Active Sprite Height: 24-25 px (y = 20..44 px).
    - Head & Hair: y = 20..29 px (10px, 40% height ratio).
    - Torso & Tunic: y = 29..36 px (8px, 32% height ratio).
    - Legs & Boots: y = 36..44 px (8px, 32% height ratio).
    - 8-Frame Motion Loop:
      - Idle: 8-frame sinusoidal breathing bob (+-1px).
      - Walk: 8-frame fluid march with contact strides (0, 4) and passing lifts (2, 6).
    """
    if direction == "west":
        # Mirror Symmetry Trick: Horizontal reflection of East
        res_east = render_reference_adventurer_frame("east", action, frame, frame_w, frame_h)
        return {
            "shadow": res_east["shadow"],
            "sprite": ImageOps.mirror(res_east["sprite"]),
            "composite": ImageOps.mirror(res_east["composite"]),
        }

    sprite = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sprite)
    cx = frame_w // 2  # 24

    # Calculate 8-frame animation bob and limb dynamics
    bob_y = 0
    leg_l_dy = 0
    leg_r_dy = 0
    arm_l_dy = 0
    arm_r_dy = 0

    if action == "idle":
        # 8-frame gentle breathing: frames 0..3 at y=0, frames 4..7 bob by +1px
        f8 = frame % 8
        if f8 in (3, 4, 5):
            bob_y = 1
    elif action == "walk":
        # 8-frame fluid harmonic stride cycle
        f8 = frame % 8
        # Stride offsets: Contact A -> Pass A -> Contact B -> Pass B
        march_bobs = [0, 0, -1, 0, 0, 0, -1, 0]
        leg_l_offsets = [2, 1, 0, -1, -2, -1, 0, 1]
        leg_r_offsets = [-2, -1, 0, 1, 2, 1, 0, -1]
        bob_y = march_bobs[f8]
        leg_l_dy = leg_l_offsets[f8]
        leg_r_dy = leg_r_offsets[f8]
        arm_l_dy = -leg_l_dy
        arm_r_dy = -leg_r_dy

    pal = PALETTE_ADVENTURER_RECON

    # -------------------------------------------------------------------------
    # DIRECTION: DOWN (South)
    # -------------------------------------------------------------------------
    if direction == "down":
        # 1. Legs & Boots (y=36..44)
        ly = 36 + leg_l_dy
        d.rectangle([cx - 4, ly, cx - 2, ly + 4], fill=pal["tunic_shadow"])
        d.rectangle([cx - 4, ly + 5, cx - 2, ly + 7], fill=pal["leather_base"])
        d.point((cx - 4, ly + 7), fill=pal["leather_hi"])
        d.point((cx - 2, ly + 7), fill=pal["sole_black"])
        d.point((cx - 3, ly + 8), fill=pal["sole_black"])

        ry = 36 + leg_r_dy
        d.rectangle([cx + 1, ry, cx + 3, ry + 4], fill=pal["tunic_shadow"])
        d.rectangle([cx + 1, ry + 5, cx + 3, ry + 7], fill=pal["leather_base"])
        d.point((cx + 1, ry + 7), fill=pal["leather_hi"])
        d.point((cx + 3, ry + 7), fill=pal["sole_black"])
        d.point((cx + 2, ry + 8), fill=pal["sole_black"])

        # 2. Torso, Tunic & Belt (y=29..36 + bob_y)
        ty = 29 + bob_y
        d.rectangle([cx - 4, ty, cx + 3, ty + 5], fill=pal["tunic_base"])
        d.rectangle([cx - 3, ty, cx + 2, ty + 1], fill=pal["tunic_hi"])
        d.rectangle([cx - 4, ty + 5, cx + 3, ty + 6], fill=pal["tunic_shadow"])
        # Belt & buckle
        d.rectangle([cx - 4, ty + 6, cx + 3, ty + 7], fill=pal["leather_base"])
        d.point((cx - 1, ty + 6), fill=pal["gold_hi"])
        d.point((cx, ty + 6), fill=pal["gold_base"])

        # Arms
        ay_l = ty + 1 + arm_l_dy
        d.rectangle([cx - 6, ay_l, cx - 5, ay_l + 4], fill=pal["tunic_base"])
        d.rectangle([cx - 6, ay_l + 4, cx - 5, ay_l + 5], fill=pal["skin_base"])

        ay_r = ty + 1 + arm_r_dy
        d.rectangle([cx + 4, ay_r, cx + 5, ay_r + 4], fill=pal["tunic_base"])
        d.rectangle([cx + 4, ay_r + 4, cx + 5, ay_r + 5], fill=pal["skin_base"])

        # 3. Head & Hair (y=20..29 + bob_y)
        hy = 20 + bob_y
        # Face skin
        d.rectangle([cx - 4, hy + 3, cx + 3, hy + 8], fill=pal["skin_base"])
        d.rectangle([cx - 3, hy + 8, cx + 2, hy + 8], fill=pal["skin_shadow"])
        # Eyes
        d.point((cx - 3, hy + 5), fill=pal["eye_dot"])
        d.point((cx + 1, hy + 5), fill=pal["eye_dot"])

        # Hair (Auburn canopy with side fringe)
        d.rectangle([cx - 5, hy, cx + 4, hy + 3], fill=pal["hair_base"])
        d.rectangle([cx - 4, hy, cx + 3, hy + 1], fill=pal["hair_hi"])
        d.rectangle([cx - 5, hy + 3, cx - 5, hy + 7], fill=pal["hair_base"])
        d.rectangle([cx + 4, hy + 3, cx + 4, hy + 7], fill=pal["hair_base"])
        d.point((cx - 1, hy + 3), fill=pal["hair_base"])

    # -------------------------------------------------------------------------
    # DIRECTION: UP (North)
    # -------------------------------------------------------------------------
    elif direction == "up":
        # Legs
        ly = 36 + leg_l_dy
        d.rectangle([cx - 4, ly, cx - 2, ly + 5], fill=pal["tunic_shadow"])
        d.rectangle([cx - 4, ly + 4, cx - 2, ly + 7], fill=pal["sole_black"])

        ry = 36 + leg_r_dy
        d.rectangle([cx + 1, ry, cx + 3, ry + 5], fill=pal["tunic_shadow"])
        d.rectangle([cx + 1, ry + 4, cx + 3, ry + 7], fill=pal["sole_black"])

        # Torso Back
        ty = 29 + bob_y
        d.rectangle([cx - 4, ty, cx + 3, ty + 6], fill=pal["tunic_base"])
        d.rectangle([cx - 3, ty, cx + 2, ty + 1], fill=pal["tunic_hi"])
        d.rectangle([cx - 4, ty + 6, cx + 3, ty + 7], fill=pal["leather_shadow"])

        # Arms
        ay_l = ty + 1 + arm_l_dy
        d.rectangle([cx - 6, ay_l, cx - 5, ay_l + 4], fill=pal["tunic_shadow"])
        ay_r = ty + 1 + arm_r_dy
        d.rectangle([cx + 4, ay_r, cx + 5, ay_r + 4], fill=pal["tunic_shadow"])

        # Hair Back
        hy = 20 + bob_y
        d.rectangle([cx - 5, hy, cx + 4, hy + 8], fill=pal["hair_base"])
        d.rectangle([cx - 4, hy, cx + 3, hy + 2], fill=pal["hair_hi"])
        d.rectangle([cx - 4, hy + 7, cx + 3, hy + 9], fill=pal["hair_shadow"])

    # -------------------------------------------------------------------------
    # DIRECTION: EAST (Side / Profile)
    # -------------------------------------------------------------------------
    elif direction in ("east", "side"):
        # Profile Legs
        bly = 36 + leg_l_dy
        d.rectangle([cx - 3, bly, cx - 1, bly + 6], fill=pal["tunic_shadow"])
        d.rectangle([cx - 3, bly + 5, cx - 1, bly + 7], fill=pal["sole_black"])

        fly = 36 + leg_r_dy
        d.rectangle([cx, fly, cx + 2, fly + 6], fill=pal["tunic_base"])
        d.rectangle([cx, fly + 5, cx + 3, fly + 7], fill=pal["leather_base"])
        d.point((cx + 3, fly + 7), fill=pal["sole_black"])

        # Torso Profile
        ty = 29 + bob_y
        d.rectangle([cx - 3, ty, cx + 2, ty + 6], fill=pal["tunic_base"])
        d.rectangle([cx - 3, ty + 6, cx + 2, ty + 7], fill=pal["leather_base"])
        d.point((cx + 2, ty + 6), fill=pal["gold_hi"])

        # Arm
        ay = ty + 1 + arm_r_dy
        d.rectangle([cx - 1, ay, cx + 1, ay + 4], fill=pal["tunic_hi"])
        d.rectangle([cx - 1, ay + 4, cx + 1, ay + 5], fill=pal["skin_base"])

        # Head Profile
        hy = 20 + bob_y
        d.rectangle([cx - 2, hy + 3, cx + 3, hy + 8], fill=pal["skin_base"])
        d.point((cx + 4, hy + 6), fill=pal["skin_base"])  # Nose
        d.point((cx + 2, hy + 5), fill=pal["eye_dot"])

        d.rectangle([cx - 5, hy, cx + 3, hy + 3], fill=pal["hair_base"])
        d.rectangle([cx - 4, hy, cx + 1, hy + 1], fill=pal["hair_hi"])
        d.rectangle([cx - 5, hy + 2, cx - 3, hy + 8], fill=pal["hair_shadow"])

    # Footprint shadow: Grounded firmly at cy = 44 px!
    shadow = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    d_sh = ImageDraw.Draw(shadow)
    # 20x6 px grounding shadow decal matching reference Shadow.png
    d_sh.ellipse([cx - 9, 42, cx + 8, 47], fill=(49, 21, 18, 120))

    composite = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))

    return {
        "shadow": shadow,
        "sprite": sprite,
        "composite": composite,
    }


def build_reference_adventurer_sheet(
    action: str = "walk",
    frame_w: int = 48,
    frame_h: int = 64,
) -> Image.Image:
    """
    Builds a complete 8-column x 4-row sprite sheet (384x256 px)
    for the reconstructed Adventurer character:
    - Row 0: South (Down)
    - Row 1: East (Right)
    - Row 2: North (Up)
    - Row 3: West (Left / Mirrored East)
    """
    cols = 8
    rows = 4
    directions = ["down", "east", "up", "west"]
    sheet = Image.new("RGBA", (cols * frame_w, rows * frame_h), (0, 0, 0, 0))

    for r, d_name in enumerate(directions):
        for c in range(cols):
            frame_data = render_reference_adventurer_frame(
                direction=d_name,
                action=action,
                frame=c,
                frame_w=frame_w,
                frame_h=frame_h,
            )
            sheet.alpha_composite(frame_data["composite"], (c * frame_w, r * frame_h))

    return sheet
