import numpy as np
from PIL import Image

def dissect_idle_patterns(path, name):
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    frames = [arr[:, i*48:(i+1)*48, :] for i in range(8)]
    print(f"\n==================== {name} IDLE MATRIX ====================")
    # Check equality between all pairs
    for i in range(8):
        for j in range(i+1, 8):
            diff = np.sum(np.any(frames[i] != frames[j], axis=-1))
            if diff == 0:
                print(f"  Frame {i} is EXACTLY IDENTICAL to Frame {j}")
            elif diff < 20:
                print(f"  Frame {i} is NEARLY IDENTICAL to Frame {j} ({diff} px diff)")

dissect_idle_patterns(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png", "Female")
dissect_idle_patterns(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png", "Male")
