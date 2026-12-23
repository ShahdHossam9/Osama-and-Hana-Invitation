import math
import os
import subprocess
import time
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
import imageio_ffmpeg

PROJ = Path(r"C:\Users\SHAHD\.gemini\antigravity\scratch\osama-hana-invitation")
ASSETS = PROJ / "assets"

W, H = 1080, 1920
FPS = 30
DURATION = 24.90
TOTAL_FRAMES = int(round(DURATION * FPS))  # 747 frames

def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3

def ease_in_out_sine(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return -(math.cos(math.pi * x) - 1.0) / 2.0

def affine_scale_translate(im: Image.Image, scale: float, cx: float, cy: float, dx: float = 0.0, dy: float = 0.0) -> Image.Image:
    """
    True floating-point subpixel scale around (cx, cy) + translation (dx, dy)
    using BICUBIC resampling for zero-jitter cinema Ken Burns motion.
    Mapping output (x, y) -> input (u, v):
      u = (x - dx - cx) / scale + cx
      v = (y - dy - cy) / scale + cy
    """
    inv_s = 1.0 / scale
    a = inv_s
    c = cx - (cx + dx) * inv_s
    e = inv_s
    f = cy - (cy + dy) * inv_s
    return im.transform(
        (W, H),
        Image.Transform.AFFINE,
        (a, 0.0, c, 0.0, e, f),
        resample=Image.Resampling.BICUBIC,
    )

def init_particles(seed: int = 20261126, count: int = 44):
    rng = np.random.default_rng(seed)
    particles = []
    for _ in range(count):
        # Distribute mostly around outer & upper/lower romantic zones
        x = rng.uniform(60, W - 60)
        y = rng.uniform(0, H)
        vy = rng.uniform(18.0, 42.0)       # px/sec upward drift
        amp_x = rng.uniform(8.0, 24.0)    # gentle sway
        freq_x = rng.uniform(0.35, 0.85)
        phase = rng.uniform(0, 2 * math.pi)
        radius = rng.choice([2, 3, 4, 5], p=[0.35, 0.35, 0.20, 0.10])
        max_alpha = rng.uniform(0.14, 0.42)
        twinkle_freq = rng.uniform(0.6, 1.5)
        particles.append((x, y, vy, amp_x, freq_x, phase, radius, max_alpha, twinkle_freq))
    return particles

def make_particle_sprites():
    sprites = {}
    for r in [2, 3, 4, 5]:
        sz = r * 6 + 1
        yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) - (sz // 2)
        d2 = (xx ** 2 + yy ** 2) / (float(r) ** 2)
        glow = np.exp(-d2 * 0.95)
        # Warm champagne-rose ivory tint [255, 232, 220]
        spr = np.zeros((sz, sz, 4), dtype=np.float32)
        spr[:, :, 0] = 255.0
        spr[:, :, 1] = 232.0
        spr[:, :, 2] = 222.0
        spr[:, :, 3] = glow
        sprites[r] = spr
    return sprites

def alpha_over(dst_rgb: np.ndarray, src_rgba: np.ndarray, opacity: float = 1.0):
    if opacity <= 0.001:
        return dst_rgb
    a = (src_rgba[:, :, 3:4] / 255.0) * opacity
    return dst_rgb * (1.0 - a) + src_rgba[:, :, :3] * a

def render_video():
    t0 = time.time()
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    audio_path = ASSETS / "clean_music.m4a"
    out_mp4 = PROJ / "Osama_and_Hana_Engagement_Video.mp4"

    # Load pre-built layers
    bg_base_im = Image.open(ASSETS / "bg_frame_1080.png").convert("RGB")
    bg_base_arr = np.array(bg_base_im, dtype=np.float32)

    couple_im = Image.open(ASSETS / "couple_layer_1080.png").convert("RGBA")
    florals_im = Image.open(ASSETS / "florals_fg_1080.png").convert("RGBA")

    layer_header = Image.open(ASSETS / "layer_header.png").convert("RGBA")
    layer_names = Image.open(ASSETS / "layer_names.png").convert("RGBA")
    layer_subtitle = Image.open(ASSETS / "layer_subtitle.png").convert("RGBA")
    layer_details = Image.open(ASSETS / "layer_details.png").convert("RGBA")
    layer_joinus = Image.open(ASSETS / "layer_joinus.png").convert("RGBA")

    arr_header = np.array(layer_header, dtype=np.float32)
    arr_names = np.array(layer_names, dtype=np.float32)
    arr_subtitle = np.array(layer_subtitle, dtype=np.float32)
    arr_details = np.array(layer_details, dtype=np.float32)
    arr_joinus = np.array(layer_joinus, dtype=np.float32)

    # Precompute center studio glow field
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow_dist2 = ((xx - 540.0) / 365.0) ** 2 + ((yy - 975.0) / 435.0) ** 2
    studio_glow_field = np.exp(-glow_dist2 * 1.15)[:, :, None] * np.array([25.0, 3.8, 5.2], dtype=np.float32)[None, None, :]

    # Face protection mask so floating particles stay delicate & never cross directly over eyes/faces
    face_protect = 1.0 - 0.88 * np.exp(-(((xx - 515.0) / 195.0) ** 2 + ((yy - 765.0) / 190.0) ** 2))

    # Diagonal coordinate for foil-shimmer sweep on OSAMA & HANA (y=260..515)
    diag_coord = xx * 0.82 + yy * 0.45

    particles = init_particles()
    sprites = make_particle_sprites()

    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(audio_path),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "copy",
        "-shortest",
        str(out_mp4),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    for f_idx in range(TOTAL_FRAMES):
        t = f_idx / FPS
        prog = t / DURATION

        # 1. Breathing burgundy studio background
        breath = 0.88 + 0.24 * math.sin(2.0 * math.pi * t / 5.5)
        frame_rgb = np.clip(bg_base_arr + studio_glow_field * breath, 0.0, 255.0)

        # 2. Couple portrait with smooth subpixel Ken Burns push-in + gentle rise entrance
        c_enter = ease_out_cubic((t - 0.15) / 1.35)
        c_scale = 0.985 + 0.055 * ease_in_out_sine(prog)
        c_dy = (1.0 - c_enter) * 20.0
        couple_tr = affine_scale_translate(couple_im, scale=c_scale, cx=535.0, cy=935.0, dx=0.0, dy=c_dy)
        couple_arr = np.array(couple_tr, dtype=np.float32)
        frame_rgb = alpha_over(frame_rgb, couple_arr, opacity=c_enter)

        # 3. Subtle 3D foreground floral frame parallax
        fl_scale = 1.024 - 0.024 * ease_in_out_sine(min(1.0, prog * 1.15)) + 0.005 * math.sin(2.0 * math.pi * t / 8.0)
        if abs(fl_scale - 1.0) > 0.0005:
            fl_tr = affine_scale_translate(florals_im, scale=fl_scale, cx=540.0, cy=960.0)
            fl_arr = np.array(fl_tr, dtype=np.float32)
        else:
            fl_arr = np.array(florals_im, dtype=np.float32)
        frame_rgb = alpha_over(frame_rgb, fl_arr, opacity=0.62)

        # 4. Delicate warm champagne dust particles
        for (px0, py0, vy, amp_x, freq_x, phase, rad, max_a, tw_f) in particles:
            cy_p = (py0 - vy * t) % H
            cx_p = px0 + amp_x * math.sin(2.0 * math.pi * freq_x * t + phase)
            twinkle = 0.5 + 0.5 * math.sin(2.0 * math.pi * tw_f * t + phase)
            ix, iy = int(round(cx_p)), int(round(cy_p))
            spr = sprites[rad]
            sh_h, sh_w = spr.shape[:2]
            x1 = ix - sh_w // 2
            y1 = iy - sh_h // 2
            if 0 <= x1 and x1 + sh_w <= W and 0 <= y1 and y1 + sh_h <= H:
                local_a = max_a * twinkle * face_protect[iy, ix]
                sa = spr[:, :, 3:4] * local_a
                patch = frame_rgb[y1:y1+sh_h, x1:x1+sh_w]
                frame_rgb[y1:y1+sh_h, x1:x1+sh_w] = patch * (1.0 - sa) + spr[:, :, :3] * sa

        # 5. Staggered Luxury Typography Reveal
        # Header (0.35s -> 1.30s)
        op_h = ease_out_cubic((t - 0.35) / 0.95)
        if op_h > 0.001:
            if op_h < 0.999:
                dy_h = -(1.0 - op_h) * 14.0
                tr_h = np.array(affine_scale_translate(layer_header, 1.0, 540, 210, 0, dy_h), dtype=np.float32)
                frame_rgb = alpha_over(frame_rgb, tr_h, op_h)
            else:
                frame_rgb = alpha_over(frame_rgb, arr_header, 1.0)

        # Couple Names (0.80s -> 1.95s) + Champagne Sheen Sweeps
        op_n = ease_out_cubic((t - 0.80) / 1.15)
        if op_n > 0.001:
            if op_n < 0.999:
                sc_n = 0.965 + 0.035 * op_n
                dy_n = (1.0 - op_n) * 16.0
                cur_names = np.array(affine_scale_translate(layer_names, sc_n, 540, 385, 0, dy_n), dtype=np.float32)
            else:
                cur_names = arr_names

            # Subtle champagne-gold foil shimmer across OSAMA & HANA at 3.0-4.8s, 10.5-12.3s, 18.0-19.8s
            shimmer_boost = None
            for t_s in (3.0, 10.5, 18.0):
                if t_s <= t <= t_s + 1.8:
                    u = (t - t_s) / 1.8
                    sweep_pos = 220.0 + u * 860.0
                    band = np.exp(-((diag_coord[250:525, :] - sweep_pos) / 68.0) ** 2)
                    shimmer_boost = band
                    break

            if shimmer_boost is not None:
                cur_names_sh = cur_names.copy()
                # Warm pearl-gold highlight on text pixels
                slice_rgb = cur_names_sh[250:525, :, :3]
                gold_tint = np.array([255.0, 236.0, 205.0], dtype=np.float32)[None, None, :]
                cur_names_sh[250:525, :, :3] = slice_rgb * (1.0 - shimmer_boost[:, :, None] * 0.42) + gold_tint * (shimmer_boost[:, :, None] * 0.42)
                frame_rgb = alpha_over(frame_rgb, cur_names_sh, op_n)
            else:
                frame_rgb = alpha_over(frame_rgb, cur_names, op_n)

        # Subtitle (1.45s -> 2.35s)
        op_s = ease_out_cubic((t - 1.45) / 0.90)
        if op_s > 0.001:
            if op_s < 0.999:
                dy_s = (1.0 - op_s) * 10.0
                tr_s = np.array(affine_scale_translate(layer_subtitle, 1.0, 540, 535, 0, dy_s), dtype=np.float32)
                frame_rgb = alpha_over(frame_rgb, tr_s, op_s)
            else:
                frame_rgb = alpha_over(frame_rgb, arr_subtitle, 1.0)

        # Event Details (1.95s -> 2.95s)
        op_d = ease_out_cubic((t - 1.95) / 1.00)
        if op_d > 0.001:
            if op_d < 0.999:
                dy_d = (1.0 - op_d) * 16.0
                tr_d = np.array(affine_scale_translate(layer_details, 1.0, 540, 1545, 0, dy_d), dtype=np.float32)
                frame_rgb = alpha_over(frame_rgb, tr_d, op_d)
            else:
                frame_rgb = alpha_over(frame_rgb, arr_details, 1.0)

        # Join Us Script (2.45s -> 3.40s)
        op_j = ease_out_cubic((t - 2.45) / 0.95)
        if op_j > 0.001:
            if op_j < 0.999:
                sc_j = 0.95 + 0.05 * op_j
                tr_j = np.array(affine_scale_translate(layer_joinus, sc_j, 540, 1680, 0, 0), dtype=np.float32)
                frame_rgb = alpha_over(frame_rgb, tr_j, op_j)
            else:
                frame_rgb = alpha_over(frame_rgb, arr_joinus, 1.0)

        # 6. Opening & Ending Velvet Envelope
        if t < 0.65:
            fade_in = ease_out_cubic(t / 0.65)
            velvet = np.array([26.0, 2.0, 4.0], dtype=np.float32)[None, None, :]
            frame_rgb = velvet * (1.0 - fade_in) + frame_rgb * fade_in
        elif t > DURATION - 1.10:
            fade_out = ease_in_out_sine((DURATION - t) / 1.10)
            # Gentle dim to rich burgundy (keeps card visible until very end, soft finish)
            velvet = np.array([24.0, 2.0, 4.0], dtype=np.float32)[None, None, :]
            mix = 0.25 + 0.75 * fade_out
            frame_rgb = velvet * (1.0 - mix) + frame_rgb * mix

        out_bytes = np.clip(frame_rgb, 0.0, 255.0).astype(np.uint8).tobytes()
        proc.stdin.write(out_bytes)

        if (f_idx + 1) % 150 == 0 or f_idx == TOTAL_FRAMES - 1:
            print(f"Rendered {f_idx + 1}/{TOTAL_FRAMES} frames ({time.time() - t0:.1f}s)")

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="replace")
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg failed with {ret}:\n{stderr_out}")
    print(f"Done! Saved Full HD video to {out_mp4} in {time.time() - t0:.1f}s")

if __name__ == "__main__":
    render_video()

