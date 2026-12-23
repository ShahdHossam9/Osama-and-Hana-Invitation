import os
import subprocess
import imageio_ffmpeg

def extract_clean_audio(ref_video_path: str, output_aac_path: str, duration: float = 24.90, fade_out_dur: float = 1.80):
    """
    Extracts the romantic song from the reference video cleanly BEFORE the 25.0s
    Instagram reel outro sound effect, applying a smooth studio fade-in and fade-out.
    """
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    fade_start = round(duration - fade_out_dur, 3)
    af_filter = f"afade=t=in:st=0:d=0.4,afade=t=out:st={fade_start}:d={fade_out_dur}"
    cmd = [
        ffmpeg, "-y",
        "-i", ref_video_path,
        "-t", f"{duration:.3f}",
        "-vn",
        "-af", af_filter,
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "44100",
        output_aac_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"Saved clean audio ({duration}s) to: {output_aac_path}")

if __name__ == "__main__":
    ref = r"c:\Users\SHAHD\Downloads\WhatsApp Video 2026-11-11 at 11.16.38 AM.mp4"
    out = r"C:\Users\SHAHD\.gemini\antigravity\scratch\osama-hana-invitation\assets\clean_music.m4a"
    extract_clean_audio(ref, out)

