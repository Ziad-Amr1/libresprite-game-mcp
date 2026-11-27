# Deep Character Reference Analysis: Forensic Study

This document provides a comprehensive, quantitative analysis of the two mandatory character references from the asset library:
1. **The Female Adventurer - Free** (`The Female Adventurer - Free`)
2. **sample(idle_walk)** (`sample(idle_walk)`)

---

## 1. The Female Adventurer — Forensic Analysis

### 1.1 Proportions & Scale Metrics
- **Sheet Dimensions**: $384 \times 384\,\text{px}$ (Walk and Idle sheets).
- **Grid Layout**: 8 animation columns $\times$ 6 directional rows.
- **Frame Bounding Box**: Exactly **$48 \times 64\,\text{px}$**.
- **Active Sprite Dimensions**:
  - **Down (South)**: Visible sprite width is **$12\,\text{px}$**, height is **$23\,\text{px}$** (Active bbox: $x=19..31, y=20..43$).
  - **Right-Down (South-East)**: Width is **$15\,\text{px}$**, height is **$26\,\text{px}$** (Active bbox: $x=18..33, y=18..44$).
  - **Right-Up (North-East)**: Width is **$14\,\text{px}$**, height is **$23\,\text{px}$** (Active bbox: $x=18..32, y=20..44$).
  - **Up (North)**: Width is **$12\,\text{px}$**, height is **$22\,\text{px}$** (Active bbox: $x=18..30, y=21..43$).
- **Vertical Anatomical Stack (South Facing, Active 23px Height)**:
  - **Head & Hair**: $y = 20..29$ ($10\,\text{px}$, **$43.5\%$** of active height).
  - **Torso & Tunic**: $y = 29..36$ ($7\,\text{px}$, **$30.4\%$** of active height).
  - **Legs & Boots**: $y = 36..43$ ($7\,\text{px}$, **$30.4\%$** of active height).
- **Ground Contact Baseline**: Rock-solid at **$y = 43\text{--}44\,\text{px}$** across all frames.
  - The bottom $20\,\text{px}$ ($y=44..64$) of the $48 \times 64$ frame serves as the ground footprint clearance dedicated to the separate grounding shadow decal (`Shadow.png`).

### 1.2 Visual Style & Color Harmony
- **Palette**: 30 unique solid colors.
  - **Hair Ramp**: `#6e2749` (base magenta), `#4e1a3f` (deep shadow), `#8c4b63` (soft highlight).
  - **Skin Ramp**: `#e5c5b5` (sunlit face), `#d2aa99` (midtone), `#b88b72` (shadow).
  - **Tunic Ramp**: `#3b804d` (emerald midtone), `#255331` (crease shadow), `#5078a1` (accents).
  - **Outlines**: Selective, tinted outlines rather than thick black barriers. Uses dark plum `#230726` around hair, dark slate around boots, and pure black `#000000` solely on ground contact soles and weapon handles.
- **Lighting Direction**: Consistent **$135^\circ$ overhead key light** (top-left). Highlights sit on the upper-left of the hair canopy and brow.

### 1.3 Animation Dynamics & Stride Mechanics
- **Idle Motion (8 Frames)**:
  - Sinusoidal vertical breathing bob: Head top oscillates between $y=20$ and $y=21$ ($1\,\text{px}$ delta).
  - Soles remain anchored at $y=43$.
- **Walk Cycle (8 Frames)**:
  - Full 8-frame harmonic march loop:
    - Frame 0: Left contact stride.
    - Frame 2: Passing position with $+1\,\text{px}$ torso lift.
    - Frame 4: Right contact stride.
    - Frame 6: Passing position with $+1\,\text{px}$ torso lift.
  - Ground contact stays bounded within $y=42..44$.

---

## 2. sample(idle_walk) — Forensic Analysis

### 2.1 Proportions & Scale Metrics
- **Sheet Dimensions**:
  - `idle.png`: $460 \times 55\,\text{px}$ ($10$ frames of $46 \times 55\,\text{px}$).
  - `walk.png`: $180 \times 348\,\text{px}$ ($4$ frames $\times$ $6$ rows of $45 \times 58\,\text{px}$).
- **Active Sprite Dimensions**:
  - Visible width: **$38\text{--}46\,\text{px}$**, visible height: **$54\text{--}58\,\text{px}$**.
- **Anatomical Proportions**:
  - Highly stylized anime/chibi proportions.
  - Head accounts for **$42\text{--}45\%$** of total body height.
  - Oversized eyes ($6 \times 8\,\text{px}$) with $2\,\text{px}$ white specular reflection dots (`#ffffff`).

### 2.2 Visual Style
- **Palette**: 26 unique solid colors.
  - Saturated periwinkle blues (`#b2b2ff`, `#0321bc`), crimson reds (`#882323`, `#ff0e00`), and warm skin tones (`#ff8c5e`, `#ffa303`).
  - Outlines: Tinted deep indigo (`#1c154d`, `#151037`).
- **Animation Mechanics**:
  - 10-frame idle loop featuring expressive eye blinks and secondary hair tuft sway.
  - 4-frame walk cycle with snappy leg switches and $2\,\text{px}$ vertical torso bounce.

---

## 3. Comparative Synthesis: The Two Character Archetypes

| Forensic Dimension | The Female Adventurer | sample(idle_walk) |
| :--- | :--- | :--- |
| **Target Frame Size** | $48 \times 64\,\text{px}$ | $46 \times 55\,\text{px}$ / $45 \times 58\,\text{px}$ |
| **Active Sprite Height** | $23\text{--}26\,\text{px}$ | $54\text{--}58\,\text{px}$ |
| **Grid Fit** | $1.5 \times 2$ tiles on a $32\,\text{px}$ grid | $1.5 \times 1.8$ tiles on a $32\,\text{px}$ grid |
| **Head Ratio** | ~43% (Compact top-down proportion) | ~44% (Expressive anime chibi proportion) |
| **Directions** | 6 Directions (Down, Right-Down, Right-Up, Up, Left-Up, Left-Down) | 6 Directions |
| **Idle Frames** | 8 frames (Smooth martial breathing) | 10 frames (Blink + hair wave) |
| **Walk Frames** | 8 frames (Fluid harmonic stride) | 4 frames (Snappy action stride) |
| **Outline Philosophy** | Selective tinted dark plum / slate | Full tinted indigo outline |
