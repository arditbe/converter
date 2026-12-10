# MP4 to MP3 Converter

A small Python script for Windows that pulls the audio out of MP4 videos and saves it as MP3 files.

- Convert one file, several files, or a whole folder at once
- Pick files in a window, drag and drop them, or use the command line
- Choose the MP3 quality (bitrate) and where the files are saved
- No separate ffmpeg download needed: it comes with the Python package

## Requirements

- Windows 10 or 11 (it also works on macOS and Linux from the command line)
- Python 3.8 or newer, from [python.org](https://www.python.org/downloads/). During setup, tick **Add python.exe to PATH**.

## Setup

**Easy way:** double-click `convert.bat`. The first time, it installs what it needs on its own.

**Manual way:** open Command Prompt in this folder and run:

```
pip install -r requirements.txt
```

This installs [imageio-ffmpeg](https://pypi.org/project/imageio-ffmpeg/), which includes a copy of ffmpeg. If ffmpeg is already installed and on your PATH, the script uses that one instead.

## Usage

### Double-click (easiest)

Double-click `convert.bat`. A few windows pop up:

1. **Convert a whole folder?** Click Yes to pick a folder, or No to pick individual files.
2. **Where to save:** by default, the MP3s go into a new folder next to the original one. For example, `C:\Videos` goes to `C:\Videos MP3`. Click Yes if you want to pick a different folder.
3. **New names (optional):** leave this empty to keep the original names, or type a name:
   - `Song` gives `Song 001.mp3`, `Song 002.mp3`, `Song 003.mp3`, ...
   - `{n} - {name}` gives `001 - MyVideo.mp3`, ...
   - `{name} (audio)` gives `MyVideo (audio).mp3`

The console then shows the progress, and the output folder opens when it's done:

```
Converting 200 file(s), 8 at a time
Saving to: C:\Videos MP3

[#####---------------]  25%   50/200  left: 1m 30s   OK   clip 50.mp4 -> Song 050.mp3
```

Files are numbered in natural order, so `clip 2` comes before `clip 10`.

### Drag and drop

Drag MP4 files or folders onto `convert.bat`. Each MP3 is saved next to its video, with the same name.

### Command line

```
python mp4_to_mp3.py C:\Videos -o C:\Music
python mp4_to_mp3.py C:\Videos -o C:\Music --name "Song"
python mp4_to_mp3.py C:\Videos -o C:\Music --skip-existing
python mp4_to_mp3.py a.mp4 b.mp4 -b 320k
```

| Option | What it does | Default |
| --- | --- | --- |
| `inputs` | MP4 files and/or folders. For a folder, every `.mp4` directly inside it is converted (subfolders are not searched). | Pop-up windows |
| `-o`, `--output` | Folder to save the MP3s in. It is created if it doesn't exist. | Same folder as each video |
| `-n`, `--name` | New names: `Song`, `{n} - {name}`, `{name} (audio)`, and so on. `{n}` is the number and `{name}` is the original name. | Keep original names |
| `-b`, `--bitrate` | MP3 quality, for example `128k`, `192k` or `320k`. Higher means better sound and bigger files. | `192k` |
| `-j`, `--jobs` | How many files to convert at the same time. | Number of CPU cores |
| `--skip-existing` | Skip videos whose MP3 is already there. Useful for resuming a big batch that was stopped. | Off |

Run `python mp4_to_mp3.py --help` to see these options in the terminal.

## Good to know

- Several files are converted at the same time (one per CPU core), so big folders finish much faster.
- If an MP3 with the same name already exists, it is **overwritten**, unless you use `--skip-existing`.
- The videos are not changed or deleted.
- If one file fails, the others are still converted. The failures are listed at the end.
- Press **Ctrl+C** to stop. Files that are already converted are kept.
- The script accepts other video formats too (MKV, MOV, AVI and so on) if you pass them in directly or choose "All files" in the picker. Folder mode only picks up `.mp4` files.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Python was not found` or the Microsoft Store opens | Install Python from python.org and tick **Add python.exe to PATH**, then open a new Command Prompt. |
| `ffmpeg not found` | Run `pip install -r requirements.txt`. |
| `'pip' is not recognized` | Use `py -m pip install -r requirements.txt` instead. |
| A file fails with `does not contain any stream` | The video has no audio track, so there is nothing to convert. |
| The window closes too fast to read | Run it from Command Prompt, or use `convert.bat`, which waits for you to press a key. |

## Files

| File | Purpose |
| --- | --- |
| `mp4_to_mp3.py` | The converter script |
| `convert.bat` | Windows launcher: double-click it or drag files onto it |
| `requirements.txt` | Python packages to install |
