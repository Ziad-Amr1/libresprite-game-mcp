"""
Pixel Art Material Library and Procedural Shader Engine.
Provides a comprehensive catalog of 24+ foundational pixel art materials
and procedural rendering primitives:
- Metamaterial color ramps (Deep Shadow, Shadow, Mid-tone, Highlight, Specular, Rim)
- Surface texture generators (Wood Grain, Stone Chisel, Crystal Facets, Lava Fissures, Metal Glints, Glass Refraction)
- Spherical shader preview generator (16x16 and 32x32 material spheres)
- Seamless material texture tile generator
- Faux-3D beveled material panel generator
- Grayscale luminance re-mapping engine (re-skin any sprite into Gold, Steel, Obsidian, Wood, Emerald, etc.)
"""

from __future__ import annotations

import math
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple, Union
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba


# ==============================================================================
# 1. ENUMS AND DATA SCHEMAS
# ==============================================================================

class MaterialCategory(str, Enum):
    METAL = "metal"
    WOOD = "wood"
    STONE = "stone"
    GEM_CRYSTAL = "gem_crystal"
    GLASS = "glass"
    FLUID = "fluid"
    FABRIC = "fabric"
    ORGANIC = "organic"
    ENERGY = "energy"


class TexturePattern(str, Enum):
    SMOOTH_SPECULAR = "smooth_specular"     # Clean polished metal / glass
    DIRECTIONAL_GRAIN = "directional_grain" # Wood fiber lines
    SPECKLED_NOISE = "speckled_noise"       # Granite stone stippling
    CRYSTAL_FACET = "crystal_facet"         # Sharp prismatic planes
    VISCOUS_BUBBLE = "viscous_bubble"       # Liquid droplets & froth
    CRACKED_FISSURE = "cracked_fissure"     # Magma crust / rock cracks
    FIBER_WEAVE = "fiber_weave"             # Cloth / burlap weave
    ORGANIC_TUFT = "organic_tuft"           # Moss pillows & foliage clumps


class Material:
    """Represents a pixel art material definition with chromatic ramps and physical surface traits."""

    def __init__(
        self,
        name: str,
        display_name: str,
        category: MaterialCategory,
        shadow_deep: str,
        shadow: str,
        mid_tone: str,
        highlight: str,
        specular: str,
        rim_light: Optional[str] = None,
        outline_color: Optional[str] = None,
        roughness: float = 0.5,        # 0.0 = mirror smooth; 1.0 = matte rough
        specular_power: float = 8.0,   # Sharpness of glint
        translucency: float = 0.0,     # 0.0 = solid; 1.0 = clear
        texture_pattern: TexturePattern = TexturePattern.SMOOTH_SPECULAR,
        description: str = "",
    ):
        self.name = name.lower().replace(" ", "_")
        self.display_name = display_name
        self.category = category
        self.c_deep = hex_to_rgba(shadow_deep)
        self.c_shadow = hex_to_rgba(shadow)
        self.c_mid = hex_to_rgba(mid_tone)
        self.c_hi = hex_to_rgba(highlight)
        self.c_spec = hex_to_rgba(specular)
        self.c_rim = hex_to_rgba(rim_light) if rim_light else self.c_hi
        self.c_outline = hex_to_rgba(outline_color) if outline_color else self.c_deep

        self.roughness = max(0.0, min(1.0, roughness))
        self.specular_power = specular_power
        self.translucency = translucency
        self.texture_pattern = texture_pattern
        self.description = description

    @property
    def ramp(self) -> List[RGBA]:
        """Returns 5-tier color ramp from darkest to brightest."""
        return [self.c_deep, self.c_shadow, self.c_mid, self.c_hi, self.c_spec]

    def sample_ramp(self, t: float) -> RGBA:
        """
        Samples the material ramp at normalized luminance t in [0.0, 1.0].
        Interpolates cleanly across the 5 color stops.
        """
        t = max(0.0, min(1.0, t))
        stops = self.ramp
        scaled_t = t * (len(stops) - 1)
        idx = int(scaled_t)
        if idx >= len(stops) - 1:
            return stops[-1]
        frac = scaled_t - idx
        c1 = stops[idx]
        c2 = stops[idx + 1]
        return (
            int(c1[0] + (c2[0] - c1[0]) * frac),
            int(c1[1] + (c2[1] - c1[1]) * frac),
            int(c1[2] + (c2[2] - c1[2]) * frac),
            int(c1[3] + (c2[3] - c1[3]) * frac),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "display_name": self.display_name,
            "category": self.category.value,
            "ramp_hex": [
                f"#{self.c_deep[0]:02x}{self.c_deep[1]:02x}{self.c_deep[2]:02x}",
                f"#{self.c_shadow[0]:02x}{self.c_shadow[1]:02x}{self.c_shadow[2]:02x}",
                f"#{self.c_mid[0]:02x}{self.c_mid[1]:02x}{self.c_mid[2]:02x}",
                f"#{self.c_hi[0]:02x}{self.c_hi[1]:02x}{self.c_hi[2]:02x}",
                f"#{self.c_spec[0]:02x}{self.c_spec[1]:02x}{self.c_spec[2]:02x}",
            ],
            "roughness": self.roughness,
            "texture_pattern": self.texture_pattern.value,
            "description": self.description,
        }


