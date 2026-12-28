"""
Test rendering of soft painterly tileset.
"""
from PIL import Image
import random

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas

# Soft Cozy Meadow theme
c_out = hex_to_rgba("#243319")      # soft dark pine rim
c_high = hex_to_rgba("#e8f5c8")     # soft sunlit cream highlight
c_prim = hex_to_rgba("#76b852")     # lush sage turf
c_shad = hex_to_rgba("#4a7536")     # deep leaf shadow
c_base = hex_to_rgba("#5c3d2e")     # warm cocoa earth
c_base_shad = hex_to_rgba("#3b2216")# deep rich earth

def render_soft_quadrant(canvas, qx, qy, qtype, half, rng):
    x0 = qx * half
    y0 = qy * half
    is_top = (qy == 0)
    is_left = (qx == 0)

    # 1. Base earth with subtle vertical falloff
    for y in range(y0, y0 + half):
        # subtle depth gradient
        ratio = (y - y0) / float(half)
        fill_col = c_base if ratio < 0.6 else c_base_shad
        canvas.draw_line(x0, y, x0 + half - 1, y, fill_col)

    # 1-2 soft calm rounded pebble clusters
    if qtype == "solid":
        cx = x0 + rng.randint(1, max(1, half - 4))
        cy = y0 + rng.randint(1, max(1, half - 3))
        canvas.draw_rect(cx, cy, 3, 2, fill=c_base_shad)
        canvas.put_pixel(cx, cy, c_base)

    # 2. Quadrant styling
    if qtype == "outer_corner":
        # Rounded outer corner: clip corner pixel
        cx_pt = x0 if is_left else x0 + half - 1
        cy_pt = y0 if is_top else y0 + half - 1
        canvas.put_pixel(cx_pt, cy_pt, (0, 0, 0, 0))

        # Soft border outlines
        if is_top:
            canvas.draw_line(x0 + (1 if is_left else 0), y0, x0 + half - 1 - (0 if is_left else 1), y0, c_out)
        else:
            canvas.draw_line(x0 + (1 if is_left else 0), y0 + half - 1, x0 + half - 1 - (0 if is_left else 1), y0 + half - 1, c_out)

        if is_left:
            canvas.draw_line(x0, y0 + (1 if is_top else 0), x0, y0 + half - 1 - (0 if is_top else 1), c_out)
        else:
            canvas.draw_line(x0 + half - 1, y0 + (1 if is_top else 0), x0 + half - 1, y0 + half - 1 - (0 if is_top else 1), c_out)

        # Canopy
        if is_top:
            for x in range(x0 + (1 if is_left else 0), x0 + half - (0 if is_left else 1)):
                canvas.draw_line(x, y0 + 1, x, y0 + 3, c_prim)
                if x in (x0 + 2, x0 + 3, x0 + 4):
                    canvas.put_pixel(x, y0 + 1, c_high)
            # Soft overhang
            for x in range(x0 + 1, x0 + half - 1):
                if x in (x0 + 2, x0 + 3):
                    canvas.put_pixel(x, y0 + 4, c_shad)

    elif qtype == "h_edge":
        if is_top:
            # Pillowy scalloped curve across the half-tile
            # Crest is at indices 2..5
            for lx in range(half):
                x = x0 + lx
                is_crest = lx in (2, 3, 4, 5)
                top_y = y0 if is_crest else y0 + 1

                # Outline following wave
                canvas.put_pixel(x, top_y, c_out)

                # Highlight on crests
                if is_crest:
                    canvas.put_pixel(x, top_y + 1, c_high)
                    canvas.draw_line(x, top_y + 2, x, y0 + 3, c_prim)
                else:
                    canvas.draw_line(x, top_y + 1, x, y0 + 3, c_prim)

                # Soft scalloped overhang tuft
                if lx in (3, 4):
                    canvas.put_pixel(x, y0 + 4, c_shad)
                    canvas.put_pixel(x, y0 + 5, c_shad)
                elif lx in (2, 5):
                    canvas.put_pixel(x, y0 + 4, c_shad)
        else:
            # Bottom soft ambient rim
            canvas.draw_line(x0, y0 + half - 1, x0 + half - 1, y0 + half - 1, c_out)

    elif qtype == "v_edge":
        if is_left:
            canvas.draw_line(x0, y0, x0, y0 + half - 1, c_out)
            canvas.draw_line(x0 + 1, y0, x0 + 1, y0 + half - 1, c_shad)
        else:
            canvas.draw_line(x0 + half - 1, y0, x0 + half - 1, y0 + half - 1, c_out)
            canvas.draw_line(x0 + half - 2, y0, x0 + half - 2, y0 + half - 1, c_base_shad)

    elif qtype == "inner_corner":
        # Soft concave corner notch
        cx_pt = x0 if is_left else x0 + half - 1
        cy_pt = y0 if is_top else y0 + half - 1
        canvas.put_pixel(cx_pt, cy_pt, (0, 0, 0, 0))
        # Ambient corner outline
        canvas.put_pixel(cx_pt + (1 if is_left else -1), cy_pt, c_out)
        canvas.put_pixel(cx_pt, cy_pt + (1 if is_top else -1), c_out)
        canvas.put_pixel(cx_pt + (1 if is_left else -1), cy_pt + (1 if is_top else -1), c_shad)

def main():
    canvas = PixelCanvas(48, 48)
    # Draw a 3x3 platform:
    # Row 0: TL, Top, TR
    # Row 1: Left, Center, Right
    # Row 2: BL, Bottom, BR
    rng = random.Random(42)
    # TL tile
    render_soft_quadrant(canvas, 0, 0, "outer_corner", 8, rng)
    render_soft_quadrant(canvas, 1, 0, "h_edge", 8, rng)
    render_soft_quadrant(canvas, 0, 1, "v_edge", 8, rng)
    render_soft_quadrant(canvas, 1, 1, "solid", 8, rng)

    # Top tile
    render_soft_quadrant(canvas, 2, 0, "h_edge", 8, rng)
    render_soft_quadrant(canvas, 3, 0, "h_edge", 8, rng)
    render_soft_quadrant(canvas, 2, 1, "solid", 8, rng)
    render_soft_quadrant(canvas, 3, 1, "solid", 8, rng)

    # TR tile
    render_soft_quadrant(canvas, 4, 0, "h_edge", 8, rng)
    render_soft_quadrant(canvas, 5, 0, "outer_corner", 8, rng)
    render_soft_quadrant(canvas, 4, 1, "solid", 8, rng)
    render_soft_quadrant(canvas, 5, 1, "v_edge", 8, rng)

    canvas.image.save("test_platform.png")
    print("Saved test_platform.png successfully!")

if __name__ == "__main__":
    main()
