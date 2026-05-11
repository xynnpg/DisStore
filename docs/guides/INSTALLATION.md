# Installation & Configuration Guide

**Table of Contents:**
- [System Requirements](#system-requirements)
- [Installation Steps](#installation-steps)
- [Configuration](#configuration)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

## System Requirements

### Minimum Requirements

| Requirement | Details |
|-------------|---------|
| **OS** | Windows 10+, Ubuntu 18.04+, macOS 10.14+ |
| **Python** | 3.10 or higher |
| **RAM** | 512 MB minimum, 2 GB recommended |
| **Disk** | 500 MB for installation + dependencies |
| **Network** | Internet connection for Discord API |

### Required Accounts & Keys

1. **Discord Account** - Free account to create a server
2. **Discord Bot Token** - Created in [Discord Developer Portal](https://discord.com/developers/applications)
3. **Discord Guild/Server ID** - Your server where files will be stored
4. **Master Encryption Key** - 32+ character string you generate

### Optional Dependencies

- **Rich Library** - For enhanced terminal UI (auto-installed)
- **PySide6** - For graphical interface (auto-installed)

## Installation Steps

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/DisStore.git
cd DisStore
```

### Step 2: Create Python Virtual Environment (Recommended)

```bash
# Linux/macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
# Linux/macOS
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

# Windows
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**Dependencies Installed:**
- `discord.py` - Discord API
- `requests` - HTTP library
- `cryptography` - Encryption utilities
- `pydantic` - Data validation
- `rich` - Terminal UI
- `PySide6` - Graphical interface
- `python-dotenv` - Environment variable management

### Step 4: Verify Installation

```bash
# Check Python version
python3 --version      # Should show 3.10+

# Check required packages
python3 -c "import discord, requests, cryptography, rich, PySide6"
# Should complete without errors
```

## Configuration

### Step 1: Create Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application"
3. Name your application (e.g., "DisStore")
4. Go to "Bot" section → Click "Add Bot"
5. Under "TOKEN" section, click "Copy" (this is your `DISCORD_TOKEN`)
6. Go to "OAuth2" → "URL Generator"
7. Select scopes: `bot`
8. Select permissions: `Send Messages`, `Read Messages/View Channels`, `Manage Messages`, `Read Message History`, `Manage Channels`, `Manage Guild`
9. Copy the generated URL and open in browser to invite bot to your server

### Step 2: Create Discord Server

If you don't have one:
1. Open Discord
2. Click "+" icon to create new server
3. Name your server (e.g., "DisStore Vault")
4. Invite the bot you created above to this server

### Step 3: Get Your Guild ID

1. Open Discord
2. Enable "Developer Mode" (User Settings → App Settings → Advanced → Developer Mode)
3. Right-click your server name
4. Select "Copy Server ID" (this is your `DISCORD_GUILD_ID`)

### Step 4: Create Master Encryption Key

Generate a strong master key (32+ characters):

```bash
# Linux/macOS
python3 -c "import secrets; print(secrets.token_hex(32))"

# Windows
python -c "import secrets; print(secrets.token_hex(32))"
```

This generates a random 64-character hex string.

### Step 5: Create .env File

Create a file named `.env` in the DisStore root directory:

```env
# Discord Configuration
DISCORD_TOKEN=your_bot_token_here
DISCORD_GUILD_ID=your_guild_id_here

# Encryption
DISSTORE_MASTER_KEY=your_generated_master_key_here

# Storage Configuration
DISSTORE_INDEX_CHANNEL=disstore-index
DISSTORE_MAX_USERS=50
DISSTORE_CHUNK_SIZE=1500

# Optional: Development Settings
DISSTORE_HARD_CLEAR=0
```

### Configuration Details

| Variable | Purpose | Valid Range | Default | Example |
|----------|---------|-------------|---------|---------|
| `DISCORD_TOKEN` | Bot authentication token | Any valid token | **Required** | `MzI4NTIyNDU3Nj...` |
| `DISCORD_GUILD_ID` | Discord server/guild ID | 1-19 digits | **Required** | `1234567890` |
| `DISSTORE_MASTER_KEY` | Master encryption key for index | 32+ characters | **Required** | `a1b2c3d4e5f6...` |
| `DISSTORE_INDEX_CHANNEL` | Channel name for user index | Any valid name | `disstore-index` | `my-index` |
| `DISSTORE_MAX_USERS` | Maximum concurrent users | 1-50 | 50 | `20` |
| `DISSTORE_CHUNK_SIZE` | File fragment size in bytes | 100-1800 | 1500 | `1024` |
| `DISSTORE_HARD_CLEAR` | Clear entire TTY on redraw | 0 or 1 | 0 | `1` |

### Generated Directories

The application automatically creates these directories on first run:

```
DisStore/
├── .temp/              # Temporary files during processing
├── .state/             # Local session and cached credentials
├── downloaded/         # Downloaded files
└── .env                # Configuration file (DO NOT COMMIT)
```

**Important:** Add `.env` to `.gitignore` to prevent committing secrets!

```bash
echo ".env" >> .gitignore
```

## Verification

### Test Discord Connection

```bash
python3 -c "
from src.cfg import Cfg
from src.disc import DiscApi

cfg = Cfg()
api = DiscApi(cfg)
print('✓ Configuration loaded')
print('✓ Discord API initialized')
print(f'✓ Master key configured: {cfg.master_key[:10]}...')
"
```

### Test CLI

```bash
python3 -m cli.main
# Should show main menu
```

### Test GUI

```bash
python3 gui/main.py
# Should open graphical window
```

## Troubleshooting

### Installation Issues

#### "Python 3.10+ not found"

```bash
# Check Python version
python3 --version

# If not installed:
# - Windows: Download from python.org, add to PATH
# - macOS: brew install python@3.10
# - Linux: apt install python3.10
```

#### "pip: command not found"

```bash
# Verify pip is available
python3 -m pip --version

# If not available:
python3 -m ensurepip --upgrade
```

#### Dependency Installation Fails

```bash
# Try upgrading pip first
python3 -m pip install --upgrade pip setuptools wheel

# Then retry
python3 -m pip install -r requirements.txt

# If specific package fails, try installing individually
python3 -m pip install discord.py
python3 -m pip install cryptography  # May require build tools
```

### Configuration Issues

#### "Discord token is invalid"

- Verify token is copied correctly from Developer Portal
- Bot token should start with a letter or number, not a special character
- If unsure, regenerate token in Developer Portal

#### "Guild ID not found"

1. Ensure bot is invited to the server
2. Verify Guild ID is correct (right-click server → Copy Server ID)
3. Guild ID should be 18-20 digits
4. Ensure bot has permission to read/send messages

#### "Master key is too short"

Master key must be **at least 32 characters**. Generate a new one:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

#### "Index channel creation failed"

- Verify bot has "Manage Channels" permission in server
- Ensure channel name matches `DISSTORE_INDEX_CHANNEL` setting
- Check server doesn't exceed channel limit

### Runtime Issues

#### "CLI won't start - not a TTY"

CLI requires a real terminal. Try:
- Run from native terminal (not IDE)
- Use GUI instead: `python3 gui/main.py`

#### "Connection timeout to Discord"

- Check internet connection
- Verify Discord servers are accessible (not blocked by firewall)
- Check rate limiting: wait a minute and try again

#### "Cryptography import error"

```bash
# Install build tools (required for cryptography)
# Linux: sudo apt install python3-dev libssl-dev
# macOS: xcode-select --install
# Windows: Install Visual Studio Build Tools

# Then retry
python3 -m pip install --force-reinstall cryptography
```

### Performance Issues

#### Slow file uploads/downloads

- Check internet connection speed
- Reduce `DISSTORE_CHUNK_SIZE` to 500-1000 for unstable networks
- Increase `DISSTORE_CHUNK_SIZE` to 1800 for fast networks
- Check Discord API rate limits (wait between operations)

#### High memory usage

- Reduce `DISSTORE_CHUNK_SIZE` to process smaller chunks
- Close other applications
- Restart the application

## Security Checklist

Before using DisStore with important files:

- [ ] `.env` file is in `.gitignore`
- [ ] Master key is backed up in secure location
- [ ] Discord bot token is kept secret (never commit to git)
- [ ] Strong password chosen for user accounts
- [ ] Backup local `.state/` directory with encrypted credentials
- [ ] Discord server is private and only accessible by you
- [ ] Regular backups of important files maintained locally

---

**Next Steps:**
- [User Guide](USER_GUIDE.md) - Learn how to use DisStore
- [API Reference](../api/API_REFERENCE.md) - Detailed module documentation
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues and solutions
