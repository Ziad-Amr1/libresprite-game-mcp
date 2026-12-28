import numpy as np
from PIL import Image

def analyze_all_idle_frames(name, path, fw=48, fh=64):
    print(f"\n=======================================================")
    print(f"ANALYZE ALL IDLE FRAMES: {name}")
    print(f"=======================================================")
    arr = np.array(Image.open(path).convert("RGBA"))
    frames = [arr[:, i*fw : (i+1)*fw, :] for i in range(8)]
    
    # Check shift relative to F0 for every frame
    f0 = frames[0]
    for i in range(8):
        fi = frames[i]
        # test delta y = 0, +1, -1
        matches = {}
        for dy in [-1, 0, 1]:
            # upper body region in F0: y=18..36, x=18..31
            # in Fi: y=(18+dy)..(36+dy)
            f0_reg = f0[18:37, 18:31, :]
            fi_reg = fi[18+dy : 37+dy, 18:31, :]
            eq = np.all(f0_reg == fi_reg, axis=-1)
            matches[dy] = (np.sum(eq), eq.size, np.mean(eq)*100)
        
        # also check lower body (legs & feet): y=38..44
        leg_eq = np.all(f0[38:45, 18:31, :] == fi[38:45, 18:31, :], axis=-1)
        leg_pct = np.mean(leg_eq)*100
        
        best_dy = max(matches, key=lambda k: matches[k][0])
        print(f"Frame {i}: Best Upper Body Shift dy={best_dy:+d} ({matches[best_dy][2]:.1f}% match: {matches[best_dy][0]}/{matches[best_dy][1]}), Legs Match F0: {leg_pct:.1f}% ({np.sum(leg_eq)}/{leg_eq.size})")

analyze_all_idle_frames("Female Idle", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png")
analyze_all_idle_frames("Male Idle", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png")
