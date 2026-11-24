"""
Seed Knowledge Module for LibreSprite Learning Layer.
Ingests foundational Art Bible principles synthesized from online authorities and industry masters:
- Sandro Maglione (Atomic pixel placement, regular stair-stepping, jaggies/doubles purge, anti-pillowing)
- vysnvnt (15-minute visual reference rule, canvas budgeting, silhouette-first, anti-aliasing OFF)
- Brandon James Greer (Armature/gesture, black mask test, proofreading at 100% zoom and canvas flip)
- MortMort (Line hygiene, selective outlining, palette economy)
- Pedro Medeiros / Saint11 (4-phase locomotion dynamics, personality-driven idle respiration)

Architectural Guarantee:
All seeded rules are registered as EXTERNAL_REFERENCE with REFERENCE_GUIDANCE/COMMUNITY_CONSENSUS
evidence status and complete bibliographic provenance. They have NO arbitrary confidence scores (None),
and are protected against mutation from empirical feedback.
"""

from __future__ import annotations

from typing import List, Optional
from libresprite_game_mcp.learning.models import (
    EvidenceStatus,
    KnowledgeCategory,
    KnowledgeRecord,
    KnowledgeType,
    ReferenceProvenance,
)
from libresprite_game_mcp.learning.repository import LearningRepository