# ==============================================================================
# 2. FOUNDATIONAL MATERIAL CATALOG
# ==============================================================================

MATERIAL_CATALOG: Dict[str, Material] = {}

def register_material(mat: Material) -> Material:
    MATERIAL_CATALOG[mat.name] = mat
    return mat


# --- METALS ---
register_material(Material(
    name="polished_gold",
    display_name="Polished Royal Gold",
    category=MaterialCategory.METAL,
    shadow_deep="#451a03", shadow="#78350f", mid_tone="#d97706", highlight="#eab308", specular="#ffffff",
    rim_light="#fef08a", outline_color="#271202", roughness=0.15, specular_power=14.0,
    texture_pattern=TexturePattern.SMOOTH_SPECULAR,
    description="Luminous polished golden alloy with brilliant white specular glints and deep amber crevices.",
))

register_material(Material(
    name="cold_steel",
    display_name="Forged Cold Steel",
    category=MaterialCategory.METAL,
    shadow_deep="#0f172a", shadow="#1e293b", mid_tone="#475569", highlight="#94a3b8", specular="#ffffff",
    rim_light="#cbd5e1", outline_color="#020617", roughness=0.25, specular_power=10.0,
    texture_pattern=TexturePattern.SMOOTH_SPECULAR,
    description="Chiseled battle-hardened steel with high-contrast bevels and specular sheen.",
))

register_material(Material(
    name="aged_bronze",
    display_name="Aged Patina Bronze",
    category=MaterialCategory.METAL,
    shadow_deep="#1c1917", shadow="#44403c", mid_tone="#78350f", highlight="#b45309", specular="#34d399",
    rim_light="#6ee7b7", outline_color="#0c0a09", roughness=0.55, specular_power=6.0,
    texture_pattern=TexturePattern.SPECKLED_NOISE,
    description="Ancient copper-tin alloy exhibiting oxidized green verdigris patina highlights.",
))

register_material(Material(
    name="cyber_chrome",
    display_name="Cybernetic Mirror Chrome",
    category=MaterialCategory.METAL,
    shadow_deep="#030712", shadow="#1f2937", mid_tone="#6b7280", highlight="#e5e7eb", specular="#ffffff",
    rim_light="#38bdf8", outline_color="#000000", roughness=0.05, specular_power=20.0,
    texture_pattern=TexturePattern.SMOOTH_SPECULAR,
    description="Ultra-reflective mirror chrome with extreme contrast sky/ground horizon reflections.",
))

register_material(Material(
    name="rusted_iron",
    display_name="Corroded Rusted Iron",
    category=MaterialCategory.METAL,
    shadow_deep="#1e1b4b", shadow="#3f110c", mid_tone="#7c2d12", highlight="#c2410c", specular="#ea580c",
    rim_light="#fdba74", outline_color="#180604", roughness=0.85, specular_power=3.0,
    texture_pattern=TexturePattern.SPECKLED_NOISE,
    description="Decayed iron metal heavily pitted with rough reddish-orange ferric oxide.",
))

# --- WOODS ---
register_material(Material(
    name="honey_oak",
    display_name="Polished Honey Oak",
    category=MaterialCategory.WOOD,
    shadow_deep="#451a03", shadow="#78350f", mid_tone="#92400e", highlight="#b45309", specular="#f59e0b",
    rim_light="#fbbf24", outline_color="#271202", roughness=0.45, specular_power=5.0,
    texture_pattern=TexturePattern.DIRECTIONAL_GRAIN,
    description="Warm honey-hued hardwood timber displaying distinct parallel wood grain fibers.",
))

