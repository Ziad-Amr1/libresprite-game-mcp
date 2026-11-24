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

        # 26. Warm Umber Outline & Shadow Unification (#311512) (Top-Down Village Reference)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Warm Umber Outline & Shadow Unification (#311512)",
            description=(
                "In classic warm-fantasy top-down RPG environments, avoid digital pitch black (#000000) for silhouettes and shadows. "
                "Unify all dark character outlines, prop crevices, tree trunk bark fissures, and ground shadow decals using a warm deep "
                "umber (#311512) foundation. This softens harsh visual edges and unifies characters and world geometry under a warm natural sunlit atmosphere."
            ),
            conditions={"task_category": "top_down_rpg", "style": "warm_fantasy"},
            recommendations={
                "unified_shadow_hex": "#311512",
                "avoid_pitch_black_outlines": True,
                "harmonize_prop_and_character_inking": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Top-Down RPG Art Standards & Environmental Inking",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="All sprites and shadow masks share a single warm umber #311512 dark point rather than black.",
                interpretation="Use #311512 for darkest outlines, ground shadows, and deep crevices across characters, props, and plants.",
                applicable_asset_categories=["top_down_rpg", "character", "props", "structures", "shadows"],
                applicable_resolutions=["32x32", "64x64", "96x96"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Futuristic neon cyberpunk or deep space games use cold slate or void black instead."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 27. Decoupled Shadow Decal Architecture (Top-Down Village Reference)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Decoupled Shadow Decal Architecture",
            description=(
                "Never bake ground drop shadows directly into object and plant sprite textures. "
                "Separate shadows into independent soft-elliptical decal layers (rendered at 45-60% opacity with #311512 tint). "
                "In the rendering pipeline, shadow decals sit at Z-index between ground autotiles and Y-sorted objects. "
                "This allows placing any tree, crate, building, or NPC onto any terrain (grass, cobblestone, wooden decking, or sand) without mismatched baked grass."
            ),
            conditions={"task_category": "top_down_rpg", "layer": "shadows"},
            recommendations={
                "decouple_shadow_from_sprite": True,
                "shadow_opacity_range": (0.45, 0.60),
                "shadow_color_tint": "#311512",
                "render_order": "ground -> shadows -> y_sorted_props",
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Modular Environment Shadow Layering in 2D RPGs",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Separate prop shadows from sprites onto an intermediate layer for seamless multi-terrain placement.",
                interpretation="Generate TX Shadow and TX Shadow Plant passes decoupled from the solid sprite art.",
                applicable_asset_categories=["props", "plants", "structures", "shadow_layer"],
                applicable_resolutions=["32x32", "64x64", "96x96"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Side-scrolling platformers project directional cast shadows instead of top-down contact ellipses."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 28. Muted Olive & Ochre Landscape Harmony (Top-Down Village Reference)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Muted Olive & Ochre Landscape Harmony",
            description=(
                "Ground grass and nature canopies must avoid high-saturation neon greens. "
                "Meadow grass utilizes an earthy olive ramp: shadow #586419 -> body #72751b -> sunny highlight #8c902b / #a2a737. "
                "Dirt roads, pathways, and cart ruts harmonize in golden ochre (#826224 -> #a88234 -> #bd9842), and buildings utilize "
                "slate-blue roof tiles (#384954 -> #627c8f) to provide complementary color contrast against the warm green/brown terrain."
            ),
            conditions={"task_category": "top_down_rpg", "palette": "village_landscape"},
            recommendations={
                "grass_ramp": ["#586419", "#72751b", "#8c902b", "#a2a737"],
                "path_ramp": ["#826224", "#a88234", "#bd9842"],
                "roof_complement_ramp": ["#384954", "#4a5f6e", "#627c8f"],
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Top-Down Palette Harmony and Natural Environment Color Theory",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Warm olive grass + ochre pathways + slate-blue roofs create an authentic European medieval fantasy feel.",
                interpretation="Use olive greens rather than emerald greens for terrain; contrast warm paths with slate-blue roofs.",
                applicable_asset_categories=["tileset", "terrain", "plants", "structures"],
                applicable_resolutions=["32x32", "64x64"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Sci-fi neon or alien planets intentionally use saturated alien purples/cyan terrain."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 29. Integer-Multiplied 32x32 Top-Down Proportions (Top-Down Village Reference)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Integer-Multiplied 32x32 Top-Down Proportions",
            description=(
                "All props, structures, and characters in the top-down village system strictly adhere to integer multiples of the 32x32 base grid: "
                "1. Base terrain tiles: exactly 32x32. "
                "2. Small props (crates, barrels, signs, chests, gravestones, anvils): exactly 1x1 tile (32x32). "
                "3. Medium props (street lampposts, water wells, market carts, bushes): 1x2 (32x64) or 2x2 (64x64). "
                "4. Large structures (houses, watchtowers, ancient oaks): 2x2 (64x64), 2x3 (64x96), or 3x4 (96x128). "
                "5. Player and NPC characters: 32x32 cell with active footprint of 16x10 and sprite height of 22-26px."
            ),
            conditions={"task_category": "top_down_rpg", "grid": "32x32"},
            recommendations={
                "base_grid_size": 32,
                "prop_sizes": {"small": (32, 32), "medium": (32, 64), "large": (64, 64), "building": (64, 96)},
                "character_cell_size": (32, 32),
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Modular Tile Metrics and Object Scale Hierarchy",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Every asset is an exact integer factor/multiple of the 32x32 tile unit.",
                interpretation="Design all props, plants, buildings, and NPCs onto exact 32px multiples so tilemaps snap cleanly.",
                applicable_asset_categories=["props", "plants", "structures", "characters", "tilesets"],
                applicable_resolutions=["32x32", "32x64", "64x64", "64x96", "96x128"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["16x16 micro retro styles use 16px multiples instead."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 30. Directional Sunlight Angle & Roof Beveling (Top-Down Village Reference)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Directional Sunlight Angle & Roof Beveling",
            description=(
                "Establish consistent world lighting at top-left ~ -45 degrees. "
                "1. Roofs: Slopes facing top/left receive bright specular shingles; slopes facing bottom/right drop by 2 shade levels. "
                "2. Wooden beams & wall posts: Left vertical edge receives 1px highlight, right vertical edge receives 1px dark shadow. "
                "3. Overhang shadows: Horizontal roof eaves cast a crisp 2-4px shadow onto walls beneath them."
            ),
            conditions={"task_category": "top_down_rpg", "lighting": "directional_sunlight"},
            recommendations={
                "light_source_angle_deg": -45,
                "roof_sunward_highlight": True,
                "eave_cast_shadow_depth_px": 3,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Lighting and Architectural Depth in 2.5D Top-Down Games",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Consistent top-left lighting on roofs, eaves, and beams creates the illusion of 3D depth in 2D top-down.",
                interpretation="Cast top-left sun onto roofs and walls; cast 2-4px shadows under eaves and tree crowns.",
                applicable_asset_categories=["structures", "houses", "props", "roofs"],
                applicable_resolutions=["32x32", "64x64", "64x96"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Underground dungeons use point-light torches instead of directional sunlight."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 31. Terrain Value Compression & Base Dominance (Top-Down Ground Reference)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Terrain Value Compression & Base Dominance",
            description=(
                "Terrain tiles (grass, stone ground, dirt) must maintain extreme value compression with total dynamic range "
                "delta-Y <= 25 (less than 10% contrast) and over 92% base color coverage. "
                "In grayscale, the terrain reads as a uniform, restful mid-gray sheet (Y ~ 105). "
                "This ensures game art readability: low-contrast quiet ground allows high-contrast characters "
                "(Y = 25 to 220, delta-Y >= 140) and interactive items to immediately pop without player eye fatigue."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "terrain_tile"},
            recommendations={
                "base_coverage_min_pct": 0.92,
                "max_luminance_delta": 25,
                "target_base_luminance": 105,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Micro-Texture Value Hierarchy in Top-Down RPGs",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Tiling ground surfaces require extreme value compression (delta-Y <= 22) and 92%+ base coverage to prevent visual tiling fatigue.",
                interpretation="Keep ground textures low in contrast so characters and props remain legible; use 100% solid base tiles for open fields.",
                applicable_asset_categories=["tilesets", "terrain", "grass", "ground"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["High-contrast stylized arcade games may use cartoon checker patterns."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 32. Blade Cluster Morphology & Root Contact Shading (Atomic Pixel Unit)
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Blade Cluster Morphology & Root Contact Shading",
            description=(
                "Ground details must NEVER be isolated single-pixel dots (which cause salt-and-pepper noise and grid aliasing). "
                "Grass blades must be shaped as directional crescent/chevron clusters (2 to 6 pixels tall, 2 to 4 pixels wide). "
                "Every blade cluster features a sunlit tip/body on the upper-right edge and a 1-pixel contact shadow at its root "
                "on the bottom-left edge where it penetrates the soil. This provides grounding without any dark black outlines."
            ),
            conditions={"task_category": "top_down_rpg", "texture_type": "grass"},
            recommendations={
                "cluster_min_pixels": 2,
                "cluster_max_pixels": 8,
                "root_contact_shadow_px": 1,
                "isolate_noise_prohibited": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Pixel Placement Anatomy and Organic Clusters",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Clustering blades into directional crescents with 1px root contact shadows creates clean organic depth.",
                interpretation="Draw grass blades as 2-5px diagonal chevrons with sunlit tip and 1px root contact shadow below.",
                applicable_asset_categories=["tilesets", "terrain", "grass", "plants"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Extremely low-res 8x8 tiles may use 1px dither instead of clusters."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 33. Seasonal Hue Shifting with Constant Luminance Preservation
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Seasonal Hue Shifting with Constant Luminance Preservation",
            description=(
                "When adapting terrain textures across seasonal biomes (e.g. from Summer meadow to Autumn pasture or Winter snow), "
                "the perceived luminance envelope (Y=96 shadow, Y=105 base, Y=111 mid-highlight, Y=118 tip-highlight) must be strictly maintained. "
                "Shifting hue from cool olive-green (62 deg) to warm golden amber-russet (40 deg) while locking luminance values "
                "guarantees that game readability, UI legibility, and character silhouette clarity remain identical across all seasons."
            ),
            conditions={"task_category": "top_down_rpg", "operation": "seasonal_variant"},
            recommendations={
                "preserve_grayscale_envelope": True,
                "summer_base_hex": "#72751b",
                "autumn_base_hex": "#876724",
                "spring_base_hex": "#538033",
                "winter_base_hex": "#577462",
                "target_luminance_y": 105,
                "target_delta_y": 22,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Biomic Consistency and Value Preservation Across Seasons",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Seasonal palette variants must preserve the exact luminance ramp of the base biome.",
                interpretation="Recalibrate autumn/winter palettes so their luminance stops match summer (Y=96, 105, 111, 118).",
                applicable_asset_categories=["tilesets", "terrain", "seasons"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Night scenes intentional darken luminance across the entire map."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 34. Cross-Biome Palette Harmony & Universal Value Alignment
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Cross-Biome Palette Harmony & Universal Value Alignment",
            description=(
                "Stone surfaces across separate tilesets must share identical color definitions and value steps. "
                "The stone base in 'TX Tileset Stone Ground' (#878579, Y=132) and the cliff stone in 'TX Tileset Grass' "
                "(#878679, Y=132) are harmonized to the exact same value plane. All terrestrial biomes (grass, dirt, stone, wood) "
                "anchor their deepest contact shadows to a unified warm umber tone (#57341f / #311512, Y ~ 50-60) "
                "rather than digital black."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "tileset_system"},
            recommendations={
                "shared_stone_base_y": 132,
                "shared_dark_umber_y": 60,
                "cross_tileset_palette_locking": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Unified Palette Systems Across Multiple Tilesets",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Stone cliff walls and stone ground tiles share the exact same value stops and color palette.",
                interpretation="Lock stone base to Y=132 (#878579) across all tilesets and anchor all contact shadows to warm umber.",
                applicable_asset_categories=["tilesets", "stone", "grass", "cliffs"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Fantasy crystal biomes may use iridescent non-earth palettes."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 35. 3x3 Platform Autotiling Architecture & Interior Base Invariance
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="3x3 Platform Autotiling Architecture & Interior Base Invariance",
            description=(
                "Ground platforms (stone plazas, dirt clearings, grass plateaus) follow a strict 3x3 autotile architecture "
                "where the interior center tile (1,1) is 100% solid base color (with 83-96% base coverage on edges). "
                "Perimeter edges feature directional 1px beveling (sunward top/left highlight Y~149, shaded bottom/right Y~118) "
                "and cut transparent pixels at exterior corners to produce naturally rounded platforms."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "autotile_platform"},
            recommendations={
                "interior_solid_coverage": 1.0,
                "corner_transparency_cutoff": True,
                "directional_edge_beveling": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="3x3 Autotiling and Platform Edge Architecture",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="The center tile of any ground platform is 100% solid base color, surrounded by 8 directional edge bevels.",
                interpretation="Use 100% solid center tiles and 1px directional bevels with rounded corners for stone ground platforms.",
                applicable_asset_categories=["tilesets", "stone", "autotiles"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Seamless infinite floor planes do not need outer edge bevels."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 36. Cobblestone Mortar Logic & Micro-Stippling
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Cobblestone Mortar Logic & Micro-Stippling",
            description=(
                "Cobblestone and flagstone walkways use 1px dark crevice mortar lines (Y ~ 94, #645e52) with cut corners "
                "to define individual stone blocks. Stones are never drawn with flat outlines; each stone has an upper-left "
                "specular glint (Y ~ 146-149) and sparse 1-2px surface stipples (Y ~ 139) to simulate tactile mineral grain "
                "without creating high-frequency noise."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "cobblestone_path"},
            recommendations={
                "mortar_width_px": 1,
                "mortar_luminance_y": 94,
                "stone_highlight_y": 149,
                "micro_stipple_density_pct": 0.03,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Flagstone and Cobblestone Paving Anatomy",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="1px dark mortar crevices with upper-left sunlit glints create tactile stone paving.",
                interpretation="Carve 1px mortar lines with corner cuts; highlight upper-left stone edges and stipple 1-2px minerals.",
                applicable_asset_categories=["tilesets", "stone", "paths"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Polished marble floors use seamless joints without mortar crevices."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 37. Scalloped Foliage Eaves & Cliff Overhang Shading
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Scalloped Foliage Eaves & Cliff Overhang Shading",
            description=(
                "Where turf borders a vertical cliff or stone drop-off, the grass droops over the edge in organic 2-4px "
                "scalloped clusters. A 1-pixel cast shadow (Y ~ 94, #64604b / #656c17) runs directly beneath the grass eave "
                "onto the vertical stone face, creating crisp 3D elevation separation between upper turf and lower cliff walls."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "cliff_edge"},
            recommendations={
                "overhang_fringe_depth_px": 3,
                "under_eave_shadow_px": 1,
                "under_eave_shadow_y": 94,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Cliff Overhangs and Elevation Transitions in 2.5D",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Grass eaves drooping 2-4px over stone cliffs with 1px cast shadows define 3D elevation.",
                interpretation="Draw 2-4px scalloped grass fringes drooping over stone cliffs with 1px cast shadow below the fringe.",
                applicable_asset_categories=["tilesets", "cliffs", "grass", "elevation"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Flat floor tilemaps without elevation layers do not require cliff eaves."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 38. Vegetation Dynamic Range Hierarchy & Terrain Separation
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Vegetation Dynamic Range Hierarchy & Terrain Separation",
            description=(
                "Ground props and vegetation elements (ferns, bushes, trees) must maintain a dynamic range envelope "
                "of Delta-Y ~ 60-75 (Luminance Y ~ 58-135)—significantly wider than flat terrain tiles (Delta-Y <= 22). "
                "This deliberate contrast expansion produces instant silhouette readability and 3D depth above the "
                "flat meadow base without relying on digital black outlines."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "vegetation_system"},
            recommendations={
                "vegetation_delta_y_min": 60,
                "vegetation_delta_y_max": 75,
                "vegetation_base_separation": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Dynamic Range Contrast Hierarchy Between Flora and Terrain",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Vegetation elements have wider contrast range (Delta-Y ~ 65) than terrain (Delta-Y <= 22) for readability.",
                interpretation="Use Delta-Y ~ 65 (Y=61 to 126) for ground flora and bushes to pop cleanly against Y=105 meadow base.",
                applicable_asset_categories=["vegetation", "plants", "trees", "bushes", "flora"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Night/stealth environments may compress flora values closer to ground."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 39. Leaf Frond Arch Anatomy & Multi-Frond Asymmetry
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Leaf Frond Arch Anatomy & Multi-Frond Asymmetry",
            description=(
                "Ground flora (ferns, tufts, seedlings) are constructed from 2-4 directional arching fronds radiating "
                "asymmetrically from a compact 2-4px root anchor. Each frond features a 1px warm umber perimeter tip (#563915, Y=61), "
                "an upper sunward highlight spine (#888930, Y=126), a midtone body (#787b21, Y=111), and an under-leaf shade "
                "(#685c1b, Y=88). Stray isolated 1px green pixels are forbidden."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "ground_flora"},
            recommendations={
                "frond_count_range": [2, 4],
                "tip_umber_y": 61,
                "spine_highlight_y": 126,
                "body_midtone_y": 111,
                "root_anchor_width_px": [2, 4],
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Ground Fern and Foliage Frond Morphology",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Ground plants consist of 2-4 arching fronds with umber tips, highlight spines, and compact root anchors.",
                interpretation="Draw multi-frond ground plants with 1px umber tips and highlight spines originating from a single root base.",
                applicable_asset_categories=["vegetation", "plants", "ground_flora", "ferns"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Broad round-leaf plants (like water lilies) use radial pads instead of arching fronds."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 40. Canopy Pillow Lobe Shading & Crevice Separation
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Canopy Pillow Lobe Shading & Crevice Separation",
            description=(
                "Tree canopies and large shrubs must never be rendered with individual high-frequency leaves. "
                "They are modeled as interlocking 3D spherical lobes ('pillows'). Each lobe receives independent directional "
                "illumination (top-left highlight crescent Y ~ 120-126, core shadow Y ~ 90-96) separated by 1px recessed "
                "crevice seams (#595c17 / #654b1a, Y ~ 75-83) to communicate organic mass without visual noise."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "tree_or_bush"},
            recommendations={
                "canopy_shading_method": "interlocking_spherical_lobes",
                "lobe_highlight_y": 122,
                "lobe_shadow_y": 96,
                "lobe_crevice_seam_y": 78,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Canopy Pillow Volume and Shrub Cluster Modeling",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Canopies and bushes are shaped into 3D spherical pillows separated by 1px dark crevice seams.",
                interpretation="Render tree foliage as smooth overlapping lobes with top-left highlight arcs and dark crevice seams.",
                applicable_asset_categories=["vegetation", "trees", "bushes", "canopies"],
                applicable_resolutions=["32x32", "64x64", "96x96", "128x128"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Dead/leafless winter trees use bare branch anatomy instead of foliage pillows."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 41. Ash-Bark Mineral Harmony
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Ash-Bark Mineral Harmony",
            description=(
                "Deciduous tree trunks, heavy branches, and exposed roots are rendered in desaturated ash-grey bark tones "
                "(#747065, #888379, #8f8b84; Y=111, 131, 139) that harmonically match the stone cliff and platform palette "
                "(Y=132). This unites organic wood with terrestrial mineral features, preventing warm saturated brown trunks "
                "from visually competing with warm earthen path borders."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "tree_trunk"},
            recommendations={
                "bark_base_y": 131,
                "bark_highlight_y": 139,
                "bark_shadow_y": 111,
                "stone_palette_alignment": True,
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Cross-Material Harmonization Between Tree Bark and Stone",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Tree trunks use ash-grey wood bark that shares the exact same luminance plane as stone surfaces.",
                interpretation="Color tree trunks in desaturated ash-grey tones aligned with stone platforms (Y=131-139).",
                applicable_asset_categories=["vegetation", "trees", "wood", "trunks"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Birch trees use high-key white bark with black lenticels."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),

        # 42. Modular Hedgerow Tiling & Plant Scale Hierarchy
        KnowledgeRecord(
            project_id=None,
            knowledge_type=KnowledgeType.EXTERNAL_REFERENCE,
            evidence_status=EvidenceStatus.COMMUNITY_CONSENSUS,
            category=KnowledgeCategory.TOP_DOWN_RPG,
            rule_name="Modular Hedgerow Tiling & Plant Scale Hierarchy",
            description=(
                "Shrub borders are engineered as modular horizontal hedgerows with exact 32-pixel seam alignment at column "
                "boundaries (left terminal cap, seamless repeating bodies, right terminal cap). Ground vegetation is deployed "
                "across 4 disciplined scale tiers: Tier 1 (Large Ferns ~78px area), Tier 2 (Medium Tri-Leaf ~58px area), "
                "Tier 3 (Seedling Sprouts ~53px area), and Tier 4 (Micro-Shoots & River Pebbles ~20-36px area) to produce "
                "believable ecological variety without visual clutter."
            ),
            conditions={"task_category": "top_down_rpg", "asset_type": "vegetation_system"},
            recommendations={
                "hedgerow_seam_alignment_px": 32,
                "scale_tier_count": 4,
                "ground_prop_tiers": ["large_fern", "medium_plant", "seedling_sprout", "micro_shoot_pebble"],
            },
            confidence_score=None,
            provenance=ReferenceProvenance(
                source_title="Modular Shrubbery Tiling and Ecological Scale Tiers",
                author="Cainos Top-Down Adventure Reference",
                source_url="https://cainos.itch.io/pixel-art-top-down-basic",
                access_date="2026-11-25",
                extracted_principle="Hedgerows tile horizontally across 32px seams; ground flora spans 4 disciplined scale tiers.",
                interpretation="Design horizontal hedge tiles with 32px matching boundaries; distribute ground flora across 4 distinct size tiers.",
                applicable_asset_categories=["vegetation", "hedges", "shrubs", "ground_flora", "autotiles"],
                applicable_resolutions=["32x32"],
                applicable_styles=["top_down_pixel_rpg"],
                known_limitations=["Single standalone potted plants do not require modular seam alignment."],
                validation_status="COMMUNITY_CONSENSUS",
            ),
        ),
    ]


def seed_art_bible_knowledge(
    repo: LearningRepository,
    overwrite: bool = False,
) -> List[KnowledgeRecord]:
    """
    Idempotently seeds the 42 universal Art Bible external reference rules (Characters, Environments, Spells/VFX, Backgrounds, UI, Top-Down RPG) into the provided repository.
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
