"""
Check boundary connectivity of Zone B bushes (modular hedgerows).
"""
from pathlib import Path
from PIL import Image

def check_hedgerow():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")

    # In row 6, cols 5,6,7,8,9,10,11
    # Let's inspect x from 160 to 416 (cols 5 to 12) at y=192 to 256
    hedgerow = img.crop((160, 192, 416, 256))
    hedgerow.save("game_assets/studies/hedgerow_full.png")
    
    # Check column seams at x=224, 288, 352 (relative to img: 224, 288, 352)
    for seam_x in [224, 288, 352]:
        col_left = [img.getpixel((seam_x - 1, y)) for y in range(192, 256)]
        col_right = [img.getpixel((seam_x, y)) for y in range(192, 256)]
        opaque_left = sum(1 for p in col_left if p[3] > 0)
        opaque_right = sum(1 for p in col_right if p[3] > 0)
        print(f"Seam at x={seam_x}: Left col has {opaque_left} opaque px, Right col has {opaque_right} opaque px")

if __name__ == "__main__":
    check_hedgerow()