register_material(Material(
    name="dark_mahogany",
    display_name="Royal Dark Mahogany",
    category=MaterialCategory.WOOD,
    shadow_deep="#180604", shadow="#3f110c", mid_tone="#601b13", highlight="#8b251a", specular="#b83828",
    rim_light="#e11d48", outline_color="#0a0201", roughness=0.35, specular_power=6.0,
    texture_pattern=TexturePattern.DIRECTIONAL_GRAIN,
    description="Dense crimson-tinted antique hardwood with rich luxurious luster.",
))

register_material(Material(
    name="ancient_bark",
    display_name="Rough Ancient Bark",
    category=MaterialCategory.WOOD,
    shadow_deep="#1f0d02", shadow="#381a07", mid_tone="#5c2f0d", highlight="#7a4218", specular="#65a30d",
    rim_light="#84cc16", outline_color="#0f0601", roughness=0.90, specular_power=2.0,
    texture_pattern=TexturePattern.CRACKED_FISSURE,
    description="Rugged furrowed tree trunk bark overgrown with mossy shelf crevices.",
))

# --- STONES & MINERALS ---
register_material(Material(
    name="granite_stone",
    display_name="Speckled Mountain Granite",
    category=MaterialCategory.STONE,
    shadow_deep="#0f172a", shadow="#1e293b", mid_tone="#334155", highlight="#64748b", specular="#94a3b8",
    rim_light="#cbd5e1", outline_color="#020617", roughness=0.80, specular_power=4.0,
    texture_pattern=TexturePattern.SPECKLED_NOISE,
    description="Hard igneous rock characterized by quartz speckles and sharp fracture ridges.",
))

register_material(Material(
    name="mossy_cobble",
    display_name="Mossy Dungeon Cobblestone",
    category=MaterialCategory.STONE,
    shadow_deep="#0f172a", shadow="#1e293b", mid_tone="#334155", highlight="#166534", specular="#22c55e",
    rim_light="#4ade80", outline_color="#020617", roughness=0.75, specular_power=4.0,
    texture_pattern=TexturePattern.SPECKLED_NOISE,
    description="Weathered damp stone masonry enveloped in lush green moss mortar.",
))

register_material(Material(
    name="obsidian_void",
    display_name="Glassy Abyssal Obsidian",
    category=MaterialCategory.STONE,
    shadow_deep="#030712", shadow="#0f172a", mid_tone="#2e1065", highlight="#581c87", specular="#c084fc",
    rim_light="#e879f9", outline_color="#000000", roughness=0.10, specular_power=16.0,
    texture_pattern=TexturePattern.CRYSTAL_FACET,
    description="Extremely dark volcanic glass exhibiting razor conchoidal fractures and violet sheen.",
))

register_material(Material(
    name="white_marble",
    display_name="Polished White Marble",
    category=MaterialCategory.STONE,
    shadow_deep="#475569", shadow="#94a3b8", mid_tone="#cbd5e1", highlight="#f1f5f9", specular="#ffffff",
    rim_light="#ffffff", outline_color="#334155", roughness=0.20, specular_power=12.0,
    texture_pattern=TexturePattern.SMOOTH_SPECULAR,
    description="Elegant fine-grained metamorphic stone displaying subtle mineral veining and soft luster.",
))

# --- GEMS & CRYSTALS ---
register_material(Material(
    name="ruby_crystal",
    display_name="Prismatic Radiant Ruby",
    category=MaterialCategory.GEM_CRYSTAL,
    shadow_deep="#450a0a", shadow="#991b1b", mid_tone="#dc2626", highlight="#f87171", specular="#ffffff",
    rim_light="#fca5a5", outline_color="#260404", roughness=0.08, specular_power=18.0,
    texture_pattern=TexturePattern.CRYSTAL_FACET,
    description="Faceted corundum gemstone with intense red internal refraction and white gleams.",
))

register_material(Material(
    name="sapphire_gem",
    display_name="Deep Ocean Sapphire",
    category=MaterialCategory.GEM_CRYSTAL,
    shadow_deep="#082f49", shadow="#0369a1", mid_tone="#0284c7", highlight="#38bdf8", specular="#ffffff",
    rim_light="#bae6fd", outline_color="#031e33", roughness=0.08, specular_power=18.0,
    texture_pattern=TexturePattern.CRYSTAL_FACET,
    description="Radiant deep royal azure gem with diamond-cut angular facet planes.",
))

