import os
import numpy as np
from PIL import Image, ImageFilter

PROJ = r"C:\Users\SHAHD\.gemini\antigravity\scratch\osama-hana-invitation"
ASSETS = os.path.join(PROJ, "assets")

W, H = 1080, 1920

def build_visual_layers():
    # 1. Load and upscale frame.jpg cleanly to 1080x1920
    frame_im = Image.open(os.path.join(ASSETS, "frame.jpg")).convert("RGB")
    # Preserve aspect ratio via slight center-crop if needed (768/1376 = 0.5581 vs 1080/1920 = 0.5625)
    fw, fh = frame_im.size
    target_ratio = W / H
    cur_ratio = fw / fh
    if cur_ratio < target_ratio:
        new_fh = int(round(fw / target_ratio))
        top = (fh - new_fh) // 2
        frame_im = frame_im.crop((0, top, fw, top + new_fh))
    else:
        new_fw = int(round(fh * target_ratio))
        left = (fw - new_fw) // 2
        frame_im = frame_im.crop((left, 0, left + new_fw, fh))
    frame_1080 = frame_im.resize((W, H), Image.Resampling.LANCZOS)
    frame_arr = np.array(frame_1080, dtype=np.float32)

    # 2. Create a pure smooth burgundy studio base (matching frame's interior gradient)
    # AND extract a foreground floral mask from the perimeter of frame_1080 so florals can sit slightly in front!
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.5)
    ny = (yy - H * 0.48) / (H * 0.5)
    rad2 = nx**2 + ny**2

    # Sample smooth interior background from frame_1080 center column and fit a smooth 2D polynomial / radial gradient
    # Also we keep frame_1080 itself as our master background+frame!
    frame_1080.save(os.path.join(ASSETS, "bg_frame_1080.png"))

    # 3. Process couple_studio.jpg into a seamlessly color-matched, soft-feathered RGBA layer!
    couple_im = Image.open(os.path.join(ASSETS, "couple_studio.jpg")).convert("RGB")
    cw, ch = couple_im.size  # 896 x 1200

    # Target placement on 1080x1920 canvas:
    # Let's size couple width to 820px -> height = 1098px, placed at y_top = 485 (heads around y=590..850, skirt bottom around y=1510? Wait: details start at y=1485!)
    # Wait! Let's check exact vertical coordinates!
    # Header ends at y ~ 565px.
    # Details row starts at y ~ 1475px.
    # Available vertical window for couple: y = 555px to y = 1455px (900px tall)!
    # In couple_studio.jpg (896x1200):
    # Let's find the exact bounding box of non-background pixels in couple_studio.jpg!
    carr = np.array(couple_im, dtype=np.float32)
    # Estimate studio burgundy background color from top corners & left border
    bg_ref = np.median(carr[10:90, 10:880].reshape(-1, 3), axis=0)
    print("Couple studio bg_ref RGB:", bg_ref.round(1))

    diff = np.linalg.norm(carr - bg_ref[None, None, :], axis=2)
    # Also boy's black suit has low R (<38) whereas burgundy bg has R ~ 58-70!
    r_diff = np.abs(carr[:, :, 0] - bg_ref[0])
    subj_raw = (diff > 18.0) | (r_diff > 15.0)
    ys, xs = np.where(subj_raw)
    print(f"Subject bbox in 896x1200: x=[{xs.min()}..{xs.max()}], y=[{ys.min()}..{ys.max()}]")

if __name__ == "__main__":
    build_visual_layers()

