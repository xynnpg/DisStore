# CLI Reference

The DisStore terminal interface is powered by [Rich](https://rich.readthedocs.io) and runs entirely inside your terminal. It requires a real TTY — run from a native terminal, not an IDE output pane.

**Table of Contents:**
- [Launching the CLI](#launching-the-cli)
- [Navigation](#navigation)
- [Main Menu](#main-menu)
- [Authentication Screens](#authentication-screens)
- [File Operations](#file-operations)
- [Keyboard Shortcuts](#keyboard-shortcuts)
- [Environment Options](#environment-options)

---

## Launching the CLI

**Linux / macOS:**
```bash
python3 -m cli.main
```

**Windows:**
```powershell
python -m cli.main
```

**Requirements:**
- Python 3.10+
- `.env` file present in the project root
- Real TTY (not an IDE terminal emulator)

---

## Navigation

The CLI uses a menu-driven interface. All navigation is keyboard-only.

| Key | Action |
|-----|--------|
| `↑` / `↓` | Move selection up / down |
| `Enter` | Confirm selection |
| `Esc` or `Q` | Go back / cancel |
| `Ctrl+C` | Force quit |

Text input fields accept standard characters. Press `Enter` to confirm, `Esc` to cancel.

---

## Main Menu

After a successful login, the main menu appears:

```
╔══════════════════════════════╗
║         DisStore             ║
╠══════════════════════════════╣
║  [U] Upload File             ║
║  [D] Download File           ║
║  [L] List Files              ║
║  [X] Delete File             ║
║  [Q] Logout                  ║
╚══════════════════════════════╝
```

| Option | Key | Description |
|--------|-----|-------------|
| Upload File | `U` | Encrypt and upload a local file to Discord |
| Download File | `D` | Retrieve and decrypt a stored file |
| List Files | `L` | Browse all files stored under your account |
| Delete File | `X` | Permanently remove a file from Discord |
| Logout | `Q` | Clear session and return to auth screen |

---

## Authentication Screens

### Startup Screen

On first run (no cached session), you see:

```
╔══════════════════════════════╗
║         DisStore             ║
╠══════════════════════════════╣
║  [S] Sign Up                 ║
║  [L] Login                   ║
║  [Q] Quit                    ║
╚══════════════════════════════╝
```

If a valid session cache exists in `.state/session.enc`, you are logged in automatically.

### Sign Up

```
Username: █
Password: ████ (hidden)
Confirm:  ████ (hidden)
```

- Username: alphanumeric, 3–32 characters, no spaces
- Password: any characters, minimum 8 characters recommended
- On success: account created and main menu opens

### Login

```
Username: █
Password: ████ (hidden)
```

- On success: session cached and main menu opens
- On failure: error message shown, try again

---

## File Operations

### Upload (`U`)

```
File path: /home/user/documents/file.zip █
Encryption password: ████ (hidden)
Confirm password:    ████ (hidden)

Uploading... [████████████████████] 100%
✓ Stored with ID: abc123def456
```

- **File path:** absolute or relative path to the local file
- **Encryption password:** used only for this file, separate from account password
- File is encrypted and fragmented before upload

### Download (`D`)

```
Your Files:
┌──────────┬──────────────┬────────┬────────────┐
│ ID       │ Name         │ Size   │ Uploaded   │
├──────────┼──────────────┼────────┼────────────┤
│ abc123   │ file.zip     │ 12 MB  │ 2026-05-01 │
│ def456   │ photo.jpg    │ 2.3 MB │ 2026-05-03 │
└──────────┴──────────────┴────────┴────────────┘

Select file [1-2]: █
Encryption password: ████ (hidden)

Downloading... [████████████████████] 100%
✓ Saved to downloaded/file.zip
```

- Use arrow keys or type number to select
- Enter the same password used at upload
- Output is saved to the `downloaded/` directory

### List Files (`L`)

Displays the same file table as Download. From here you can:

| Key | Action |
|-----|--------|
| `↑` / `↓` | Select file |
| `D` | Download selected |
| `X` | Delete selected |
| `Q` | Return to main menu |

### Delete (`X`)

```
WARNING: This will permanently delete:
  file.zip (12 MB)

Are you sure? [Y/N]: █
```

- Type `Y` to confirm, `N` or `Esc` to cancel
- Deletion removes all fragments and metadata from Discord
- Action cannot be undone

---

## Keyboard Shortcuts

| Shortcut | Context | Action |
|----------|---------|--------|
| `↑` / `↓` | Any menu | Move selection |
| `Enter` | Any menu | Confirm |
| `Esc` | Any screen | Back / cancel |
| `Q` | Main menu | Logout |
| `U` | Main menu | Upload |
| `D` | Main menu / list | Download |
| `L` | Main menu | List files |
| `X` | Main menu / list | Delete |
| `Y` / `N` | Confirmation | Confirm / cancel |
| `Ctrl+C` | Anywhere | Force quit |

---

## Environment Options

These variables in `.env` affect CLI behavior:

| Variable | Default | Effect |
|----------|---------|--------|
| `DISSTORE_CHUNK_SIZE` | `1500` | Fragment size in bytes |
| `DISSTORE_MAX_USERS` | `50` | Max accounts per server |
| `DISSTORE_INDEX_CHANNEL` | `disstore-index` | Index channel name |

To disable Rich color output (useful for narrow terminals or logging):
```bash
export DISSTORE_NO_RICH=1
python3 -m cli.main
```

---

**Related:**
- [User Guide](USER_GUIDE.md) - End-to-end workflows
- [GUI Reference](GUI_REFERENCE.md) - Graphical interface walkthrough
- [Troubleshooting](../TROUBLESHOOTING.md) - Common CLI errors
