# DisStore

DisStore is a Python-based Discord file storage tool. It uses a Discord guild as the backing store for encrypted file metadata and file fragments, then reconstructs downloads locally when needed.

The codebase is split into two main surfaces:

- `src/`: the storage, auth, crypto, and Discord API logic
- `cli/`: the terminal UI that drives signup, login, upload, download, and remote delete flows

## What it does

- Creates and reuses a Discord-backed index for user accounts
- Stores file metadata and file fragments in dedicated Discord channels
- Encrypts stored values before sending them to Discord
- Supports upload, download, and remote delete operations
- Keeps a local remembered-login file so the CLI can resume the last session

## Requirements

- Python 3.10+
- A Discord bot token with access to the target guild
- A guild ID
- A master key used to encrypt the account index
- Optional: `rich` for the enhanced terminal UI

## Install

```bash
python -m pip install -r requirements.txt
```

## Configure

Create a `.env` file at the repository root:

```env
DISCORD_TOKEN=your_bot_token
DISCORD_GUILD_ID=your_guild_id
DISSTORE_MASTER_KEY=your_master_key
DISSTORE_INDEX_CHANNEL=disstore-index
DISSTORE_MAX_USERS=50
DISSTORE_CHUNK_SIZE=1500
```

Notes:

- `DISSTORE_INDEX_CHANNEL` defaults to `disstore-index`
- `DISSTORE_MAX_USERS` must stay between `1` and `50`
- `DISSTORE_CHUNK_SIZE` must stay between `100` and `1800`
- `src/cfg.py` creates the local runtime folders automatically when config loads:
  - `.temp/`
  - `downloaded/`
  - `.state/`

## Run

For platform-specific launch commands, see [RUNNING.md](RUNNING.md).

The interactive CLI entrypoint is:

```bash
python -m cli.main
```

The CLI expects a real terminal session. It will refuse to start outside a TTY.

## CLI interface highlights

- Multi-tool style layout with large ASCII branding
- Minimal monochrome visual design focused on readability
- Keyboard-first interaction (`↑↓`, `k/j`, `Enter`, `Esc`) plus typed aliases/codes
- Dashboard-like menu framing and clearer action/help hints
- Consistent monochrome loading, empty-state, and metadata table surfaces
- Page and view changes redraw in place by default (set `DISSTORE_HARD_CLEAR=1` for classic full clear/CLS behavior)
- Plain-text fallback remains available when rich UI support is not active

## Main workflows

### Sign up

Create a new user account tied to the Discord-backed index. The CLI stores the username and password locally so it can reuse the session later.

### Login

Authenticate against the stored Discord index and reopen the previous user session.

### Upload

Pick a local file, encrypt it, split it into fragments, and send the fragments to Discord.

### List files

Show the metadata currently stored for the signed-in user.

### Download

Rebuild a file from its stored fragments and write it into `downloaded/`.

### Remote delete

Remove a stored file from Discord after confirmation.

## Tests

The repository uses `unittest`-style tests. Run them with:

```bash
python -m unittest discover -s tests
```

## Project layout

| Path | Purpose |
| --- | --- |
| `src/auth.py` | Signup and login flows |
| `src/stoc.py` | File upload/download/storage logic |
| `src/disc.py` | Discord API wrapper |
| `src/cript.py` | Encryption helpers |
| `src/cfg.py` | Environment-based configuration |
| `cli/main.py` | CLI entrypoint |
| `cli/ui.py` | Terminal UI helpers |

## Runtime files

The app creates local runtime data while it runs. These files should not be committed:

- `.temp/`
- `downloaded/`
- `.state/`
- `.env`

