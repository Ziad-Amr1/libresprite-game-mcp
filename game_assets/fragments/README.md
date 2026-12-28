# Fragments — Character Asset Roster

Bespoke 32×32 pixel art character suites designed specifically for **Fragments** (2D Atmospheric Puzzle-Platformer), based on the narrative bible at `docs/story/01-backstory.md`.

All characters are authored with four distinct layers:
1. `Shadow` (living shadow fragments, thin ghost shadows, or radiant energy pools)
2. `Body` (anatomy, skin, facial expression, and hands)
3. `Clothes` (garments, cowls, greatcoats, boots, and wraps)
4. `Gear` (ribbons, light projectors, halos, charcoal sticks)

---

## 1. Mira — The Protagonist

> *"The player controls Mira, a girl whose shadow was shattered during an extraction process... She awakens with a fragment of her shadow still attached to her."*

- **Visual Signature**:
  - **Living Shattered Shadow**: Fractured shadow fragment trailing beneath and behind her feet with undulating wisps and tendrils.
  - **Crimson Ribbon**: Memory talisman from her erased past, fluttering behind her head during platforming.
  - **Attire**: Muted slate-navy tunic with folded collar, agile platforming trousers, and wrapped boots.
- **Animations (22 frames total)**:
  - `idle` (6 frames): Subtle breathing, living shadow tendrils pulsing and shifting on the ground, ribbon fluttering.
  - `move` (6 frames): Fluid low-center-of-gravity athletic platformer sprint, ribbon streaming back, shadow trailing behind.
  - `jump` (6 frames): Tuck, apex float, and shadow surge beneath feet for the second jump (Shade Jump).
  - `shadow_step` (4 frames): Phasing forward into a dark shadow wisp, dissolving and reforming.
- **Files**:
  - Layered Project: `mira.aseprite`
  - Sprite Sheet: `mira_sheet.png` & `mira_sheet.json`
  - Previews: `mira_preview.gif`, `mira_idle.gif`, `mira_move.gif`, `mira_jump.gif`, `mira_shadow_step.gif`

---

## 2. Lamp Warden — Patrol Enforcer of Halcyon

> *"Mobile threats that patrol areas and use specialized light equipment... Restrict movement, create timing challenges, force the player to use shadows."*

- **Visual Signature**:
  - **Porcelain Mask**: Cold, eyeless bone-white visor with a piercing golden-amber/cyan optic slit.
  - **Halcyon Uniform**: Heavy bone-white longcoat with burnished brass pauldrons and gear trim.
  - **Light Projector Polearm / Lantern**: Heavy brass lantern emitting a forward-facing erasing light beam.
- **Animations (16 frames total)**:
  - `idle` (6 frames): Rigid sentinel stance, lantern swaying gently with light pulsing.
  - `move` (6 frames): Heavy disciplined patrol march, brass pauldrons and coat tails swaying.
  - `alert` (4 frames): Halting, raising projector lantern forward as searchlight beam flares.
- **Files**:
  - Layered Project: `lamp_warden.aseprite`
  - Sprite Sheet: `lamp_warden_sheet.png` & `lamp_warden_sheet.json`
  - Previews: `lamp_warden_preview.gif`, `lamp_warden_idle.gif`, `lamp_warden_move.gif`, `lamp_warden_alert.gif`

---

## 3. Sella — Elderly Hollow Charcoal Artist

> *"Sella is an elderly Hollow woman... retains a strong instinct to draw. She leaves charcoal drawings in places where the light cannot reach."*

- **Visual Signature**:
  - **Stooped Silhouette**: Frail, hunched elderly posture.
  - **Tattered Woolen Shawl**: Heavy heathered charcoal-sepia shawl wrapped tight around her shoulders over a modest skirt.
  - **Charcoal Hands**: Blackened fingertips holding a dark charcoal stick; charcoal smudges on her apron.
  - **Thinned Shadow**: Faint, ghost-like shadow reflecting extracted identity.
- **Animations (18 frames total)**:
  - `idle` (6 frames): Stooped posture, soft breathing, looking down at charcoal stick in hand.
  - `sketch` (6 frames): Reaching out with charcoal stick, rhythmic sketching strokes on dark wall surfaces.
  - `walk` (6 frames): Slow, gentle shuffling gait with shawl held close.
- **Files**:
  - Layered Project: `sella.aseprite`
  - Sprite Sheet: `sella_sheet.png` & `sella_sheet.json`
  - Previews: `sella_preview.gif`, `sella_idle.gif`, `sella_sketch.gif`, `sella_walk.gif`

---

## 4. The Keeper of Light — Guardian of the Heartlight

> *"The Keeper was once a shadow-bearer... voluntarily surrendered their shadow to the Heartlight. They believe personal memories are the source of conflict and suffering."*

- **Visual Signature**:
  - **Absence of Shadow**: Casts **NO dark shadow**; in its place, a radiant pool of soft golden-white light shines beneath them.
  - **Floating Solar Halo**: Concentric radiant halo disk floating behind their crystalline visage.
  - **Pristine Vestments**: Grand flowing alabaster robes with rich gold filigree borders and cyan crystal prisms.
- **Animations (18 frames total)**:
  - `idle` (6 frames): Serene levitation, robes gently billowing, radiant halo rotating and pulsing.
  - `offer` (6 frames): Extending an open glowing hand forward offering the bargain of peaceful forgetting.
  - `move` (6 frames): Dignified levitating drift with trailing energy ribbons.
- **Files**:
  - Layered Project: `keeper_of_light.aseprite`
  - Sprite Sheet: `keeper_of_light_sheet.png` & `keeper_of_light_sheet.json`
  - Previews: `keeper_of_light_preview.gif`, `keeper_of_light_idle.gif`, `keeper_of_light_offer.gif`, `keeper_of_light_move.gif`

---

## 5. Hollow Citizen — Ambient NPC of the Dim Quarter

> *"The Hollow retain basic knowledge and learned skills... What they lose is the personal history that gives their actions meaning."*

- **Visual Signature**:
  - **Vacant Slump**: Slumped shoulders, head bowed, blank neutral eyes.
  - **Drab Factory Linen**: Faded slate-blue tunic and work trousers.
  - **Ghost Shadow**: Translucent, faint contact shadow.
- **Animations (12 frames total)**:
  - `idle` (6 frames): Motionless slump, shallow vacant breathing.
  - `move` (6 frames): Rhythmic, mechanical, repetitive walk cycle.
- **Files**:
  - Layered Project: `hollow_citizen.aseprite`
  - Sprite Sheet: `hollow_citizen_sheet.png` & `hollow_citizen_sheet.json`
  - Previews: `hollow_citizen_preview.gif`, `hollow_citizen_idle.gif`, `hollow_citizen_move.gif`

---

## Unity Project Integration

All character suites have been mirrored directly into the Unity game project at:
`E:/course/03_Programming_Data/game_dev/projects/Fragments/Assets/Art/Characters/`

Each character folder contains:
- `<char>_sheet.png`: Texture sheet packed for Unity 2D Sprite Editor.
- `<char>_sheet.json`: Frame coordinates and timing metadata.
- `<char>_preview.gif`: Full animation preview at 400% scale.
- Individual `<char>_<anim>.gif` state clips.
- Source `<char>.aseprite` layered project.
