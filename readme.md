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

### Double-click

Double-click `convert.bat` (or `mp4_to_mp3.py`). A window opens so you can choose one or more MP4 files. Each MP3 is saved next to its video.

### Drag and drop

Drag MP4 files or folders onto `convert.bat`.

### Command line

```
python mp4_to_mp3.py video.mp4
python mp4_to_mp3.py C:\Videos
python mp4_to_mp3.py a.mp4 b.mp4 -o C:\Music
python mp4_to_mp3.py C:\Videos -b 320k
```

| Option | What it does | Default |
| --- | --- | --- |
| `inputs` | MP4 files and/or folders. For a folder, every `.mp4` directly inside it is converted (subfolders are not searched). | Opens a file picker |
| `-o`, `--output` | Folder to save the MP3s in. It is created if it doesn't exist. | Same folder as each video |
| `-b`, `--bitrate` | MP3 quality, for example `128k`, `192k` or `320k`. Higher means better sound and bigger files. | `192k` |

Run `python mp4_to_mp3.py --help` to see these options in the terminal.

## Good to know

- If an MP3 with the same name already exists, it is **overwritten**.
- The video is not changed or deleted.
- If one file fails, the others are still converted, and the error is shown for the one that failed.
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