register_material(Material(
    name="emerald_shard",
    display_name="Luminous Emerald Shard",
    category=MaterialCategory.GEM_CRYSTAL,
    shadow_deep="#022c22", shadow="#065f46", mid_tone="#059669", highlight="#10b981", specular="#ffffff",
    rim_light="#6ee7b7", outline_color="#011b15", roughness=0.08, specular_power=18.0,
    texture_pattern=TexturePattern.CRYSTAL_FACET,
    description="Vibrant beryl emerald crystal with hexagonal prismatic fracture faces.",
))

register_material(Material(
    name="celestial_amethyst",
    display_name="Celestial Twilight Amethyst",
    category=MaterialCategory.GEM_CRYSTAL,
    shadow_deep="#2e1065", shadow="#581c87", mid_tone="#7e22ce", highlight="#a855f7", specular="#ffffff",
    rim_light="#f0abfc", outline_color="#170638", roughness=0.10, specular_power=16.0,
    texture_pattern=TexturePattern.CRYSTAL_FACET,
    description="Ethereal purple quartz cluster emitting faint ambient bioluminescence.",
))

# --- GLASS ---
register_material(Material(
    name="clear_glass",
    display_name="Refractive Clear Glass",
    category=MaterialCategory.GLASS,
    shadow_deep="#0f172a", shadow="#0284c7", mid_tone="#38bdf8", highlight="#e0f2fe", specular="#ffffff",
    rim_light="#ffffff", outline_color="#0f172a", roughness=0.05, specular_power=20.0,
    translucency=0.65,
    texture_pattern=TexturePattern.SMOOTH_SPECULAR,
    description="Translucent silica glass featuring sharp surface glints and inner caustic transparency.",
))

# --- FLUIDS & LIQUIDS ---
register_material(Material(
    name="healing_elixir",
    display_name="Bubbling Healing Elixir",
    category=MaterialCategory.FLUID,
    shadow_deep="#7f1d1d", shadow="#b91c1c", mid_tone="#ef4444", highlight="#f87171", specular="#ffffff",
    rim_light="#fca5a5", outline_color="#450a0a", roughness=0.15, specular_power=12.0,
    translucency=0.40,
    texture_pattern=TexturePattern.VISCOUS_BUBBLE,
    description="Effervescent magical crimson liquid with floating luminous recovery bubbles.",
))

register_material(Material(
    name="mana_water",
    display_name="Shimmering Mana Water",
    category=MaterialCategory.FLUID,
    shadow_deep="#1e1b4b", shadow="#1d4ed8", mid_tone="#0ea5e9", highlight="#67e8f9", specular="#ffffff",
    rim_light="#a5f3fc", outline_color="#0f172a", roughness=0.10, specular_power=15.0,
    translucency=0.45,
    texture_pattern=TexturePattern.VISCOUS_BUBBLE,
    description="Pure enchanted blue spring fluid infused with shimmering arcane currents.",
))

register_material(Material(
    name="molten_lava",
    display_name="Viscous Molten Lava",
    category=MaterialCategory.FLUID,
    shadow_deep="#451a03", shadow="#991b1b", mid_tone="#ea580c", highlight="#f59e0b", specular="#fef08a",
    rim_light="#fffbeb", outline_color="#180604", roughness=0.40, specular_power=8.0,
    texture_pattern=TexturePattern.CRACKED_FISSURE,
    description="Superheated incandescent magma with dark cooling basalt crust fissures.",
))

register_material(Material(
    name="toxic_acid",
    display_name="Corrosive Toxic Acid",
    category=MaterialCategory.FLUID,
    shadow_deep="#14532d", shadow="#15803d", mid_tone="#22c55e", highlight="#86efac", specular="#ffffff",
    rim_light="#bbf7d0", outline_color="#052e16", roughness=0.20, specular_power=12.0,
    texture_pattern=TexturePattern.VISCOUS_BUBBLE,
    description="Bubbling phosphorescent emerald acid producing caustic venomous vapor.",
))

# --- FABRICS & LEATHERS ---
register_material(Material(
    name="royal_velvet",
    display_name="Royal Burgundy Velvet",
    category=MaterialCategory.FABRIC,
    shadow_deep="#260404", shadow="#450a0a", mid_tone="#881337", highlight="#be123c", specular="#f43f5e",
    rim_light="#fb7185", outline_color="#150202", roughness=0.70, specular_power=3.0,
    texture_pattern=TexturePattern.FIBER_WEAVE,
    description="Heavy woven plush velvet displaying smooth pillowy shadows and soft matte sheen.",
))

