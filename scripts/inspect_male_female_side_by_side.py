import os
from PIL import Image
import numpy as np

male_idle_down = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_Down.png"
if not os.path.exists(male_idle_down):
    # Search for idle down in male
    import glob
    matches = glob.glob(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\**\*idle*down*.png", recursive=True)
    print("Male matches:", matches)
    if matches:
        male_idle_down = matches[0]

female_idle_down = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"

print(f"Male idle down path: {male_idle_down}")
print(f"Female idle down path: {female_idle_down}")

im_male = Image.open(male_idle_down)
im_female = Image.open(female_idle_down)

print(f"Male sheet size: {im_male.size}, mode: {im_male.mode}")
print(f"Female sheet size: {im_female.size}, mode: {im_female.mode}")

# Frame 0 crop (48x64)
f0_male = im_male.crop((0, 0, 48, 64))
f0_female = im_female.crop((0, 0, 48, 64))

bbox_m = f0_male.getbbox()
bbox_f = f0_female.getbbox()

print(f"Male Frame 0 bbox: {bbox_m} -> {bbox_m[2]-bbox_m[0]}w x {bbox_m[3]-bbox_m[1]}h")
print(f"Female Frame 0 bbox: {bbox_f} -> {bbox_f[2]-bbox_f[0]}w x {bbox_f[3]-bbox_f[1]}h")

# Print unique colors
arr_m = np.array(f0_male)
arr_f = np.array(f0_female)

unq_m = np.unique(arr_m.reshape(-1, 4), axis=0)
unq_f = np.unique(arr_f.reshape(-1, 4), axis=0)

print(f"\nMale unique colors count: {len(unq_m)}")
for c in unq_m:
    if c[3] > 0:
        print(f"  Male: #{c[0]:02x}{c[1]:02x}{c[2]:02x}")

print(f"\nFemale unique colors count: {len(unq_f)}")
for c in unq_f:
    if c[3] > 0:
        print(f"  Female: #{c[0]:02x}{c[1]:02x}{c[2]:02x}")
