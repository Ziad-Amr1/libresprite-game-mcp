import numpy as np
from PIL import Image

def inspect_walk_limbs(name, path, fw=48, fh=64):
    print(f"\n=======================================================")
    print(f"WALK LIMB FORENSICS: {name}")
    print(f"=======================================================")
    arr = np.array(Image.open(path).convert("RGBA"))
    frames = [arr[:, i*fw:(i+1)*fw, :] for i in range(8)]
    
    # Body regions:
    # Arms: y=32..37, x=18..20 (left arm) and x=28..30 (right arm)
    # Legs: y=38..44, x=20..24 (left leg) and x=25..28 (right leg)
    for i, f in enumerate(frames):
        alpha = f[:, :, 3]
        
        # Left leg bounding box (x=18..24, y=38..45)
        l_ys, l_xs = np.where(alpha[38:45, 18:25] > 0)
        l_box = (np.min(l_xs)+18, np.min(l_ys)+38, np.max(l_xs)+18, np.max(l_ys)+38) if len(l_ys) else (0,0,0,0)
        
        # Right leg bounding box (x=24..31, y=38..45)
        r_ys, r_xs = np.where(alpha[38:45, 24:31] > 0)
        r_box = (np.min(r_xs)+24, np.min(r_ys)+38, np.max(r_xs)+24, np.max(r_ys)+38) if len(r_ys) else (0,0,0,0)
        
        # Left arm (x=18..21, y=32..38)
        la_ys, la_xs = np.where(alpha[32:38, 18:22] > 0)
        la_box = (np.min(la_xs)+18, np.min(la_ys)+32, np.max(la_xs)+18, np.max(la_ys)+32) if len(la_ys) else (0,0,0,0)
        
        # Right arm (x=27..31, y=32..38)
        ra_ys, ra_xs = np.where(alpha[32:38, 27:32] > 0)
        ra_box = (np.min(ra_xs)+27, np.min(ra_ys)+32, np.max(ra_xs)+27, np.max(ra_ys)+32) if len(ra_ys) else (0,0,0,0)
        
        print(f"Frame {i}: L_Leg={l_box} R_Leg={r_box} | L_Arm={la_box} R_Arm={ra_box}")

inspect_walk_limbs("Female Walk", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png")
inspect_walk_limbs("Male Walk", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png")
