# HEIC Viewer

A personal Windows desktop photo viewer built with Python, PySide6, Pillow and pillow-heif.

## Features
- Open HEIC, HEIF, JPG, JPEG, PNG, WEBP, BMP and TIFF images
- Browse a folder with a thumbnail gallery
- Previous/next navigation and keyboard shortcuts
- Zoom, mouse-wheel zoom and fit-to-window
- Fullscreen mode
- Image dimensions, file size and EXIF date display
- Rename and delete photos (uses Recycle Bin when `send2trash` is installed)
- Batch convert the current folder to JPG or PNG without modifying originals
- Dark interface

## Setup (Windows PowerShell)
```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If your Python 3.14 environment cannot install one of the packages, use a supported Python version such as 3.13 and recreate the virtual environment.

## Keyboard shortcuts
- F11: toggle fullscreen
- Esc: exit fullscreen
- Left / Right: previous / next photo
- + or =: zoom in
- -: zoom out
- 0: fit image to window
- Space: hide/show gallery and controls

## Build a Windows executable
```powershell
pyinstaller --noconfirm --clean --windowed --name "HEIC Viewer" --collect-all pillow_heif main.py
```
The executable will be in `dist\\HEIC Viewer\\HEIC Viewer.exe`.

Keep the full `dist\\HEIC Viewer` folder when distributing/running the packaged build. The build is not yet a signed installer.
