import math
import os
import numpy as np
from PIL import Image, ImageFilter

PROJ = r"C:\Users\SHAHD\.gemini\antigravity\scratch\osama-hana-invitation"
ASSETS = os.path.join(PROJ, "assets")
W, H = 1080, 1920

def prepare_seamless_layers():
    bg_im = Image.open(os.path.join(ASSETS, "bg_frame_1080.png")).convert("RGB")
    bg_arr = np.array(bg_im, dtype=np.float32)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow_dist2 = ((xx - 540.0) / 360.0) ** 2 + ((yy - 990.0) / 430.0) ** 2
    studio_glow = np.exp(-glow_dist2 * 1.15)[:, :, None]
    glow_color = np.array([22.0, 3.2, 4.5], dtype=np.float32)[None, None, :]
    bg_lit = np.clip(bg_arr + studio_glow * glow_color, 0, 255)
    Image.fromarray(bg_lit.astype(np.uint8)).save(os.path.join(ASSETS, "bg_lit_1080.png"))

    # Foreground perimeter florals for subtle 3D parallax in video
    dx_edge = np.minimum(xx, W - 1 - xx) / W
    dy_edge = np.minimum(yy, H - 1 - yy) / H
    corner_dist = np.minimum(
        np.minimum(np.hypot(xx/W, yy/H), np.hypot((W-xx)/W, yy/H)),
        np.minimum(np.hypot(xx/W, (H-yy)/H), np.hypot((W-xx)/W, (H-yy)/H))
    )
    in_border_zone = (dx_edge < 0.14) | (dy_edge < 0.11) | (corner_dist < 0.30)
    blur_bg = np.array(bg_im.filter(ImageFilter.GaussianBlur(radius=28)), dtype=np.float32)
    local_contrast = np.linalg.norm(bg_arr - blur_bg, axis=2)
    floral_alpha = np.clip((local_contrast - 3.5) / 10.0, 0.0, 1.0) * in_border_zone.astype(np.float32)
    outer_ring = np.clip(1.0 - np.minimum(dx_edge / 0.065, dy_edge / 0.055), 0.0, 1.0)
    floral_alpha = np.maximum(floral_alpha, outer_ring * 0.95)
    floral_alpha = np.array(
        Image.fromarray((floral_alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=1.5)),
        dtype=np.float32
    ) / 255.0
    fg_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    fg_rgba[:, :, :3] = bg_arr.astype(np.uint8)
    fg_rgba[:, :, 3] = (floral_alpha * 255).astype(np.uint8)
    Image.fromarray(fg_rgba, mode="RGBA").save(os.path.join(ASSETS, "florals_fg_1080.png"))

    # Chromaticity matting of couple_studio.jpg + natural A-line princess tulle skirt contour!
    couple_im = Image.open(os.path.join(ASSETS, "couple_studio.jpg")).convert("RGB")
    target_cw = 710
    target_ch = int(round(1200 * (target_cw / 896.0)))  # 951
    couple_scaled = couple_im.resize((target_cw, target_ch), Image.Resampling.LANCZOS)
    c_arr = np.array(couple_scaled, dtype=np.float32)

    R, G, B = c_arr[:, :, 0], c_arr[:, :, 1], c_arr[:, :, 2]
    ratio_rg = R / np.maximum(G, 1.0)
    red_excess = R - np.maximum(G, B)

    s_ratio = np.clip((ratio_rg - 2.05) / (2.65 - 2.05), 0.0, 1.0)
    s_excess = np.clip((red_excess - 18.0) / (30.0 - 18.0), 0.0, 1.0)
    s_low_gb = np.clip((42.0 - np.maximum(G, B)) / (42.0 - 24.0), 0.0, 1.0)
    is_burgundy = s_ratio * s_excess * s_low_gb
    alpha_raw = 1.0 - is_burgundy

    core = (alpha_raw > 0.65).astype(np.uint8) * 255
    core_im = Image.fromarray(core)
    core_closed = core_im.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
    core_eroded = core_closed.filter(ImageFilter.MinFilter(3))
    core_f = np.array(core_eroded, dtype=np.float32) / 255.0

    alpha = np.where(core_f > 0.5, 1.0, alpha_raw * 0.92)
    near_subject = np.array(core_closed.filter(ImageFilter.MaxFilter(25)), dtype=np.float32) / 255.0
    alpha = alpha * near_subject
    alpha = np.array(
        Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=1.6)),
        dtype=np.float32
    ) / 255.0

    # Natural A-line gown contour on right skirt (mirrors the left side's ~30° flare!)
    # Above y=535 (boy's sleeve & wrist at x ~ 570..605), allow full width;
    # Below y=535 (girl's tulle skirt), flare diagonally from x=590 at y=535 out to x=686 at y=835,
    # then curve softly inward around the hem (y=835..925) — plus subtle tulle pleat ripple from local brightness!
    cy, cx = np.mgrid[0:target_ch, 0:target_cw].astype(np.float32)
    lum_norm = (R + G + B) / (3.0 * 255.0)
    pleat_ripple = (lum_norm - 0.55) * 18.0  # brighter tulle pleats extend slightly further, airy sheer folds recede!

    # Smooth A-line curve for y >= 520:
    u_skirt = np.clip((cy - 520.0) / 405.0, 0.0, 1.0)
    # Starts wide enough for boy's cuff/hand at y=520 (x=612), flares smoothly to x=688 at u=0.76 (y=828), rounds gently at hem u=1.0 (x=652)
    aline_x = 608.0 + 82.0 * np.sin(u_skirt * math.pi * 0.66) + pleat_ripple
    # Above y=520, no tight right clip needed (sleeve is around x=605 surrounded by clean burgundy)
    blend_zone = np.clip((cy - 505.0) / 40.0, 0.0, 1.0)
    effective_right_limit = (1.0 - blend_zone) * (target_cw - 8.0) + blend_zone * aline_x

    # Soft airy tulle feather (28px) along the diagonal A-line edge
    right_aline_fade = np.clip((effective_right_limit - cx) / 30.0, 0.0, 1.0) ** 1.25

    # Also softly round the bottom hem so it doesn't hit y=target_ch flatly
    hem_curve = (target_ch - 14.0) - 22.0 * (((cx - 485.0) / 220.0) ** 2)
    bottom_fade = np.clip((hem_curve - cy) / 32.0, 0.0, 1.0) ** 1.15
    left_fade = np.clip(cx / 22.0, 0.0, 1.0)
    top_fade = np.clip(cy / 22.0, 0.0, 1.0)

    alpha_final = np.clip(alpha * right_aline_fade * bottom_fade * left_fade * top_fade, 0.0, 1.0)

    # Subtle burgundy ambient harmony on sheer outer tulle pixels so they catch the room's burgundy light!
    sheer_tulle = (alpha_final > 0.01) & (alpha_final < 0.75) & (cy > 520)
    c_clean = c_arr.copy()
    sheer_w = (1.0 - alpha_final) * 0.30
    c_clean[:, :, 0] = np.where(sheer_tulle, c_arr[:, :, 0] * (1.0 - sheer_w) + 65.0 * sheer_w, c_arr[:, :, 0])
    c_clean[:, :, 1] = np.where(sheer_tulle, c_arr[:, :, 1] * (1.0 - sheer_w) + 12.0 * sheer_w, c_arr[:, :, 1])
    c_clean[:, :, 2] = np.where(sheer_tulle, c_arr[:, :, 2] * (1.0 - sheer_w) + 16.0 * sheer_w, c_arr[:, :, 2])

    # Center visually on 1080x1920:
    x0 = 192   # shifts slightly right (+20px) since right skirt is now trim & A-line -> dead-center visual balance!
    y0 = 528   # generous breathing room below subtitle (y=530..555) and above details (y=1476)!

    subj_canvas_a = np.zeros((H, W), dtype=np.float32)
    subj_canvas_a[y0:y0+target_ch, x0:x0+target_cw] = alpha_final

    # Realistic studio floor contact shadow + ambient drop shadow
    ell_shadow = np.exp(-(((xx - 540.0) / 255.0) ** 2 + ((yy - 1416.0) / 38.0) ** 2) * 1.45) * 0.60
    sil_shadow = np.array(
        Image.fromarray((subj_canvas_a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=26)),
        dtype=np.float32
    ) / 255.0
    sil_shadow_shifted = np.roll(sil_shadow, 15, axis=0) * 0.46
    total_shadow = np.clip(np.maximum(ell_shadow, sil_shadow_shifted) * (1.0 - subj_canvas_a * 0.88), 0.0, 0.70)

    couple_rgba = np.zeros((H, W, 4), dtype=np.float32)
    sh_rgb = np.array([14.0, 1.0, 2.0], dtype=np.float32)
    fg_rgb_canvas = np.zeros((H, W, 3), dtype=np.float32)
    fg_rgb_canvas[y0:y0+target_ch, x0:x0+target_cw] = c_clean

    a_s = total_shadow
    a_c = subj_canvas_a
    out_a = a_c + a_s * (1.0 - a_c)
    safe_a = np.maximum(out_a, 1e-6)
    out_rgb = (fg_rgb_canvas * a_c[:, :, None] + sh_rgb[None, None, :] * (a_s * (1.0 - a_c))[:, :, None]) / safe_a[:, :, None]

    couple_rgba[:, :, :3] = np.clip(out_rgb, 0, 255)
    couple_rgba[:, :, 3] = np.clip(out_a * 255.0, 0, 255)
    Image.fromarray(couple_rgba.astype(np.uint8), mode="RGBA").save(os.path.join(ASSETS, "couple_layer_1080.png"))

    comp = bg_lit.copy()
    ca = couple_rgba[:, :, 3:4] / 255.0
    comp = comp * (1.0 - ca) + couple_rgba[:, :, :3] * ca
    fa = floral_alpha[:, :, None] * 0.35
    comp = comp * (1.0 - fa) + bg_arr * fa
    Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8)).save(os.path.join(ASSETS, "card_base_notext.png"))
    print("Polished couple A-line contour & saved updated layers!")

if __name__ == "__main__":
    prepare_seamless_layers()
