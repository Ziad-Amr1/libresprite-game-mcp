# Asset Decomposition Analysis

This document decomposes both character and environment reference assets into their component physical layers, anchor points, and overlap hierarchies.

---

## 1. Character Layer Decomposition (Female Adventurer Model)

Based on pixel forensics and value decomposition, the character is structured into 4 rendering layers:

```
[Layer 4: Hair Canopy & Bangs]       (Z-Order 4, Top)
       |
[Layer 3: Face & Neck]               (Z-Order 3)
       |
[Layer 2: Tunic, Torso & Belt]       (Z-Order 2)
       |
[Layer 1: Legs & Footwear]           (Z-Order 1)
       |
[Layer 0: Footprint Shadow Decal]    (Z-Order 0, Ground Substrate)
```

### Component Breakdown
1. **Layer 0: Footprint Shadow Decal**:
   - Bounding Box: $24 \times 8\,\text{px}$ ellipse centered at $(cx=24, cy=44)$.
   - Anchor Point: Ground contact center $(24, 44)$.
   - Color: Semi-transparent warm umber `rgba(49, 21, 18, 115)`.
   - Behavior: Stationary during walk cycle; does not bob with body bounce.
2. **Layer 1: Legs & Footwear**:
   - Bounding Box: $x=20..28, y=36..43$ ($8 \times 7\,\text{px}$).
   - Color Ramp: Charcoal gray `#737373`, deep slate `#4e4a4e`, sole black `#000000`.
   - Behavior: Dynamic swinging during walk cycle ($3\,\text{px}$ forward/backward stride delta).
3. **Layer 2: Tunic, Torso & Belt**:
   - Bounding Box: $x=19..29, y=29..36$ ($10 \times 7\,\text{px}$).
   - Color Ramp: Emerald green `#3b804d`, `#255331`, leather belt `#a27242`.
   - Behavior: Bobs $1\,\text{px}$ vertically on passing frames.
4. **Layer 3: Face & Neck**:
   - Bounding Box: $x=21..27, y=23..30$ ($6 \times 7\,\text{px}$).
   - Color Ramp: `#e5c5b5`, `#d2aa99`, `#b88b72`.
   - Behavior: Occluded on top and sides by hair; features 2 dark pixel eyes.
5. **Layer 4: Hair Canopy & Bangs**:
   - Bounding Box: $x=18..31, y=20..31$ ($13 \times 11\,\text{px}$).
   - Color Ramp: `#8c4b63`, `#6e2749`, `#4e1a3f`.
   - Behavior: Overlaps face and neck. Bobs in tandem with torso.

---

## 2. Environment Asset Decomposition (TX Plant & TX Tilesets)

### 2.1 Hero Oak Tree Anatomy
1. **Root Flare (Ground Substrate)**:
   - Sits at $y=120..136$. Spreads laterally across $32\,\text{px}$ to establish firm ground connection.
2. **Main Trunk Armature**:
   - Columnar bark width $10\text{--}14\,\text{px}$. 
   - Primary branch bifurcates at $y=88$ into left and right arching boughs.
3. **Foliage Clusters**:
   - 5 distinct sub-canopies arranged organically with negative space windows revealing the underlying bark armature.
   - Contrast ratio: Highlight (`#a3b83b`) to deep crevice (`#344414`) is $3.2:1$.

### 2.2 Rock Outcrops (4-Step Blocking Decomposition)
1. **Silhouette Foundation**: Solid base polygon establishing stable ground footprint.
2. **Key Light Division**: Clear $135^\circ$ split between top-left illuminated facet (`#878579`) and lower-right shadow facet (`#645e52`).
3. **Crevice Furrows**: Deep mortar/fracture lines (`#311512`) chiseled between facets.
4. **Specular Edge Glint**: $1\,\text{px}$ ridge highlights (`#98968e`) along sunward crests.