register_material(Material(
    name="worn_leather",
    display_name="Supple Worn Leather",
    category=MaterialCategory.FABRIC,
    shadow_deep="#271202", shadow="#451a03", mid_tone="#78350f", highlight="#a16207", specular="#d97706",
    rim_light="#eab308", outline_color="#170801", roughness=0.60, specular_power=4.0,
    texture_pattern=TexturePattern.DIRECTIONAL_GRAIN,
    description="Tanned hide leather exhibiting micro-creases, wear marks, and warm burnished highlights.",
))

# --- ORGANICS ---
register_material(Material(
    name="dense_moss",
    display_name="Lush Cushion Moss",
    category=MaterialCategory.ORGANIC,
    shadow_deep="#052e16", shadow="#14532d", mid_tone="#16a34a", highlight="#4ade80", specular="#86efac",
    rim_light="#bbf7d0", outline_color="#021a0c", roughness=0.95, specular_power=1.5,
    texture_pattern=TexturePattern.ORGANIC_TUFT,
    description="Soft micro-tufted bryophyte moss forming velvety forest floor cushions.",
))

register_material(Material(
    name="solar_fire",
    display_name="Incandescent Solar Fire",
    category=MaterialCategory.ENERGY,
    shadow_deep="#7f1d1d", shadow="#dc2626", mid_tone="#f97316", highlight="#fde047", specular="#ffffff",
    rim_light="#ffffff", outline_color="#450a0a", roughness=0.05, specular_power=20.0,
    texture_pattern=TexturePattern.VISCOUS_BUBBLE,
    description="Blazing elemental flame with glowing white core and cascading orange heat aura.",
))


# ==============================================================================
# 3. PROCEDURAL MATERIAL SHADER PRIMITIVES
# ==============================================================================

