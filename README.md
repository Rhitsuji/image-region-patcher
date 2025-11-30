# Image Region Patcher

## Overview

Image Region Patcher is a powerful image editing tool designed for workflows that require precise copying and pasting of image regions. This software is particularly suitable for image patching, stitching, and scenarios that require repeated processing of fixed-size regions.

## Key Features

### 1. Image Loading & Management
- **Open Image**: Supports JPEG, PNG, and WEBP formats
- **Drag & Drop**: Directly drag image files into the window to open
- **Close Image**: Clear current image and prepare for the next one

### 2. View Controls
- **Zoom Function**
  - Slider adjustment: 10% - 400% arbitrary zoom
  - Quick buttons: 25%, 50%, 100% for rapid switching
- **Pan Function**: Hold right mouse button and drag to move the image

### 3. Selection Box Operations
- **Custom Size**: Manually input width and height (default 512x512 pixels)
- **Quick Sizes**: One-click presets for 512, 768, 1024 pixel square selections
- **Drag to Move**: Hold left mouse button to drag selection box to target position
- **Hide Selection**: Toggle "Show Selection Box" to hide the red frame for better preview

### 4. Copy & Paste
- **Copy Region**
  - Copy the image area within the selection box to clipboard
  - Shortcut: `Ctrl + C`
  
- **Copy Full**
  - Copy the entire image (including pasted content) to clipboard
  - Not limited by selection box

- **Paste Region**
  - Paste image from clipboard
  - Automatically resize to selection box dimensions
  - Place at selection box position
  - Shortcut: `Ctrl + V`

- **Commit Paste (OK Button)**
  - Permanently merge the pasted layer to the base image
  - After merging, you can continue moving the selection box to process other areas

### 5. Layer Management
- **Show/Hide Overlay**: Toggle "Show Overlay" to control pasted layer visibility
- **Multiple Pastes**: Paste at different positions, click OK to commit, then continue to the next

### 6. Save Functions
- **Save As...**
  - Choose file format: PNG, JPEG, WEBP
  - Adjust quality: JPEG and WEBP support compression quality settings (1-100)
  
- **Quick Save**
  - Automatically save in original format
  - Filename automatically appends `_r` suffix (e.g., `photo.jpg` → `photo_r.jpg`)
  - Save to the same folder as the original file
  - No popup dialog, status shown at bottom

## Usage Examples

### Basic Patching Workflow
1. Open or drag an image into the software
2. Adjust zoom level for better viewing
3. Set selection box size (or use default)
4. Drag selection box to the area you want to copy
5. Press `Ctrl + C` or click "Copy Region"
6. Edit in external software (e.g., Photoshop, Paint)
7. Copy the edited image
8. Return to this software, drag selection box to target position
9. Press `Ctrl + V` or click "Paste Region"
10. Check the result (can hide selection box for better view)
11. Click "OK" to commit the paste
12. Repeat steps 4-11 for other areas
13. Use "Quick Save" to save the result

### Batch Processing Workflow
1. Open the first image
2. Copy the desired region
3. Paste and commit at multiple positions
4. Quick Save
5. Drag the next image to auto-load
6. Repeat processing

## Keyboard Shortcuts

| Shortcut | Function |
|----------|----------|
| `Ctrl + C` | Copy selected region |
| `Ctrl + V` | Paste to selection position |
| Left Mouse Drag | Move selection box |
| Right Mouse Drag | Pan image |

## System Requirements

- Windows Operating System
- Python 3.10 or higher
- Required packages:
  - Pillow (image processing)
  - pywin32 (clipboard support)
  - windnd (drag & drop support)

## Installation & Execution

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run the Program
```bash
python main.py
```

Or simply run `run.bat`

## Interface Description

### Sidebar (Top to Bottom)
1. **Controls**: Open/Close image
2. **Zoom**: Zoom controls
3. **Selection Size**: Selection box size settings
4. **Actions**: Copy/Paste operations
5. **Save Options**: Save settings and buttons
6. **View Options**: Display options
7. **Status Bar**: Operation messages (bottom)

### Main Canvas
- Display image content
- Red frame: Selection area (can be hidden)
- Supports zoom and pan

## Technical Features

- **Remember Selection Position**: Automatically align to original copy position when pasting
- **Auto Resize**: Pasted images automatically adjust to selection box size
- **Non-destructive Editing**: Pasted content is a separate layer, adjustable before committing
- **High-quality Scaling**: Uses Lanczos algorithm to ensure scaling quality
- **Format Preservation**: Quick Save automatically maintains original image format

## Notes

- Pasted images will be automatically resized to selection box dimensions, which may affect aspect ratio
- After clicking OK, pasted content is permanently merged and cannot be undone
- Quick Save will overwrite files with the same `_r` filename
- It's recommended to backup important images before processing

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

> [!NOTE]
> This software was created with AI assistance. The code is provided as-is for educational and practical purposes.

> [!WARNING]
> **The author (noob) assumes NO responsibility or liability for:**
> - Any data loss, file corruption, or damages resulting from the use of this software
> - Any bugs, errors, or unexpected behavior
> - Any consequences of using this software in production environments
> 
> **USE AT YOUR OWN RISK.**

> [!CAUTION]
> - **Quick Save will overwrite files** with the `_r` suffix. Always backup important images before processing.
> - **Committed pastes cannot be undone**. Make sure to verify your edits before clicking OK.
> - **Image resizing may affect quality**. Pasted images are automatically resized to match the selection box dimensions.

**Recommended Safety Practices:**
- Always keep backups of original images
- Test the software with non-critical files first
- Verify results before saving over important files


---

[繁體中文版說明文件](README_zh-TW.md)
