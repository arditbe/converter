"""
MP4 -> MP3 converter for Windows.

Setup (one time, in Command Prompt / PowerShell):
    pip install imageio-ffmpeg

    (This downloads a bundled ffmpeg, so you don't have to install ffmpeg
    yourself. If ffmpeg is already on your PATH, that one is used instead.)

Usage:
    python mp4_to_mp3.py                      -> opens a file picker
    python mp4_to_mp3.py video.mp4            -> converts one file
    python mp4_to_mp3.py C:\\Videos            -> converts every .mp4 in a folder
    python mp4_to_mp3.py a.mp4 b.mp4 -o C:\\Music -b 320k
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return None


def collect_inputs(paths):
    files = []
    for p in map(Path, paths):
        if p.is_dir():
            files.extend(sorted(p.glob("*.mp4")) + sorted(p.glob("*.MP4")))
        elif p.is_file():
            files.append(p)
        else:
            print(f"Skipping (not found): {p}")
    # remove duplicates (Windows paths are case-insensitive)
    seen, unique = set(), []
    for f in files:
        key = str(f.resolve()).lower()
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


def pick_files():
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    chosen = filedialog.askopenfilenames(
        title="Choose MP4 files to convert",
        filetypes=[("MP4 video", "*.mp4"), ("All files", "*.*")],
    )
    root.destroy()
    return list(chosen)


def convert(ffmpeg, src, out_dir, bitrate):
    dst = (out_dir or src.parent) / (src.stem + ".mp3")
    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(src),
        "-vn",                      # drop the video stream
        "-c:a", "libmp3lame",
        "-b:a", bitrate,
        str(dst),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "ffmpeg failed")
    return dst


def main():
    parser = argparse.ArgumentParser(description="Convert MP4 files to MP3.")
    parser.add_argument("inputs", nargs="*", help="MP4 files or folders")
    parser.add_argument("-o", "--output", help="output folder (default: next to each video)")
    parser.add_argument("-b", "--bitrate", default="192k", help="MP3 bitrate, e.g. 128k, 192k, 320k")
    args = parser.parse_args()

    double_clicked = not args.inputs
    inputs = args.inputs or pick_files()

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("ffmpeg not found. Install it with:\n    pip install imageio-ffmpeg")
        return finish(double_clicked, 1)

    files = collect_inputs(inputs)
    if not files:
        print("No MP4 files to convert.")
        return finish(double_clicked, 1)

    out_dir = Path(args.output) if args.output else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    failed = 0
    for i, src in enumerate(files, 1):
        print(f"[{i}/{len(files)}] {src.name} ... ", end="", flush=True)
        try:
            dst = convert(ffmpeg, src, out_dir, args.bitrate)
            print(f"done -> {dst}")
        except Exception as e:
            failed += 1
            print(f"FAILED\n    {e}")

    print(f"\nConverted {len(files) - failed} of {len(files)} file(s).")
    return finish(double_clicked, 1 if failed else 0)


def finish(pause, code):
    # Keep the console window open when the script was double-clicked.
    if pause and sys.platform == "win32":
        input("\nPress Enter to close...")
    return code


if __name__ == "__main__":
    sys.exit(main())