def render_material_sphere(
    material_or_name: Union[Material, str],
    size: int = 16,
) -> Image.Image:
    """
    Renders a standard pixel art material sample sphere (shader ball) of dimension (size x size).
    Accurately models:
    - Spherical 3D surface normal: N = (nx, ny, nz)
    - Directional sun light from top-left: L = normalize((-1.0, -1.0, 1.2))
    - Diffuse Lambertian falloff: N . L
    - Specular Blinn-Phong highlight glint at (-0.35, -0.35)
    - Ambient bounce / rim light from bottom-right: N . R
    - Distinct surface texture patterns (wood grain, stone fissures, crystal facets, bubbles, etc.)
    """
    if isinstance(material_or_name, str):
        mat = MATERIAL_CATALOG.get(material_or_name.lower().replace(" ", "_"))
        if not mat:
            raise KeyError(f"Material '{material_or_name}' not found in catalog.")
    else:
        mat = material_or_name

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    r = size / 2.0
    cx = r - 0.5
    cy = r - 0.5

    # Light vectors
    # Main Key Light: Top-Left (-0.55, -0.55, 0.62)
    lx, ly, lz = -0.55, -0.55, 0.62
    l_len = math.sqrt(lx*lx + ly*ly + lz*lz)
    lx, ly, lz = lx / l_len, ly / l_len, lz / l_len

    # Rim / Bounce Light: Bottom-Right (0.6, 0.6, -0.3)
    rx, ry, rz = 0.6, 0.6, -0.3
    r_len = math.sqrt(rx*rx + ry*ry + rz*rz)
    rx, ry, rz = rx / r_len, ry / r_len, rz / r_len

    # Halfway vector for specular
    vx, vy, vz = 0.0, 0.0, 1.0  # Camera directly in front
    hx, hy, hz = lx + vx, ly + vy, lz + vz
    h_len = math.sqrt(hx*hx + hy*hy + hz*hz)
    hx, hy, hz = hx / h_len, hy / h_len, hz / h_len

    for y in range(size):
        for x in range(size):
            dx = (x - cx) / (r - 0.5)
            dy = (y - cy) / (r - 0.5)
            dist_sq = dx * dx + dy * dy

            if dist_sq > 1.0:
                continue

            # 1-pixel dark outline edge
            if dist_sq >= (1.0 - (1.2 / r)):
                d.point((x, y), fill=mat.c_outline)
                continue

            # Surface Normal vector on sphere
            nz = math.sqrt(max(0.0, 1.0 - dist_sq))
            nx, ny = dx, dy

            # Diffuse term (N . L)
            n_dot_l = max(0.0, nx * lx + ny * ly + nz * lz)

            # Specular term (N . H)^power
            n_dot_h = max(0.0, nx * hx + ny * hy + nz * hz)
            spec = math.pow(n_dot_h, mat.specular_power) if (1.0 - mat.roughness) > 0.05 else 0.0

            # Rim / Bounce light (N . R)
            n_dot_r = max(0.0, nx * rx + ny * ry + nz * rz)
            rim = n_dot_r * 0.35

            # Base normalized material luminance t in [0.0, 1.0]
            base_t = 0.15 + (n_dot_l * 0.70) + (rim * 0.15)

            # Apply surface texture modulation
            tex_mod = 0.0
            if mat.texture_pattern == TexturePattern.DIRECTIONAL_GRAIN:
                # Wood fiber lines
                grain = math.sin((x * 1.5 + y * 0.3) + math.sin(y * 0.8) * 2.0)
                tex_mod = grain * 0.12 * mat.roughness

            elif mat.texture_pattern == TexturePattern.SPECKLED_NOISE:
                # Granite stipple noise
                noise = ((x * 17 + y * 31) % 19) / 19.0 - 0.5
                tex_mod = noise * 0.18 * mat.roughness

            elif mat.texture_pattern == TexturePattern.CRYSTAL_FACET:
                # Prismatic flat diagonal facet planes
                facet_id = int((x * 0.7 + y * 0.7) / (size / 4.0))
                facet_tilt = ((facet_id % 3) - 1) * 0.15
                tex_mod = facet_tilt

            elif mat.texture_pattern == TexturePattern.CRACKED_FISSURE:
                # Lava / bark fissures
                fissure = math.sin(x * 1.2) * math.cos(y * 1.2)
                if abs(fissure) < 0.2:
                    tex_mod = -0.30

            elif mat.texture_pattern == TexturePattern.VISCOUS_BUBBLE:
                # Highlight glint ring around edge for liquid droplet
                if dist_sq > 0.45 and dist_sq < 0.65 and dy > 0:
                    tex_mod = 0.15

            final_t = max(0.0, min(1.0, base_t + tex_mod))
            col = mat.sample_ramp(final_t)

            # High-intensity specular gleam dot
            if spec > 0.65 and (1.0 - mat.roughness) > 0.3:
                col = mat.c_spec if spec < 0.88 else hex_to_rgba("#ffffff")

            d.point((x, y), fill=col)

    return img


def shade_bevel_rect(
    material_or_name: Union[Material, str],
    width: int,
    height: int,
    raised: bool = True,
    border_width: int = 1,
) -> Image.Image:
    """
    Renders a beveled rectangle using the material's color ramp.
    Raised: Highlight on Top/Left, Shadow on Bottom/Right (e.g. Button, Frame).
    Recessed (raised=False): Shadow on Top/Left, Highlight on Bottom/Right (e.g. Slot, Meter Track).
    """
    if isinstance(material_or_name, str):
        mat = MATERIAL_CATALOG[material_or_name.lower().replace(" ", "_")]
    else:
        mat = material_or_name

    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Outline
    d.rectangle([0, 0, width - 1, height - 1], fill=mat.c_mid, outline=mat.c_outline)

    # Bevel lines
    c_light = mat.c_hi if raised else mat.c_shadow
    c_dark = mat.c_shadow if raised else mat.c_hi

    for b in range(1, border_width + 1):
        # Top & Left
        d.line([(b, b), (width - 1 - b, b)], fill=c_light)
        d.line([(b, b), (b, height - 1 - b)], fill=c_light)
        # Bottom & Right
        d.line([(b, height - 1 - b), (width - 1 - b, height - 1 - b)], fill=c_dark)
        d.line([(width - 1 - b, b), (width - 1 - b, height - 1 - b)], fill=c_dark)

    # Corner specular gleam for smooth materials
    if raised and mat.roughness < 0.3:
        d.point((border_width, border_width), fill=mat.c_spec)

    return img


