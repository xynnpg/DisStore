# User Guide & Workflows

This guide walks you through every feature of DisStore step-by-step.

**Table of Contents:**
- [CLI vs GUI](#cli-vs-gui)
- [Authentication Workflows](#authentication-workflows)
- [File Operations](#file-operations)
- [Session Management](#session-management)
- [Tips & Best Practices](#tips--best-practices)

---

## CLI vs GUI

### When to Use CLI (Terminal)

✅ **Advantages:**
- Works on any system without GUI libraries
- Keyboard-driven workflows
- SSH-friendly for remote systems
- Minimal resource usage

**Launch:**
```bash
python3 -m cli.main
```

### When to Use GUI (Graphical)

✅ **Advantages:**
- Visual file browser
- Drag-and-drop uploads
- Easy navigation with mouse
- Better for casual users

**Launch:**
```bash
python3 gui/main.py
```

---

## Authentication Workflows

### Sign Up (Create New Account)

#### CLI Process

1. Run: `python3 -m cli.main`
2. Select option: **[S] Sign Up**
3. Enter new username (alphanumeric, no spaces)
4. Enter strong password (8+ characters recommended)
5. Confirm password
6. ✓ Account created and saved locally

#### GUI Process

1. Run: `python3 gui/main.py`
2. Click **"Sign Up"** tab
3. Enter username and password
4. Click **"Create Account"**
5. ✓ Account created and main window opens

**Tips:**
- Choose a strong password (mix uppercase, lowercase, numbers, symbols)
- Username is stored locally and in encrypted Discord index
- Each username gets its own encrypted storage channel

### Login (Access Existing Account)

#### CLI Process

1. Run: `python3 -m cli.main`
2. Select option: **[L] Login**
3. Enter your username
4. Enter your password
5. ✓ Logged in, previous session restored

#### GUI Process

1. Run: `python3 gui/main.py`
2. Click **"Login"** tab
3. Enter username and password
4. Click **"Login"**
5. ✓ Main window opens with your files

**Session Caching:**
- Last used credentials are cached locally (encrypted)
- Restart without entering credentials: select **[Auto-Login]** or just start the app
- To switch accounts, select **[Logout]** first

### Wrong Password or Username

**Error: "Username not found"**
- Create account first with [Sign Up]
- Check username spelling (case-insensitive)

**Error: "Incorrect password"**
- Password is case-sensitive
- Click **"Forgot Password"** → Create new account with different username
  *(Note: No password recovery; create new account)*

---

## File Operations

### Upload a File

#### CLI Upload Process

```
1. Login/Sign Up
2. Main Menu → [U] Upload
3. Enter file path: /home/user/documents/photo.jpg
4. Enter encryption password (different from account password)
5. Confirm password
6. ✓ File uploading... [████████] 100%
7. File stored with ID: abc123def456
```

#### GUI Upload Process

```
1. Login
2. Click [Upload File] button
3. Browse and select file
4. Enter encryption password
5. Click [Upload]
6. ✓ Progress bar shows status
7. File appears in your file list
```

**Encryption Password:**
- Can be different from account password
- Used to encrypt this specific file
- You must remember it to download the file

**File Size Limits:**
- No hard limit; files fragmented automatically
- Discord message limits (~100 million messages per server)
- Practical limit: 100s of GB depending on chunk size

**What Happens:**
1. File read from disk
2. Encrypted with your password (AES-256-GCM)
3. Split into chunks (default 1500 bytes)
4. Each chunk uploaded as Discord message
5. Metadata (name, size, checksum) stored encrypted
6. File ID generated for retrieval

### Download a File

#### CLI Download Process

```
1. Login
2. Main Menu → [D] Download or [L] List
3. List shows all your files:
   [1] photo.jpg (2.3 MB) - 2024-01-15
   [2] backup.zip (45.5 MB) - 2024-01-10
4. Select file: 1
5. Enter encryption password (same as upload)
6. Confirm password
7. ✓ File downloading... [████████] 100%
8. File saved to: downloaded/photo.jpg
```

#### GUI Download Process

```
1. Login
2. Your file list shows all stored files
3. Click on file
4. Click [Download]
5. Enter encryption password
6. Click [Confirm]
7. ✓ Progress shows download status
8. File appears in downloaded/ folder
```

**What Happens:**
1. Metadata retrieved from Discord
2. All file fragments fetched from Discord
3. Fragments reassembled in correct order
4. Decrypted with your password
5. SHA-256 checksum verified
6. File written to `downloaded/` folder

**Error: "Wrong password"**
- Password must be exactly what was used at upload
- Check Caps Lock
- Regenerate from backups if lost

**Error: "Checksum verification failed"**
- File may be corrupted during upload
- Try downloading again
- If persistent, file may be unrecoverable

### List Files

#### CLI List Process

```
Main Menu → [L] List

Your Files:
┌─────────────────────────────────────┐
│ ID        │ Name    │ Size │ Date   │
├─────────────────────────────────────┤
│ abc123    │ photo.j │ 2.3M │ Jan 15 │
│ def456    │ backup. │ 45.5 │ Jan 10 │
│ ghi789    │ music.m │ 150  │ Jan 08 │
└─────────────────────────────────────┘

[↑↓] Navigate | [D] Download | [X] Delete | [Q] Back
```

#### GUI List

- Main window shows all files in table
- Sort by name, size, or date
- Double-click to download
- Right-click for context menu

### Delete a File (Remote)

#### CLI Delete Process

```
List → Select file
Main Menu → [X] Delete

WARNING: This will permanently delete:
  photo.jpg (2.3 MB)

Are you sure? [Y/N]: Y

✓ File deleted from Discord
```

#### GUI Delete Process

```
1. Right-click file in list
2. Select [Delete]
3. Confirm deletion
4. ✓ File removed from Discord and list
```

**What Gets Deleted:**
- All file fragments from Discord patch channel
- File metadata from Discord meta channel
- File cannot be recovered

**What Stays:**
- Local `downloaded/` folder copies (if downloaded)
- No automatic cleanup of local copies

---

## Session Management

### Local Credential Caching

DisStore caches your credentials locally so you don't need to type password every time.

**How It Works:**
1. First login: credentials encrypted and saved to `.state/session.enc`
2. Next startup: auto-loads credentials (if auto-login enabled)
3. Logout: clears session cache

**Changing Credentials:**
```
[Q] Logout
Create new account with new username/password
Or: Edit .state/session.enc (encrypted)
```

### Switching Between Accounts

1. Logout: `[Q] Logout` or close and restart
2. On next start, select different username
3. Different files/storage per account

### Session Timeout

- Sessions persist while app is running
- Auto-logout after 30 minutes of inactivity (optional)
- Manual logout: `[Q] Logout`

---

## Tips & Best Practices

### Security Best Practices

1. **Strong Passwords**
   - Use 12+ characters
   - Mix uppercase, lowercase, numbers, symbols
   - Don't use dictionary words
   - Example: `Tr0pic@lThund3r!`

2. **Password Backup**
   - Write down passwords in secure location
   - No password recovery if forgotten
   - Create new account to restore access

3. **Master Key**
   - Backup your `DISSTORE_MASTER_KEY`
   - Store separately from other credentials
   - Losing it means rebuilding account index

4. **Discord Security**
   - Keep bot token secret (in `.env`)
   - Don't share server invite links
   - Regular backups of local `.state/`

### File Upload Tips

1. **Large Files**
   - Split into smaller files before upload if possible
   - Upload during off-peak hours to avoid rate limiting
   - Check internet stability

2. **Multiple Files**
   - Upload one at a time for best performance
   - CLI supports batch operations

3. **Encryption Passwords**
   - Use different passwords for different file categories
   - Keep list of which password goes with which file
   - Strong encryption password (different from account password)

### File Download Tips

1. **Verification**
   - Checksum automatically verified on download
   - If verification fails, re-upload file
   - Check local disk space before downloading large files

2. **Performance**
   - Download to SSD for faster process
   - Close other applications
   - Ensure stable internet connection

### Troubleshooting Common Issues

**"My file won't upload"**
- Check internet connection
- Verify Discord bot has permissions
- Try smaller file first
- Check rate limiting (wait 30 seconds)

**"Downloaded file is corrupted"**
- File may have been corrupted during upload
- Try uploading and downloading again
- Verify original file on source

**"Session keeps logging out"**
- Check `.state/session.enc` permissions
- Restart app to reload session
- Create new account if cache is corrupt

**"Slow uploads/downloads"**
- Reduce `DISSTORE_CHUNK_SIZE` in `.env`
- Check internet speed
- Close other applications
- Check Discord API rate limits

---

**Next Steps:**
- [Cryptography Details](CRYPTOGRAPHY.md) - Understand encryption
- [API Reference](../api/API_REFERENCE.md) - Programmatic usage
- [Examples](../examples/README.md) - Code samples