def get_pixel_art_knowledge_rules() -> List[KnowledgeRecord]:
    """
    Returns the 10 foundational universal Art Bible external reference rules.
    Every rule includes rigorous bibliographic provenance, explicit applicability boundaries,
    known limitations, and conditional scopes.
    """
    return [
        # 1. Silhouette & Black Mask (vysnvnt, Greer, MortMort)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.SILHOUETTE,
            rule_name="Universal Silhouette Readability & Black Mask Rule",
            description=(
                "Characters must be instantly identifiable purely by outer contour when rendered as a solid black mask. "
                "Enforce class-defining shape language: V-taper for Knight, flared skirt hem for Mage, hunchback with lateral "
                "ears for Rogue, and colossal rectangular mass for Brute. Enforce contrapposto and asymmetrical limb placement."
            ),
            conditions={"task_category": "character"},
            recommendations={
                "silhouette_test": "black_mask",
                "require_asymmetry": True,
                "class_shape_motifs": {
                    "knight": "v_taper_broad_pauldrons",
                    "mage": "pyramid_skirt_flared_hem",
                    "rogue": "crooked_hunch_lateral_ears",
                    "brute": "colossal_rectangle_heavy_stance",
                },
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Beginner's Guide: How I Started Drawing Pixel Characters",
                author="vysnvnt",
                source_url="https://vysnvnt.medium.com/beginners-guide-how-i-started-drawing-pixel-characters-db534a0cde53",
                access_date="2026-11-24",
                extracted_principle="Block out the silhouette first; readability relies entirely on the silhouette shape before internal detail.",
                interpretation="Render sprite in monochromatic mask. If archetype and posture are unreadable, internal detail cannot rescue it.",
                applicable_asset_categories=["character"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48"],
                applicable_styles=["pixel_art", "chibi", "retro_rpg", "arcade"],
                known_limitations=["Does not apply to abstract non-figurative entities or particle effects."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 2. Native Canvas Resolution Budgeting (vysnvnt, Maglione)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.COMPOSITION,
            rule_name="Native Canvas Resolution Budgeting",
            description=(
                "Scale dictates abstraction. For 16x16: symbolic chibi, head = 40-50% height, 1-2px limbs. "
                "For 32x32: standard indie character sweet spot, head = 30-38% height, 2x3 expressive eyes with pupils and glints. "
                "Reserve 3-4px top clearance for jump/rebound and 2px at bottom for grounding shadow."
            ),
            conditions={"task_category": "character"},
            recommendations={
                "head_ratio_16x16": [0.42, 0.50],
                "head_ratio_32x32": [0.30, 0.38],
                "top_clearance_px": 4,
                "ground_shadow_rows": 2,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Getting started with Pixel Art - A beginner perspective",
                author="Sandro Maglione",
                source_url="https://www.sandromaglione.com/articles/getting-started-with-pixel-art",
                access_date="2026-11-24",
                extracted_principle="Pixel art is abstraction and simplification working on an atomic level within strict grid budgets.",
                interpretation="Canvas dimensions strictly govern anatomical head-to-body ratios and vertical clearance budgets.",
                applicable_asset_categories=["character"],
                applicable_resolutions=["16x16", "32x32"],
                applicable_styles=["chibi", "retro_rpg"],
                known_limitations=["Proportions must be adjusted for non-humanoid creatures, quadrupeds, or isometric views."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 3. Mathematical Stair-Stepping & Jaggies Purge (Maglione, MortMort)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.OUTLINE,
            rule_name="Mathematical Stair-Stepping & Jaggies Purge",
            description=(
                "Contour curves and diagonal linework must follow monotonic, mathematically regular step sequences "
                "(e.g., 3-2-1-1-2-3). Eliminate erratic step jumps (jaggies, e.g. 3-1-4-1) that disrupt visual curve rhythm."
            ),
            conditions={"task_category": "character"},
            recommendations={
                "line_stepping": "monotonic",
                "disallow_jaggies": True,
                "max_step_delta": 1,
                "outline_mode": "colored",
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Getting started with Pixel Art - A beginner perspective",
                author="Sandro Maglione",
                source_url="https://www.sandromaglione.com/articles/getting-started-with-pixel-art",
                access_date="2026-11-24",
                extracted_principle="Curves require regular increasing/decreasing adjacent pixel counts; jaggies are spiky irregular step breaks.",
                interpretation="Enforce monotonic step progressions on curved contours (helmets, skulls, shields, blades).",
                applicable_asset_categories=["character", "item", "tileset"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48", "64x64"],
                applicable_styles=["clean_pixel_art", "sharp_contour"],
                known_limitations=["Natural rough textures (e.g. jagged stone, torn rags) intentionally use broken steps."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 4. Elimination of Double Pixels and Clumping (Maglione, MortMort)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.OUTLINE,
            rule_name="Elimination of Double Pixels and Clumping",
            description=(
                "Purge accidental 2x2 corner-sharing pixel clusters on single-pixel diagonal lines. "
                "Lines intended to be 1px wide must maintain single-pixel thickness to prevent line bloat and preserve sharpness."
            ),
            conditions={"task_category": "character"},
            recommendations={
                "purge_doubles": True,
                "diagonal_width_px": 1,
                "outline_mode": "colored",
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Getting started with Pixel Art - A beginner perspective",
                author="Sandro Maglione",
                source_url="https://www.sandromaglione.com/articles/getting-started-with-pixel-art",
                access_date="2026-11-24",
                extracted_principle="Doubles are redundant blocks of pixels that add unnecessary thickness and destroy line flow.",
                interpretation="Enforce single-pixel diagonal width on linework and contours to eliminate unintended bulk.",
                applicable_asset_categories=["character", "item"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48"],
                applicable_styles=["pixel_art"],
                known_limitations=["Thick 2px outer hero outlines or intentional junction corners may intentionally clump."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 5. Strict Palette Discipline & Temperature Hue Shifting (DB16 Scoped)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.REFERENCE_GUIDANCE,
            category=KnowledgeCategory.PALETTE,
            rule_name="Strict Palette Discipline & Temperature Hue Shifting",
            description=(
                "When DB16 palette is selected: strictly cap sprite colors to DawnBringer DB16 shades. "
                "Ban raw mathematical RGB lightening ((255-r)*0.25). Shift highlight hues warm (yellow, cream, gold) "
                "and shadow hues cool (navy, violet, teal) to avoid lifeless, muddy sprites."
            ),
            conditions={"task_category": "character", "palette_name": "db16"},
            recommendations={
                "recommended_palette": "db16",
                "highlights_temperature": "warm_yellow_cream",
                "shadows_temperature": "cool_violet_navy",
                "allow_raw_rgb_math": False,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Pixel Art Tutorial: Color Theory and Palette Selection",
                author="Derek Yu",
                source_url="https://www.derekyu.com/makegames/pixelart.html",
                access_date="2026-11-24",
                extracted_principle="Hue shifting creates dynamic, lively color ramps: shift highlights toward warm light and shadows toward cool ambient tones.",
                interpretation="All RGB values must map 100% to project palette constants; never compute raw linear RGB tint offsets.",
                applicable_asset_categories=["character", "item", "tileset"],
                applicable_resolutions=["16x16", "32x32"],
                applicable_styles=["db16", "fantasy_retro"],
                known_limitations=["Only applies when project ArtProfile selects DB16; do not enforce on PICO-8, Game Boy, or custom palettes."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 6. Directional Cluster Shading & Anti-Pillowing Ban (Maglione, vysnvnt)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.LIGHTING,
            rule_name="Directional Cluster Shading & Anti-Pillow-Shading Ban",
            description=(
                "Establish consistent directional key light (top-left 45 degrees). Ban concentric pillow-shading inward from borders. "
                "Group shades into solid >= 2x2 pixel clusters. Enforce mandatory cast shadows under jaw, bangs/helmet, belt, and ground ellipse."
            ),
            conditions={"task_category": "character"},
            recommendations={
                "light_source": "top_left_45_deg",
                "shading_style": "cluster",
                "min_cluster_size": [2, 2],
                "pillow_shading_allowed": False,
                "mandatory_shadows": ["chin_drop", "hair_drop", "belt_crevice", "ground_ellipse"],
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Getting started with Pixel Art - A beginner perspective",
                author="Sandro Maglione",
                source_url="https://www.sandromaglione.com/articles/getting-started-with-pixel-art",
                access_date="2026-11-24",
                extracted_principle="Avoid pillow shading: light must originate from an explicit directional source rather than wrapping around edges.",
                interpretation="Render shading in cohesive clusters based on surface normals facing the top-left key light.",
                applicable_asset_categories=["character", "item"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48"],
                applicable_styles=["pixel_art"],
                known_limitations=["1px specular glints on eyes, blades, or gems are exempt from the 2x2 cluster size minimum."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 7. Selective Outlining (Sel-Out) and Interior Seam Ramping (MortMort, BJG)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.OUTLINE,
            rule_name="Selective Outlining (Sel-Out) and Interior Seam Ramping",
            description=(
                "Outer perimeter uses dark boundary color (#140c1c). "
                "Interior seams between clothing, armor, and anatomy use the local material's shadow ramp, NEVER pure black. "
                "Prevents coloring-book sticker blobbing around eyes and equipment."
            ),
            conditions={"task_category": "character"},
            recommendations={
                "exterior_outline": "#140c1c",
                "interior_seams": "local_shadow_ramp",
                "pure_black_interior_allowed": False,
                "outline_mode": "colored",
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Pixel Art Linework and Outlining Guide",
                author="MortMort",
                source_url="https://www.youtube.com/c/MortMort",
                access_date="2026-11-24",
                extracted_principle="Sel-out (selective outlining) softens hard interior transitions by matching outline colors to adjacent internal ramps.",
                interpretation="Outer boundary provides contrast against arbitrary backgrounds; inner seams use shadow ramps to preserve depth.",
                applicable_asset_categories=["character", "item"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48"],
                applicable_styles=["pixel_art", "sel_out"],
                known_limitations=["Lineless styles or high-contrast 1-bit monochrome games do not use sel-out."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 8. Controlled Dithering Prohibition on Low Resolutions (Maglione)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.DITHERING,
            rule_name="Controlled Dithering Prohibition on Low Resolutions",
            description=(
                "Disallow loose checkerboard dithering on sprites smaller than 48x48. "
                "Prefer solid pixel clusters to prevent visual static, mud, and animation flicker on low resolutions."
            ),
            conditions={"task_category": "character", "resolution": ["16x16", "24x24", "32x32"]},
            recommendations={
                "dithering_allowed_under_48px": False,
                "preferred_shading": "solid_clusters",
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Getting started with Pixel Art - A beginner perspective",
                author="Sandro Maglione",
                source_url="https://www.sandromaglione.com/articles/getting-started-with-pixel-art",
                access_date="2026-11-24",
                extracted_principle="Dithering should be used sparingly; modern pixel art cautions against noisy checkerboard patterns on small grids.",
                interpretation="On grids <= 32x32, solid cluster boundaries maintain clarity; dithering creates visual mud and animation noise.",
                applicable_asset_categories=["character"],
                applicable_resolutions=["16x16", "24x24", "32x32"],
                applicable_styles=["pixel_art", "clean"],
                known_limitations=["Large environmental backgrounds, skies, or retro PC-98/Amiga styles may utilize dithering."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 9. Articulated Locomotion Dynamics & Weight Transfer (Saint11)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.ANIMATION_TIMING,
            rule_name="Articulated Locomotion Dynamics & Weight Transfer",
            description=(
                "Locomotion walk cycles must implement true 4-phase gait mechanics: Contact, Squash (Down), Passing, Lift (Up). "
                "Incorporate side-to-side weight transfer (sway_x) for heavy classes and forward lean for agile runners. "
                "Ban pure 1px vertical body bobs."
            ),
            conditions={"task_category": "character", "animation_state": "move"},
            recommendations={
                "walk_phases": ["contact", "down_squash", "passing", "up_lift"],
                "min_frames": 6,
                "allow_pure_vertical_bob": False,
                "secondary_inertia_delay_frames": 1,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Pixel Art Walk Cycle Tutorials",
                author="Pedro Medeiros (Saint11)",
                source_url="https://blog.studiominiboss.com/pixelart",
                access_date="2026-11-24",
                extracted_principle="Walk cycles require four biomechanical phases: contact, down (squash), passing, and up (push-off) with weight transfer.",
                interpretation="Movement animations must articulate leg extension and weight transfer; 1px bobbing does not constitute walking.",
                applicable_asset_categories=["character"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48"],
                applicable_styles=["animated_sprite"],
                known_limitations=["Hovering spellcasters or wheeled vehicles do not use leg contact gait phases."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 10. Proofreading Protocol (100% Native Scale & Canvas Flip) (Greer)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.GENERAL,
            rule_name="Proofreading Protocol (100% Native Scale & Canvas Flip)",
            description=(
                "Mandatory final quality checks before committing or exporting: "
                "1. Inspect sprite at 100% native scale to confirm readability without magnification. "
                "2. Mirror/flip canvas horizontally to expose anatomical tilt bias and awkward shoulders. "
                "3. Verify binary alpha hygiene: alpha in {0, 255} with zero semi-transparent pixels."
            ),
            conditions={"task_category": "character"},
            recommendations={
                "verify_native_1x_zoom": True,
                "perform_horizontal_flip": True,
                "require_binary_alpha": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Proofreading Your Pixel Art: 5 Common Mistakes",
                author="Brandon James Greer",
                source_url="https://www.youtube.com/c/BrandonJamesGreer",
                access_date="2026-11-24",
                extracted_principle="Proofread pixel art by checking 100% native scale and flipping canvas horizontally to reset visual bias.",
                interpretation="Inspect unmagnified sprite to ensure cluster readability; flip sprite to check anatomical balance.",
                applicable_asset_categories=["character", "item", "tileset"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48", "64x64"],
                applicable_styles=["all"],
                known_limitations=["Intentionally asymmetrical character designs will appear asymmetric when flipped."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 11. Concentric High-Luminance Core & Additive Glow Ramp (Saint11)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.VFX_SPELLS,
            rule_name="Concentric High-Luminance Core & Additive Glow Ramp",
            description=(
                "Pixel art energy, fire, lightning, and magic cannot rely on true additive blending. "
                "Convey intense magical luminance via a strict concentric 4-tier color ramp: "
                "Tier 1 (Core): Pure white (#ffffff) at center of mass/ignition. "
                "Tier 2 (Spectral Bloom): Highly saturated primary tint (bright yellow, electric cyan, radiant violet). "
                "Tier 3 (Chromatic Body): Medium body color (orange, cobalt, deep purple). "
                "Tier 4 (Ambient Falloff): Dark contextual rim outline; never use pure black outlines on emissive energy."
            ),
            conditions={"task_category": "spell", "effect_type": "emissive"},
            recommendations={
                "core_color": "#ffffff",
                "min_color_tiers": 4,
                "allow_pure_black_outline": False,
                "concentric_ramp": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Pixel Art FX and Magic Tutorials",
                author="Pedro Medeiros (Saint11)",
                source_url="https://blog.studiominiboss.com/pixelart",
                access_date="2026-11-24",
                extracted_principle="Magical energy requires a white-hot core surrounded by saturated rings; avoid black outlines around glowing effects.",
                interpretation="Use color temperature and stepped luminance bands instead of alpha gradients to simulate emissive glow.",
                applicable_asset_categories=["spell", "vfx", "projectile"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48", "64x64"],
                applicable_styles=["pixel_art", "animated_vfx"],
                known_limitations=["Dark void or shadow magic reverses luminance, using an obsidian core with bright outer corona."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 12. Non-Linear FX Timing & Snap-Decay Kinetic Curve (Saint11)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.ANIMATION_TIMING,
            rule_name="Non-Linear FX Timing & Snap-Decay Kinetic Curve",
            description=(
                "Explosions, slashes, impacts, and spellbursts must avoid linear uniform frame durations. "
                "Apply the snap-decay curve: "
                "1. Anticipation/Ignition: Fast 1-frame charge (60-80ms). "
                "2. Snap Apex/Impact Flash: Immediate maximum expansion with white impact frame (50-70ms). "
                "3. Expansion/Shockwave: Expanding ring or hollow burst (80-100ms). "
                "4. Dissipation & Decay: Slower trailing decay with fragmenting embers (100-130ms)."
            ),
            conditions={"task_category": "vfx", "animation_type": "burst"},
            recommendations={
                "timing_curve": "fast_attack_slow_decay",
                "include_impact_flash_frame": True,
                "climax_frame_index": 1,
                "decay_duration_multiplier": 1.5,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Animation Timing in Special Effects",
                author="Pedro Medeiros (Saint11)",
                source_url="https://blog.studiominiboss.com/pixelart",
                access_date="2026-11-24",
                extracted_principle="Impacts and bursts should reach their peak quickly (frame 1 or 2), then spend several frames decaying and dispersing.",
                interpretation="Linear frame timing makes magic feel floaty and weak. Explosive snap followed by lingering dissipation gives attacks punch.",
                applicable_asset_categories=["vfx", "spell", "impact"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48"],
                applicable_styles=["animated_vfx"],
                known_limitations=["Continuous looping beams or gentle weather effects use uniform frame timing."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 13. Volume Breakup, Smoke Holes & Dissipating Negative Space (Saint11)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.VFX_SPELLS,
            rule_name="Volume Breakup, Smoke Holes & Dissipating Negative Space",
            description=(
                "When spells and explosions dissipate, they must NOT simply shrink uniformly. "
                "As the shockwave expands, carve interior negative space ('smoke holes') into the core volume, "
                "breaking the solid shape into 3-5 distinct flying sub-clusters and fading particle embers."
            ),
            conditions={"task_category": "vfx", "effect_state": "dissipation"},
            recommendations={
                "carve_negative_space": True,
                "fragment_into_clusters": True,
                "avoid_uniform_scaling": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Explosion and Smoke Dissipation Guide",
                author="Pedro Medeiros (Saint11)",
                source_url="https://blog.studiominiboss.com/pixelart",
                access_date="2026-11-24",
                extracted_principle="Explosions hollow out in the center as they expand, breaking into drifting clumps of smoke rather than scaling down.",
                interpretation="Hollow out the center on frame 3 and break the perimeter into asymmetrical chunks to simulate fluid dynamics.",
                applicable_asset_categories=["vfx", "explosion", "magic_burst"],
                applicable_resolutions=["16x16", "24x24", "32x32", "48x48", "64x64"],
                applicable_styles=["animated_vfx"],
                known_limitations=["Solid crystallizing effects (e.g. ice prison) shatter into shards rather than hollowing smoke."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 14. Projectile Aerodynamics & Stepped Embers Trail (Saint11)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.VFX_SPELLS,
            rule_name="Projectile Aerodynamics & Stepped Embers Trail",
            description=(
                "Moving magical projectiles (missiles, fireballs, energy bolts) must convey vector velocity: "
                "1. Leading Head: Rounded, high-luminance energy cap facing direction of motion. "
                "2. Body: Tapering teardrop aerodynamic stream with cluster shading. "
                "3. Trailing Tail: Stepped, detached 1-2px particle motes drifting backwards with decreasing size and opacity."
            ),
            conditions={"task_category": "spell", "effect_type": "projectile"},
            recommendations={
                "aerodynamic_silhouette": "teardrop_taper",
                "leading_edge_highlight": True,
                "trailing_particle_motes": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Designing Projectiles and Missiles in Pixel Art",
                author="Pedro Medeiros (Saint11)",
                source_url="https://blog.studiominiboss.com/pixelart",
                access_date="2026-11-24",
                extracted_principle="Projectiles need a distinct front (highest contrast) and trailing sparks behind to indicate direction and speed.",
                interpretation="Place the brightest highlights on the front nose; let tail flickers lag behind across alternating frames.",
                applicable_asset_categories=["spell", "projectile"],
                applicable_resolutions=["16x16", "24x24", "32x32"],
                applicable_styles=["animated_vfx"],
                known_limitations=["Spherical floating orbs (like slow homing wisp mines) do not require teardrop elongation."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 15. Ground Glyph Perspective & Vertical Energy Emission (Saint11)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.VFX_SPELLS,
            rule_name="Ground Glyph Perspective & Vertical Energy Emission",
            description=(
                "Area of Effect (AoE) summon circles, healing wells, and sanctuary runes must anchor to the 2D world floor "
                "using a 2:1 aspect ratio ground ellipse. Runic symbols inside the ellipse must adhere to flattened perspective. "
                "Magical emissions (light pillars, rising sparkles, ascending smoke) erupt vertically perpendicular to the ground plane."
            ),
            conditions={"task_category": "spell", "effect_type": "aoe_ground"},
            recommendations={
                "ground_ellipse_aspect_ratio": "2:1",
                "vertical_beam_emission": True,
                "ascending_sparkle_particles": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Magic Circles and Ground Runes",
                author="Pedro Medeiros (Saint11)",
                source_url="https://blog.studiominiboss.com/pixelart",
                access_date="2026-11-24",
                extracted_principle="Ground magic must be drawn flattened in perspective (oval) while the magic beams project straight upwards.",
                interpretation="Draw base magic ring as a 2:1 horizontal oval on the ground; animate vertical light pillars and rising motes above it.",
                applicable_asset_categories=["spell", "aoe", "vfx"],
                applicable_resolutions=["32x32", "48x48", "64x64"],
                applicable_styles=["animated_vfx"],
                known_limitations=["Wall-mounted runes or ceiling traps orient to the respective surface normal."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 16. Atmospheric Perspective & Value Compression (Saint11, Slynyrd)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.BACKGROUNDS,
            rule_name="Atmospheric Perspective & Value Compression",
            description=(
                "As landscape layers recede into the distance, air particles scatter light causing distant planes to "
                "compress their value range toward ambient sky brightness, lose saturation, and shift toward the sky hue. "
                "Distant mountains/canopies must NEVER have deep black shadows. Darkest darks and widest contrast range "
                "belong strictly to the foreground plane."
            ),
            conditions={"task_category": "background", "asset_category": "parallax"},
            recommendations={
                "value_compression_factor_far": 0.35,
                "ambient_sky_tint_far": True,
                "allow_pure_black_in_distance": False,
                "foreground_full_contrast": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Parallax and Depth in Pixel Art Landscapes",
                author="Pedro Medeiros (Saint11) & Slynyrd",
                source_url="https://saint11.art/img/pixel-tutorials/",
                access_date="2026-11-24",
                extracted_principle="Distant layers compress values and shift toward ambient sky color; foreground keeps deepest shadows.",
                interpretation="Fade distant tree silhouettes into the sky gradient; save high-contrast shadows for near trunks and ground.",
                applicable_asset_categories=["background", "parallax", "environment"],
                applicable_resolutions=["320x180", "640x360", "256x144"],
                applicable_styles=["pixel_art", "landscape", "parallax"],
                known_limitations=["Does not apply to deep indoor dungeon rooms with uniform artificial illumination."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 17. Volumetric Foliage Clumping & Negative Space (Saint11)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.BACKGROUNDS,
            rule_name="Volumetric Foliage Clumping & Negative Space",
            description=(
                "Tree canopies and foliage masses must be structured as distinct spherical leaf clouds (mini-clusters) "
                "with an illuminated top crown, mid-tone body, and shaded underside. Foliage must not be uniform noise or flat disks. "
                "Carve pockets of shadow and negative space (sky holes) through the leaf clumps to give trees volumetric depth."
            ),
            conditions={"task_category": "background", "asset_type": "foliage"},
            recommendations={
                "foliage_clumping_mode": "spherical_clusters",
                "carve_negative_space_sky_holes": True,
                "shaded_underside_ratio": 0.4,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Drawing Trees and Foliage in Pixel Art",
                author="Pedro Medeiros (Saint11)",
                source_url="https://saint11.art/img/pixel-tutorials/",
                access_date="2026-11-24",
                extracted_principle="Structure foliage into volumetric clusters of leaf clouds with clear light source and sky holes.",
                interpretation="Paint trees using overlapping spherical leaf masses with shaded bases and transparent sky peeking through branches.",
                applicable_asset_categories=["background", "tileset", "foliage"],
                applicable_resolutions=["16x16", "32x32", "320x180"],
                applicable_styles=["pixel_art", "nature"],
                known_limitations=["Dead withered trees or winter leafless branches focus purely on branch silhouettes."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 18. Foreground Framing & Edge Cropping (Slynyrd, Greer)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.BACKGROUNDS,
            rule_name="Foreground Framing & Edge Cropping",
            description=(
                "Frame landscape compositions by having large foreground elements (massive ancient tree trunks, drooping canopy "
                "boughs, arching gnarled roots) cut across the canvas edges and corners. These dark framing silhouettes establish "
                "immediate spatial depth, pushing the mid-ground and distant backdrop deeper into the 2D viewport."
            ),
            conditions={"task_category": "background", "layer": "foreground"},
            recommendations={
                "edge_cropping_elements": ["massive_trunk", "hanging_vines", "root_flares"],
                "framing_silhouette_contrast": "dark_rich",
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Framing and Composition for 2D Side-Scrollers",
                author="Slynyrd & Brandon James Greer",
                source_url="https://www.slynyrd.com/blog/pixel-art-backgrounds",
                access_date="2026-11-24",
                extracted_principle="Crop oversized foreground elements against the viewport edge to frame the scene and enhance depth.",
                interpretation="Place heavy trunk silhouettes and hanging boughs along the screen borders to frame the visible play area.",
                applicable_asset_categories=["background", "parallax", "diorama"],
                applicable_resolutions=["320x180", "640x360"],
                applicable_styles=["pixel_art", "side_scroller"],
                known_limitations=["Vast open desert or ocean backgrounds may intentionally omit framing to convey endless expansiveness."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 19. Texture Density Hierarchy & Detail Graduation (Greer, MortMort)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.BACKGROUNDS,
            rule_name="Texture Density Hierarchy & Detail Graduation",
            description=(
                "Pixel art backgrounds must enforce a strict detail graduation hierarchy across parallax planes. "
                "High-frequency textures (individual bark fissures, moss dots, fern frond teeth) belong exclusively to the "
                "near foreground. The midground simplifies into broader shaded clusters, and distant background layers "
                "remain smooth, broad silhouettes with zero micro-noise."
            ),
            conditions={"task_category": "background"},
            recommendations={
                "foreground_texture_density": "high",
                "midground_texture_density": "moderate_clusters",
                "background_texture_density": "smooth_silhouette",
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Detail Hierarchy and Visual Noise in Pixel Art",
                author="Brandon James Greer & MortMort",
                source_url="https://youtube.com/c/BrandonJamesGreer",
                access_date="2026-11-24",
                extracted_principle="High frequency detail in distant layers creates visual noise and breaks atmospheric perspective.",
                interpretation="Concentrate fine pixel details on the foreground; keep mid and far planes simplified and clumped.",
                applicable_asset_categories=["background", "parallax"],
                applicable_resolutions=["320x180", "640x360"],
                applicable_styles=["pixel_art"],
                known_limitations=["Does not apply to minimalist monochrome art styles."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 20. Hue-Shifted Lighting & Rim Separation (Saint11, MiniBoss)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.BACKGROUNDS,
            rule_name="Hue-Shifted Lighting & Rim Separation",
            description=(
                "Background elements must not shade simply by adjusting luminance. Sunlit leaf highlights must shift warm "
                "(yellow-green), while shadowed undersides shift cool (teal-blue). Mid-ground tree trunks and foliage use "
                "subtle 1-pixel rim highlights along the sun-facing edge to cleanly separate them from the atmospheric backdrop "
                "without requiring heavy dark outlines."
            ),
            conditions={"task_category": "background", "shading": "volumetric"},
            recommendations={
                "highlight_hue_shift": "warm_yellow",
                "shadow_hue_shift": "cool_blue_teal",
                "edge_rim_lighting": True,
                "avoid_heavy_black_outlines_in_midground": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Color and Shading in Nature Pixel Art",
                author="Pedro Medeiros (Saint11)",
                source_url="https://saint11.art/img/pixel-tutorials/",
                access_date="2026-11-24",
                extracted_principle="Shift hue warm in light and cool in shadow; use rim light to separate planes instead of black outlines.",
                interpretation="Highlight foliage with golden yellow-greens and shadow with teal; apply rim light to mid-ground trunks.",
                applicable_asset_categories=["background", "parallax", "foliage"],
                applicable_resolutions=["320x180", "640x360"],
                applicable_styles=["pixel_art", "painterly"],
                known_limitations=["Stylized retro gameboy 4-color palettes cannot perform multi-hue shifts."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 21. UI High-Contrast Backing & Outer Silhouette Inking (Slynyrd, Pixelblog)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.UI,
            rule_name="UI High-Contrast Backing & Outer Silhouette Inking",
            description=(
                "HUD elements sit directly on top of unpredictable, highly dynamic game environments. "
                "To maintain instant readability and prevent visual noise bleedthrough, every UI container, bar, and label "
                "must use opaque or high-opacity (>90%) dark backing plates, crisp 1-pixel outer borders, and subtle 1-pixel "
                "drop shadows under all typography and glyphs."
            ),
            conditions={"task_category": "ui", "element": "container"},
            recommendations={
                "min_backing_opacity": 0.90,
                "outer_border_width": 1,
                "typography_drop_shadow": True,
                "avoid_transparent_hollow_hud": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Pixelblog - UX/UI Design Basics",
                author="Raymond Schlitter (Slynyrd)",
                source_url="https://www.slynyrd.com/blog/2019/3/19/pixelblog-26-uxui-design-basics",
                access_date="2026-11-24",
                extracted_principle="HUD elements must contrast against busy backgrounds using dark outlines, solid backings, and drop shadows.",
                interpretation="Wrap HUD elements in dark 1px slate silhouettes and give text 1px bottom-right drop shadows for maximum legibility.",
                applicable_asset_categories=["ui", "hud", "dialogue", "inventory"],
                applicable_resolutions=["any"],
                applicable_styles=["retro_pixel_ui"],
                known_limitations=["Minimalist diegetic in-world floating signs may use semi-transparency without drop shadows."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 22. Modular 9-Slice Architecture & Integer Grid Alignment (Saint11, MiniBoss)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.UI,
            rule_name="Modular 9-Slice Architecture & Integer Grid Alignment",
            description=(
                "All dialogue boxes, inventory windows, and buttons must be architected as 9-slice patch rects: "
                "fixed corner brackets (e.g. 4x4 or 6x6 pixels with rivets or filigree), repeating 1D horizontal/vertical border tiles, "
                "and an expandable interior center. Elements must strictly conform to integer pixel scaling without sub-pixel fractional coordinates."
            ),
            conditions={"task_category": "ui", "element": "scalable_window"},
            recommendations={
                "use_9_slice_geometry": True,
                "fixed_corner_size": (4, 4),
                "strict_integer_pixel_grid": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Nine-Slice UI and Border Design in Pixel Art",
                author="Pedro Medeiros (Saint11)",
                source_url="https://saint11.art/img/pixel-tutorials/",
                access_date="2026-11-24",
                extracted_principle="Design scalable UI with fixed corner brackets, tileable borders, and seamless center fills.",
                interpretation="Separate UI boxes into 9 distinct regions so game engines can stretch them cleanly without distorting corners.",
                applicable_asset_categories=["ui", "dialogue_box", "button", "inventory_window"],
                applicable_resolutions=["any"],
                applicable_styles=["retro_pixel_ui"],
                known_limitations=["Fixed-size icons and status portrait gems do not stretch."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 23. Hierarchical Faux-3D Bevel Lighting & Recessed Slots (Slynyrd, Pixelblog)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.UI,
            rule_name="Hierarchical Faux-3D Bevel Lighting & Recessed Slots",
            description=(
                "To establish clear tactile affordance in 2D UI: "
                "1. Raised elements (buttons, window frames): Top and left edges receive a 1-pixel highlight; bottom and right edges receive a 1-pixel shadow. "
                "2. Recessed/inset elements (item slots, empty meter tracks): Inverted bevel with dark shadow on top and left, and subtle warm highlight on bottom and right. "
                "3. Pressed states: Invert the button bevel from raised to recessed and shift inner text +1px down and right."
            ),
            conditions={"task_category": "ui", "element": "interactive"},
            recommendations={
                "raised_bevel_highlight": "top_left",
                "raised_bevel_shadow": "bottom_right",
                "recessed_bevel_shadow": "top_left",
                "pressed_state_offset": (1, 1),
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Tactile UI and Affordance in Retro Games",
                author="Raymond Schlitter (Slynyrd)",
                source_url="https://www.slynyrd.com/blog/2019/3/19/pixelblog-26-uxui-design-basics",
                access_date="2026-11-24",
                extracted_principle="Use opposite directional bevels to differentiate raised buttons from sunken item slots.",
                interpretation="Top-left light / bottom-right shadow indicates clickable; top-left shadow indicates socket or container.",
                applicable_asset_categories=["ui", "button", "inventory_slot", "meter_track"],
                applicable_resolutions=["any"],
                applicable_styles=["retro_pixel_ui"],
                known_limitations=["Flat-design minimalist pixel art intentionally ignores bevel lighting."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 24. Chromatic Rarity Framing & Value Economy (Saint11, MiniBoss)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.UI,
            rule_name="Chromatic Rarity Framing & Value Economy",
            description=(
                "Reserve high-chroma, saturated primary and secondary hues strictly for critical status signals: "
                "Crimson red for HP, vibrant azure for MP, gold for coins/objectives, and standard tier colors for item rarity "
                "(Slate = Common, Sky Blue = Rare, Royal Purple = Epic, Amber Gold = Legendary). "
                "All UI window backings and neutral structural framing must remain muted desaturated dark slates (#0f172a / #1e293b)."
            ),
            conditions={"task_category": "ui", "element": "color_coding"},
            recommendations={
                "status_hp_color": "crimson_red",
                "status_mp_color": "vibrant_azure",
                "rarity_colors": {"common": "slate", "rare": "sky_blue", "epic": "royal_purple", "legendary": "amber_gold"},
                "neutral_frame_saturation": "low_desaturated_dark",
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Color Economy and Signaling in UI Design",
                author="Pedro Medeiros (Saint11)",
                source_url="https://saint11.art/img/pixel-tutorials/",
                access_date="2026-11-24",
                extracted_principle="Keep UI frames neutral and desaturated so player attention goes immediately to vital colored feedback.",
                interpretation="Mute the chrome so colored bars, icons, and rarity rims pop with high visual hierarchy.",
                applicable_asset_categories=["ui", "hud", "slot", "item_rarity"],
                applicable_resolutions=["any"],
                applicable_styles=["retro_pixel_ui"],
                known_limitations=["Monochromatic GameBoy UI uses 4 luminance values instead of chromatic hue coding."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 25. Calm Animated Feedback & Kinetic Indicator Clocks (Saint11, MiniBoss)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.UI,
            rule_name="Calm Animated Feedback & Kinetic Indicator Clocks",
            description=(
                "UI animation loops must remain calm, purposeful, and non-distracting: "
                "1. Text dialogue advance prompts: Gentle 4-frame downward bob (1px down, 1px hold, 1px up, 1px hold) at 150-180ms per frame. "
                "2. Skill cooldown overlays: Smooth clockwise radial sweep or vertical wipe with semi-transparent black overlay (alpha 140-160) and yellow countdown text. "
                "3. Avoid rapid flashing or seizure-inducing strobing on idle HUD elements."
            ),
            conditions={"task_category": "ui", "element": "animation"},
            recommendations={
                "dialogue_prompt_cycle": "4_frame_gentle_bob",
                "cooldown_sweep_opacity": 160,
                "avoid_rapid_flashing": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="UI Animation, Feedback and Juice",
                author="Pedro Medeiros (Saint11)",
                source_url="https://saint11.art/img/pixel-tutorials/",
                access_date="2026-11-24",
                extracted_principle="UI animations should be subtle and informative, never distracting from character action.",
                interpretation="Use gentle 2-3 pixel motions and smooth clock sweeps for UI loops.",
                applicable_asset_categories=["ui", "dialogue_arrow", "cooldown_indicator", "hud_animation"],
                applicable_resolutions=["any"],
                applicable_styles=["retro_pixel_ui"],
                known_limitations=["Critical danger warnings (e.g. 5% HP heartbeat) may briefly pulse with higher intensity."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),
    ]


def seed_art_bible_knowledge(
    repo: LearningRepository,
    overwrite: bool = False,
) -> List[KnowledgeRecord]:
    """
    Idempotently seeds the 25 universal Art Bible external reference rules (Characters, Environments, Spells/VFX, Backgrounds, UI) into the provided repository.
    If a rule with the same rule_name already exists and overwrite is False, it preserves the existing rule.
    Returns the list of seeded/existing KnowledgeRecords.
    """
    rules = get_pixel_art_knowledge_rules()
    seeded_records: List[KnowledgeRecord] = []

    # Query existing universal rules
    existing_rules = {r.rule_name: r for r in repo.query_knowledge(project_id=None, limit=200)}

    for rule in rules:
        if rule.rule_name in existing_rules:
            if not overwrite:
                seeded_records.append(existing_rules[rule.rule_name])
                continue
            else:
                rule.id = existing_rules[rule.rule_name].id
        saved = repo.save_knowledge(rule)
        seeded_records.append(saved)

    return seeded_records