def recolor_with_material(
    grayscale_img: Image.Image,
    material_or_name: Union[Material, str],
) -> Image.Image:
    """
    Re-skins any sprite mask or grayscale image into the target material.
    Maps input pixel luminance [0..255] onto the material's 5-color ramp,
    preserving the original alpha channel.
    """
    if isinstance(material_or_name, str):
        mat = MATERIAL_CATALOG[material_or_name.lower().replace(" ", "_")]
    else:
        mat = material_or_name

    src = grayscale_img.convert("RGBA")
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    src_pixels = src.load()
    out_pixels = out.load()

    w, h = src.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = src_pixels[x, y]
            if a == 0:
                continue
            # Perceived luminance: Y = 0.299 R + 0.587 G + 0.114 B
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            col = mat.sample_ramp(lum)
            # Retain original alpha
            out_pixels[x, y] = (col[0], col[1], col[2], min(col[3], a))

    return out


# ==============================================================================
# 4. MASTER MATERIAL SHOWCASE GENERATOR
# ==============================================================================

def generate_material_library_sheet(output_path: Optional[Path] = None) -> Image.Image:
    """
    Generates a master pixel art material palette sheet showcasing all 24 materials:
    - 24 material sample spheres (32x32)
    - 5-stop color swatches for each material
    - Categorized groupings (Metal, Wood, Stone, Gem, Glass, Fluid, Fabric, Organic, Energy)
    """
    from libresprite_game_mcp.generators.title_generator import FONT_3X5, FONT_5X7
    from libresprite_game_mcp.generators.ui_generator import draw_bitmap_text

    card_w = 120
    card_h = 60
    cols = 4
    materials = list(MATERIAL_CATALOG.values())
    rows = math.ceil(len(materials) / cols)

    pad_x = 16
    pad_y = 48
    gap_x = 12
    gap_y = 12

    sheet_w = pad_x * 2 + cols * card_w + (cols - 1) * gap_x
    sheet_h = pad_y + rows * card_h + (rows - 1) * gap_y + 16

    sheet = Image.new("RGBA", (sheet_w, sheet_h), hex_to_rgba("#020617"))
    d = ImageDraw.Draw(sheet)

    # Grid background pattern
    for y in range(0, sheet_h, 16):
        d.line([(0, y), (sheet_w - 1, y)], fill=(15, 23, 42, 120))
    for x in range(0, sheet_w, 16):
        d.line([(x, 0), (x, sheet_h - 1)], fill=(15, 23, 42, 120))

    # Header Title
    draw_bitmap_text(sheet, "PIXEL ART MATERIAL LIBRARY", pad_x, 10, hex_to_rgba("#fef08a"), font_type="5x7", scale=2, shadow_color=hex_to_rgba("#000000"))
    draw_bitmap_text(sheet, "24 FOUNDATIONAL MATERIAL DEFINITIONS & PROCEDURAL SPHERICAL SHADERS", pad_x + 2, 28, hex_to_rgba("#94a3b8"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    # Render each material card
    for idx, mat in enumerate(materials):
        c = idx % cols
        r_idx = idx // cols
        card_x = pad_x + c * (card_w + gap_x)
        card_y = pad_y + r_idx * (card_h + gap_y)

        # Card backing
        d.rectangle([card_x, card_y, card_x + card_w - 1, card_y + card_h - 1], fill=hex_to_rgba("#0f172a"), outline=hex_to_rgba("#334155"))

        # Render 32x32 material sphere
        sphere = render_material_sphere(mat, size=32)
        sheet.alpha_composite(sphere, (card_x + 6, card_y + 6))

        # Title text
        # Truncate title if long
        title = mat.display_name.upper()
        if len(title) > 13:
            title = title[:12] + "."
        draw_bitmap_text(sheet, title, card_x + 44, card_y + 6, hex_to_rgba("#f8fafc"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))
        draw_bitmap_text(sheet, mat.category.value.upper(), card_x + 44, card_y + 14, hex_to_rgba("#64748b"), font_type="3x5")

        # Color Ramp Swatches (5 squares of 8x8)
        for s_idx, col in enumerate(mat.ramp):
            sw_x = card_x + 44 + s_idx * 14
            sw_y = card_y + 24
            d.rectangle([sw_x, sw_y, sw_x + 11, sw_y + 9], fill=col, outline=hex_to_rgba("#020617"))

        # Physical stats: roughness bar
        draw_bitmap_text(sheet, f"ROUGH: {int(mat.roughness * 100)}%", card_x + 44, card_y + 38, hex_to_rgba("#94a3b8"), font_type="3x5")

    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(output_path)

    return sheet
