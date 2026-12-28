import numpy as np
from PIL import Image

def analyze_walk_frame_by_frame(path, name):
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    frames = [arr[:, i*48:(i+1)*48, :] for i in range(8)]
    print(f"\n==================== {name} WALK FRAME BREAKDOWN ====================")
    
    phases = [
        "Frame 0 (Left Contact)",
        "Frame 1 (Left Down / Weight Acceptance)",
        "Frame 2 (Right Passing)",
        "Frame 3 (Left Push-off / Apex)",
        "Frame 4 (Right Contact)",
        "Frame 5 (Right Down / Weight Acceptance)",
        "Frame 6 (Left Passing)",
        "Frame 7 (Right Push-off / Apex)"
    ]
    
    for i in range(8):
        f = frames[i]
        alpha = f[:, :, 3]
        ys, xs = np.where(alpha > 0)
        
        # Head: y=16..31
        h_ys = ys[(ys >= 16) & (ys <= 31)]
        h_min, h_max = (np.min(h_ys), np.max(h_ys)) if len(h_ys) else (0,0)
        
        # Torso: y=32..37
        t_ys = ys[(ys >= 32) & (ys <= 37)]
        t_min, t_max = (np.min(t_ys), np.max(t_ys)) if len(t_ys) else (0,0)
        
        # Left Leg: x=18..24, y=38..45
        l_pts = [(y, x) for y, x in zip(ys, xs) if 18 <= x <= 24 and y >= 38]
        l_ymin = min(y for y, x in l_pts) if l_pts else 0
        l_ymax = max(y for y, x in l_pts) if l_pts else 0
        l_xmin = min(x for y, x in l_pts) if l_pts else 0
        l_xmax = max(x for y, x in l_pts) if l_pts else 0
        
        # Right Leg: x=25..31, y=38..45
        r_pts = [(y, x) for y, x in zip(ys, xs) if 25 <= x <= 31 and y >= 38]
        r_ymin = min(y for y, x in r_pts) if r_pts else 0
        r_ymax = max(y for y, x in r_pts) if r_pts else 0
        r_xmin = min(x for y, x in r_pts) if r_pts else 0
        r_xmax = max(x for y, x in r_pts) if r_pts else 0
        
        # Left Arm: x=18..21, y=32..38
        la_pts = [(y, x) for y, x in zip(ys, xs) if 18 <= x <= 21 and 32 <= y <= 38]
        la_ymin = min(y for y, x in la_pts) if la_pts else 0
        la_ymax = max(y for y, x in la_pts) if la_pts else 0
        
        # Right Arm: x=27..31, y=32..38
        ra_pts = [(y, x) for y, x in zip(ys, xs) if 27 <= x <= 31 and 32 <= y <= 38]
        ra_ymin = min(y for y, x in ra_pts) if ra_pts else 0
        ra_ymax = max(y for y, x in ra_pts) if ra_pts else 0

        print(f"{phases[i]}:")
        print(f"  Head y=[{h_min:2d}..{h_max:2d}] | Torso y=[{t_min:2d}..{t_max:2d}]")
        print(f"  L_Leg y=[{l_ymin:2d}..{l_ymax:2d}] x=[{l_xmin:2d}..{l_xmax:2d}] | R_Leg y=[{r_ymin:2d}..{r_ymax:2d}] x=[{r_xmin:2d}..{r_xmax:2d}]")
        print(f"  L_Arm y=[{la_ymin:2d}..{la_ymax:2d}] | R_Arm y=[{ra_ymin:2d}..{ra_ymax:2d}]")

analyze_walk_frame_by_frame(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png", "Female")
analyze_walk_frame_by_frame(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png", "Male")
