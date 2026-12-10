"""
MP4 -> MP3 converter for Windows.

Setup (one time):
    pip install -r requirements.txt

Usage:
    python mp4_to_mp3.py
        -> windows pop up: pick a folder (or files), pick where to save,
           optionally give the files new names

    python mp4_to_mp3.py C:\\Videos -o C:\\Music
    python mp4_to_mp3.py C:\\Videos -o C:\\Music --name "Song {n}"
    python mp4_to_mp3.py a.mp4 b.mp4 -b 320k
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BAD_FILENAME_CHARS = r'[<>:"/\\|?*]'


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return None


def natural_key(path):
    # "video 2" sorts before "video 10"
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", path.name)]


def collect_inputs(paths):
    files, seen = [], set()
    for p in map(Path, paths):
        if p.is_dir():
            found = sorted(
                (f for f in p.iterdir() if f.is_file() and f.suffix.lower() == ".mp4"),
                key=natural_key,
            )
        elif p.is_file():
            found = [p]
        else:
            print(f"Skipping (not found): {p}")
            continue
        for f in found:
            key = os.path.normcase(str(f.resolve()))
            if key not in seen:
                seen.add(key)
                files.append(f)
    return files


def ask_with_windows():
    """Pop-up windows for people who double-click. Returns (inputs, out_dir, pattern) or None."""
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    try:
        whole_folder = messagebox.askyesnocancel(
            "MP4 to MP3",
            "Convert a whole folder?\n\nYes = pick a folder\nNo = pick individual files",
            parent=root,
        )
        if whole_folder is None:
            return None

        if whole_folder:
            folder = filedialog.askdirectory(title="Pick the folder with your MP4 files", parent=root)
            if not folder:
                return None
            inputs = [folder]
            src = Path(folder)
            default_out = src.parent / f"{src.name} MP3"
        else:
            chosen = filedialog.askopenfilenames(
                title="Pick the MP4 files",
                filetypes=[("MP4 video", "*.mp4"), ("All files", "*.*")],
                parent=root,
            )
            if not chosen:
                return None
            inputs = list(chosen)
            default_out = Path(chosen[0]).parent / "MP3"

        pick_out = messagebox.askyesno(
            "Where to save",
            f"The MP3s will go into a new folder:\n\n{default_out}\n\n"
            "Pick a different folder instead?",
            parent=root,
        )
        out_dir = default_out
        if pick_out:
            chosen_out = filedialog.askdirectory(title="Pick where to save the MP3s", parent=root)
            if chosen_out:
                out_dir = Path(chosen_out)

        pattern = simpledialog.askstring(
            "New names (optional)",
            "Type a name for the MP3s, or leave empty to keep the original names.\n\n"
            "Examples:\n"
            "   Song            ->  Song 001.mp3, Song 002.mp3, ...\n"
            "   {n} - {name}    ->  001 - MyVideo.mp3, ...\n"
            "   {name} (audio)  ->  MyVideo (audio).mp3",
            parent=root,
        )
        return inputs, out_dir, (pattern or "").strip() or None
    finally:
        root.destroy()


def plan_outputs(files, out_dir, pattern):
    """Work out the output path for every input, with no name clashes."""
    width = max(3, len(str(len(files))))
    used, jobs = set(), []
    for i, src in enumerate(files, 1):
        n = str(i).zfill(width)
        if not pattern:
            stem = src.stem
        elif "{n}" in pattern or "{name}" in pattern:
            stem = pattern.replace("{n}", n).replace("{name}", src.stem)
        else:
            stem = f"{pattern} {n}"
        stem = re.sub(BAD_FILENAME_CHARS, "_", stem).strip() or n

        folder = out_dir or src.parent
        dst, k = folder / f"{stem}.mp3", 2
        while os.path.normcase(str(dst)) in used:
            dst, k = folder / f"{stem} ({k}).mp3", k + 1
        used.add(os.path.normcase(str(dst)))
        jobs.append((src, dst))
    return jobs


def convert(ffmpeg, src, dst, bitrate):
    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(src),
        "-vn",                      # drop the video stream
        "-c:a", "libmp3lame",
        "-b:a", bitrate,
        str(dst),
    ]
    flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    result = subprocess.run(cmd, capture_output=True, text=True, creationflags=flags)
    if result.returncode != 0:
        lines = (result.stderr or "").strip().splitlines()
        raise RuntimeError(lines[0] if lines else "ffmpeg failed")


def fmt_time(seconds):
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds}s"
    if seconds < 3600:
        return f"{seconds // 60}m {seconds % 60:02d}s"
    return f"{seconds // 3600}h {seconds % 3600 // 60:02d}m"


def run_all(ffmpeg, jobs, bitrate, workers):
    total, done, failed = len(jobs), 0, []
    width = len(str(total))
    start = time.time()

    pool = ThreadPoolExecutor(max_workers=workers)
    futures = {pool.submit(convert, ffmpeg, src, dst, bitrate): (src, dst) for src, dst in jobs}
    try:
        for fut in as_completed(futures):
            src, dst = futures[fut]
            done += 1
            pct = done * 100 // total
            bar = "#" * (pct // 5) + "-" * (20 - pct // 5)
            elapsed = time.time() - start
            eta = fmt_time(elapsed / done * (total - done)) if done < total else "done"
            try:
                fut.result()
                status = "OK  "
            except Exception as e:
                failed.append((src, e))
                status = "FAIL"
            print(f"[{bar}] {pct:3d}%  {done:>{width}}/{total}  left: {eta:<8} {status} {src.name} -> {dst.name}")
    except KeyboardInterrupt:
        for f in futures:
            f.cancel()
        print("\nStopped. Files already converted were kept.")
        raise
    finally:
        pool.shutdown(wait=True)

    return failed, time.time() - start


def main():
    parser = argparse.ArgumentParser(description="Convert MP4 files to MP3.")
    parser.add_argument("inputs", nargs="*", help="MP4 files and/or folders (no inputs = pop-up windows)")
    parser.add_argument("-o", "--output", help="folder to save MP3s in, created if missing (default: next to each video)")
    parser.add_argument("-n", "--name", help='new name pattern, e.g. "Song" or "{n} - {name}"')
    parser.add_argument("-b", "--bitrate", default="192k", help="MP3 quality: 128k, 192k, 320k (default 192k)")
    parser.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 4,
                        help="how many files to convert at the same time (default: number of CPU cores)")
    parser.add_argument("--skip-existing", action="store_true", help="skip files whose MP3 already exists")
    args = parser.parse_args()

    gui = not args.inputs
    if gui:
        answer = ask_with_windows()acc
        if answer is None:
            print("Cancelled.")
            return finish(gui, 1)
        inputs, out_dir, pattern = answer
    else:
        inputs = args.inputs
        out_dir = Path(args.output) if args.output else None
        pattern = args.name

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("ffmpeg not found. Install it with:\n    pip install -r requirements.txt")
        return finish(gui, 1)

    files = collect_inputs(inputs)
    if not files:
        print("No MP4 files found.")
        return finish(gui, 1)

    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    jobs = plan_outputs(files, out_dir, pattern)
    if args.skip_existing:
        before = len(jobs)
        jobs = [(s, d) for s, d in jobs if not d.exists()]
        if before - len(jobs):
            print(f"Skipping {before - len(jobs)} file(s) that already have an MP3.")
        if not jobs:
            print("Nothing left to convert.")
            return finish(gui, 0)

    workers = max(1, min(args.jobs, len(jobs)))
    print(f"Converting {len(jobs)} file(s), {workers} at a time")
    if out_dir:
        print(f"Saving to: {out_dir}")
    print()

    try:
        failed, seconds = run_all(ffmpeg, jobs, args.bitrate, workers)
    except KeyboardInterrupt:
        return finish(gui, 1)

    print(f"\nFinished in {fmt_time(seconds)}: {len(jobs) - len(failed)} converted, {len(failed)} failed.")
    for src, err in failed:
        print(f"  FAILED {src.name}: {err}")

    if gui and out_dir and sys.platform == "win32" and len(failed) < len(jobs):
        os.startfile(out_dir)  # open the output folder in Explorer

    return finish(gui, 1 if failed else 0)


def finish(pause, code):
    # Keep the console window open when the script was double-clicked.
    if pause and sys.platform == "win32":
        input("\nPress Enter to close...")
    return code


if __name__ == "__main__":
    sys.exit(main())
