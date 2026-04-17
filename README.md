# DoIt

A simple, minimal macOS to-do app built around the Eisenhower matrix (四象限法則).

Tasks are organized into four quadrants:
- 重要又緊急 (Important & Urgent)
- 重要不緊急 (Important, Not Urgent)
- 緊急不重要 (Urgent, Not Important)
- 不重要不緊急 (Neither Important Nor Urgent)

## Features

- Four-quadrant layout with soft pastel colors
- Start typing anywhere to add a task (defaults to top-left quadrant)
- Drag-and-drop to reorder within or move between quadrants
- Double-click to edit, right-click for notes, X to delete
- Checkmark to mark done (grays out, strikethrough, moves to bottom)
- SQLite persistence
- Cmd+S to save, auto-save every 30 minutes, save on quit

## Requirements

- macOS 12+
- Python 3.11
- Conda

## Setup

```bash
conda create -n doit python=3.11 -y
conda activate doit
pip install PySide6 py2app
```

## Run

```bash
python app.py
```

## Build macOS .app bundle

```bash
python setup.py py2app

# Fix dylib linkage (see build script for details)
cd dist/DoIt.app/Contents/Frameworks && ln -sf libsqlite3.0.dylib libsqlite3.dylib
install_name_tool -add_rpath "@executable_path/../Frameworks" \
  dist/DoIt.app/Contents/Resources/lib/python3.11/lib-dynload/_sqlite3.so
install_name_tool -add_rpath "@executable_path/../Frameworks" \
  dist/DoIt.app/Contents/Resources/lib/python3.11/lib-dynload/_ctypes.so
codesign --force --sign - dist/DoIt.app/Contents/Resources/lib/python3.11/lib-dynload/_sqlite3.so
codesign --force --sign - dist/DoIt.app/Contents/Resources/lib/python3.11/lib-dynload/_ctypes.so

# Install to Applications
cp -R dist/DoIt.app /Applications/
```

The app will then appear in Spotlight search.

## Data

Tasks are stored at `~/.doit_tasks.db`.
