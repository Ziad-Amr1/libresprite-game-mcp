import numpy as np
from PIL import Image

def test_shift_hypothesis(name, path, fw=48, fh=64):
    print(f"\n=== TESTING SHIFT HYPOTHESIS: {name} ===")
    arr = np.array(Image.open(path).convert("RGBA"))
    f0 = arr[:, 0:fw, :]
    f1 = arr[:, fw:2*fw, :]
    f2 = arr[:, 2*fw:3*fw, :]
    f3 = arr[:, 3*fw:4*fw, :]
    
    # Check if F1 upper body is F0 upper body shifted down by 1px
    # i.e., F1[y, x] == F0[y-1, x] for y in 20..37
    upper_f0 = f0[19:37, 18:32, :]
    upper_f1 = f1[20:38, 18:32, :]
    same_shifted = np.all(upper_f0 == upper_f1, axis=-1)
    print(f"F1(y+1) matches F0(y) upper body: {np.sum(same_shifted)} / {same_shifted.size} pixels ({np.mean(same_shifted)*100:.1f}%)")
    
    # What about non-shifted?
    same_direct = np.all(f0[20:38, 18:32, :] == upper_f1, axis=-1)
    print(f"F1(y) matches F0(y) direct (no shift): {np.sum(same_direct)} / {same_direct.size} pixels ({np.mean(same_direct)*100:.1f}%)")
    
    # Check where differences exist when shifted:
    diff_shifted = ~same_shifted
    diff_ys, diff_xs = np.where(diff_shifted)
    print(f"Shifted diffs count: {len(diff_ys)} pixels.")
    for dy, dx in zip(diff_ys, diff_xs):
        real_y = dy + 20
        real_x = dx + 18
        # print first 10
        if dy < 5:
            print(f"   y={real_y}, x={real_x}: F1={f1[real_y, real_x, :3]} vs F0_shifted={f0[real_y-1, real_x, :3]}")

test_shift_hypothesis("Female Idle", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png")
test_shift_hypothesis("Male Idle", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png")
