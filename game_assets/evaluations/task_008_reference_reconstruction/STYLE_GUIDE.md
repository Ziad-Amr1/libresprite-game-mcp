# Reusable Reference-Driven Style Specification Guide

This style guide establishes the unified production rules extracted from the reference library (`The Female Adventurer - Free`, `sample(idle_walk)`, `TX Plant`, and `TX Tilesets`).

---

## 1. Character Sprite Standards

### 1.1 Resolution & Frame Dimensions
- **Standard Adventurer Scale**: **$48 \times 64\,\text{px}$** frame bounding box.
  - Active sprite height: $24\text{--}28\,\text{px}$.
  - Active sprite width: $14\text{--}18\,\text{px}$.
  - Ground contact line: Fixed at **$y = 44\,\text{px}$**.
  - Ground clearance for shadow decal: Lower $20\,\text{px}$ ($y=44..64$).
- **Compact / Chibi Scale**: **$32 \times 32\,\text{px}$** bounding box (active height: $22\text{--}25\,\text{px}$).

### 1.2 Proportions Stack
- **Head & Hair**: $40\text{--}44\%$ of active height.
- **Torso & Tunic**: $28\text{--}30\%$ of active height.
- **Legs & Footwear**: $28\text{--}30\%$ of active height.

### 1.3 Palette & Shading Rules
- **Color Depth**: Limit individual characters to 16–30 unique solid colors.
- **Color Ramps**: Minimum 3 steps per material (Highlight, Midtone, Shadow, plus optional Crevice).
- **Outlines**:
  - Never use pure black outlines around the entire silhouette.
  - Use **selective tinted outlines**: dark plum on hair, dark slate on boots, dark green on tunic.
  - Reserve pure black (`#000000`) for sole contact edges and deep metal creases.
- **Lighting**: Constant $135^\circ$ key light (top-left).

### 1.4 Animation Standards
- **Idle**: 8-frame loop with $1\,\text{px}$ vertical sinusoidal breathing bob on head and torso.
- **Walk**: 8-frame loop with alternating contact and passing positions, $+1\,\text{px}$ vertical bounce, and limb foreshortening.
- **Directional Economy**: Minimum 4 directions (South, East, North, West). West is mirrored from East via horizontal reflection unless asymmetrical equipment is present.

---

## 2. Environment & Object Standards

### 2.1 Trees & Foliage
- **Modular Forest Trees ($48 \times 64\,\text{px}$)**: Symmetrical rounded ball canopies for seamless repetition in dense forest rows.
- **Hero Landmark Trees ($112 \times 128\,\text{px}$)**: Asymmetrical, exposed biological branch armature, root flare, and under-canopy windows.
- **Bushes & Shrubs**: Low, wide foliage masses ($40 \times 26\,\text{px}$ and $32 \times 32\,\text{px}$), visually distinct from scaled-down trees.

### 2.2 Rock Blocking Technique
- Construct rocks via 4 discrete steps: Mass Block-in $\to$ 135° Light/Shadow Split $\to$ Crevice Cleavage $\to$ Specular Ridge Highlights.
- Palette must match surrounding soil/stone tiles (`#878579`, `#645e52`, `#311512`, `#98968e`).

### 2.3 Terrain Transitions & Shadow Decals
- **Torus Looping**: Modulo wrapping on all 4 boundaries `(x % size, y % size)` eliminating seams.
- **Base Dominance**: $>94\%$ coverage of local base color to prevent grid noise.
- **The Fringe Overhang**: $1\text{--}3\,\text{px}$ scalloped blade tufts breaking straight tile lines.
- **Under-Lip Shadow**: $1\text{--}2\,\text{px}$ contact shadow (`#452e11`) cast directly onto substrate.
