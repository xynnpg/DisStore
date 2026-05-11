# GUI Reference

The DisStore graphical interface is built with [PySide6 (Qt)](https://doc.qt.io/qtforpython). It provides a mouse-driven alternative to the CLI with a visual file browser, progress bars, and drag-and-drop support.

**Table of Contents:**
- [Launching the GUI](#launching-the-gui)
- [Window Overview](#window-overview)
- [Authentication](#authentication)
- [Main Window](#main-window)
- [File Operations](#file-operations)
- [Dialogs](#dialogs)
- [Keyboard Shortcuts](#keyboard-shortcuts)

---

## Launching the GUI

**Linux / macOS:**
```bash
python3 gui/main.py
```

**Windows:**
```powershell
python gui\main.py
```

**Requirements:**
- Python 3.10+
- PySide6 installed (`pip install PySide6`)
- `.env` file present in the project root
- Display server available (Wayland / X11 / Windows)

---

## Window Overview

The GUI consists of three main areas:

```
┌──────────────────────────────────────────────────────┐
│  DisStore                                    [─][□][×]│
├────────────────────────┬─────────────────────────────┤
│                        │                             │
│   File List Panel      │   File Details Panel        │
│                        │                             │
│   Name  │ Size │ Date  │   Name:   backup.zip        │
│   ──────┼──────┼────── │   Size:   45.5 MB           │
│   file1 │ 2MB  │ May 1 │   Date:   2026-05-03        │
│   file2 │ 45MB │ May 3 │   ID:     def456ghi         │
│                        │                             │
├────────────────────────┴─────────────────────────────┤
│  [Upload]  [Download]  [Delete]  [Refresh]  [Logout] │
└──────────────────────────────────────────────────────┘
```

| Panel | Description |
|-------|-------------|
| **File List Panel** | Table of all files stored under your account |
| **File Details Panel** | Metadata for the currently selected file |
| **Toolbar** | Main action buttons |

---

## Authentication

### Login Window

Shown at startup unless a valid session cache exists.

```
┌──────────────────────────┐
│        DisStore          │
├──────────────────────────┤
│  Username: [__________]  │
│  Password: [__________]  │
│                          │
│  [Login]   [Sign Up]     │
└──────────────────────────┘
```

- **Login** — Authenticate with existing account
- **Sign Up** — Switch to account creation form

If a session cache is found in `.state/session.enc`, the app attempts auto-login and opens the main window directly.

### Sign Up Window

```
┌──────────────────────────┐
│       Create Account     │
├──────────────────────────┤
│  Username: [__________]  │
│  Password: [__________]  │
│  Confirm:  [__________]  │
│                          │
│  [Create Account] [Back] │
└──────────────────────────┘
```

- Username: alphanumeric, 3–32 characters
- Passwords must match
- On success: account created and main window opens

---

## Main Window

### File List Panel

Displays all files stored under your account in a sortable table:

| Column | Description |
|--------|-------------|
| **Name** | Original filename |
| **Size** | File size (human-readable) |
| **Uploaded** | Upload timestamp |
| **ID** | Unique file identifier |

**Interactions:**
- Click a row to select a file and show its details
- Double-click to open the Download dialog
- Right-click for context menu (Download / Delete)
- Click column header to sort

### File Details Panel

Shows metadata for the selected file:
- Full filename
- Size in bytes and human-readable form
- Upload date and time
- File ID (for programmatic use)
- SHA-256 checksum

### Toolbar

| Button | Shortcut | Action |
|--------|----------|--------|
| **Upload** | `Ctrl+U` | Open Upload dialog |
| **Download** | `Ctrl+D` | Download selected file |
| **Delete** | `Del` | Delete selected file |
| **Refresh** | `F5` | Reload file list from Discord |
| **Logout** | `Ctrl+L` | Clear session and return to login |

---

## File Operations

### Uploading a File

1. Click **[Upload]** or press `Ctrl+U`
2. A file picker opens — select your file
3. Enter encryption password in the dialog
4. Click **[Upload]**
5. Progress bar fills as fragments are sent to Discord
6. On success: file appears in the list

```
┌──────────────────────────────────┐
│           Upload File            │
├──────────────────────────────────┤
│  File: /home/user/backup.zip     │
│                                  │
│  Encryption password: [________] │
│  Confirm password:    [________] │
│                                  │
│  [Browse...]   [Upload]  [Cancel]│
├──────────────────────────────────┤
│  ████████████████████░░░░  80%   │
└──────────────────────────────────┘
```

**Drag and Drop:** You can drag a file from your file manager directly onto the File List Panel to start an upload.

### Downloading a File

1. Select a file in the list
2. Click **[Download]** or press `Ctrl+D` (or double-click the file)
3. Enter the encryption password used at upload
4. Click **[Download]**
5. Progress bar fills as fragments are retrieved
6. On success: file saved to `downloaded/`

```
┌──────────────────────────────────┐
│          Download File           │
├──────────────────────────────────┤
│  File: backup.zip (45.5 MB)      │
│                                  │
│  Encryption password: [________] │
│                                  │
│  [Download]             [Cancel] │
├──────────────────────────────────┤
│  ████████████████████░░░░  80%   │
└──────────────────────────────────┘
```

### Deleting a File

1. Select a file in the list
2. Click **[Delete]** or press `Del`
3. Confirm the deletion in the dialog

```
┌──────────────────────────────────┐
│  Delete File                     │
├──────────────────────────────────┤
│  Permanently delete:             │
│    backup.zip (45.5 MB)          │
│                                  │
│  This action cannot be undone.   │
│                                  │
│  [Delete]               [Cancel] │
└──────────────────────────────────┘
```

- All fragments and metadata are removed from Discord
- Local copies in `downloaded/` are not affected

---

## Dialogs

| Dialog | Trigger | Purpose |
|--------|---------|---------|
| **Upload** | [Upload] button or drag-and-drop | Select file, enter password, start upload |
| **Download** | [Download] or double-click | Enter password, start download |
| **Delete Confirmation** | [Delete] or `Del` key | Confirm permanent deletion |
| **Error** | Any failure | Shows error message with details |
| **About** | Help menu → About | Version and license info |

### Error Dialog

```
┌──────────────────────────────────┐
│  Error                           │
├──────────────────────────────────┤
│  ⚠ Incorrect encryption password │
│                                  │
│  The file could not be           │
│  decrypted. Check your password  │
│  and try again.                  │
│                                  │
│                         [Close]  │
└──────────────────────────────────┘
```

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+U` | Upload file |
| `Ctrl+D` | Download selected file |
| `Del` | Delete selected file |
| `F5` | Refresh file list |
| `Ctrl+L` | Logout |
| `Ctrl+Q` | Quit application |
| `↑` / `↓` | Move selection in file list |
| `Enter` | Open Download dialog for selected file |
| `Esc` | Close dialog / cancel operation |

---

**Related:**
- [User Guide](USER_GUIDE.md) - End-to-end workflows with both interfaces
- [CLI Reference](CLI_REFERENCE.md) - Terminal interface reference
- [Troubleshooting](../TROUBLESHOOTING.md) - Common GUI errors
- [Installation Guide](INSTALLATION.md) - Installing PySide6 and dependencies
