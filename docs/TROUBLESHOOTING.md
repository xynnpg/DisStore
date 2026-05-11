# Troubleshooting Guide

**Table of Contents:**
- [Common Errors](#common-errors)
- [Connection Issues](#connection-issues)
- [Encryption & Security](#encryption--security)
- [Performance Problems](#performance-problems)
- [Getting Help](#getting-help)

---

## Common Errors

### "ModuleNotFoundError: No module named 'discord'"

**Cause:** Discord.py not installed

**Solution:**
```bash
pip install discord.py
# Or reinstall all dependencies
pip install -r requirements.txt
```

### "ImportError: cannot import name 'Cfg' from 'src.cfg'"

**Cause:** Module path or import issue

**Solution:**
```bash
# Ensure you're in DisStore root directory
pwd  # Should show /path/to/DisStore

# Try importing directly
python -c "from src.cfg import Cfg; print('OK')"

# If still fails, reinstall
pip install -e .
```

### "FileNotFoundError: .env file not found"

**Cause:** Configuration file missing

**Solution:**
```bash
# Create .env in DisStore root
cat > .env << EOF
DISCORD_TOKEN=your_bot_token
DISCORD_GUILD_ID=your_guild_id
DISSTORE_MASTER_KEY=your_master_key
DISSTORE_INDEX_CHANNEL=disstore-index
DISSTORE_MAX_USERS=50
DISSTORE_CHUNK_SIZE=1500
EOF
```

### "ValueError: Invalid DISCORD_TOKEN format"

**Cause:** Token format incorrect

**Solution:**
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Regenerate bot token (copy immediately)
3. Paste into `.env`
4. Restart application

---

## Connection Issues

### "ConnectionError: Failed to connect to Discord"

**Causes:**
- Internet connection down
- Discord servers offline
- Firewall blocking Discord
- Bot token invalid or revoked

**Solutions:**
```bash
# Test internet connection
ping discord.com

# Check if Discord API is reachable
curl -I https://discord.com/api/v10/

# Verify token is valid
python -c "
import os
from dotenv import load_dotenv
load_dotenv()
token = os.getenv('DISCORD_TOKEN')
print(f'Token format: {token[:20]}...')
print('Token looks valid' if len(token) > 50 else 'Token seems too short')
"

# Try waiting and retrying
# Discord may have rate limits - wait 60 seconds
```

### "TimeoutError: request took too long"

**Cause:** Slow network or Discord unresponsiveness

**Solution:**
```bash
# Check internet speed
# 1. Try on different network
# 2. Reduce DISSTORE_CHUNK_SIZE in .env (e.g., 500)
# 3. Wait 30 seconds and retry

# In .env:
DISSTORE_CHUNK_SIZE=500
```

### "HTTPError 403: Forbidden"

**Cause:** Bot lacks permissions in Discord server

**Solution:**
1. Go to Discord Developer Portal
2. Select application → OAuth2 → URL Generator
3. Select scopes: `bot`
4. Select permissions:
   - `Send Messages`
   - `Read Messages/View Channels`
   - `Manage Messages`
   - `Read Message History`
   - `Manage Channels`
5. Use generated URL to re-invite bot
6. Restart DisStore

### "HTTPError 404: Not Found"

**Cause:** Guild ID wrong or bot not in server

**Solution:**
```bash
# Verify Guild ID
# 1. Enable Developer Mode in Discord
# 2. Right-click server name
# 3. Select "Copy Server ID"
# 4. Paste into DISCORD_GUILD_ID in .env

# Verify bot is in server
# 1. Go to Discord Developer Portal
# 2. Check "OAuth2 URL" and reinvite bot
# 3. Confirm bot appears in server member list
```

---

## Encryption & Security

### "ParolaIncorecta: Incorrect password during login"

**Cause:** Wrong password entered

**Solution:**
- Ensure Caps Lock is off
- Check for typos
- Passwords are case-sensitive
- If forgotten:
  ```bash
  # Create new account with different username
  # Old account files still accessible if you remember that password
  ```

### "DecryptionFailed: Unable to decrypt file"

**Cause:** Wrong encryption password for file

**Solution:**
1. Verify you're using correct password
2. Different from account password?
3. If lost:
   ```bash
   # File cannot be recovered
   # Re-upload with password you'll remember
   # Delete broken file from remote storage
   ```

### "AuthenticationError: Master key invalid"

**Cause:** `DISSTORE_MASTER_KEY` incorrect

**Solution:**
```bash
# Regenerate master key
python -c "import secrets; print(secrets.token_hex(32))"

# Update .env
DISSTORE_MASTER_KEY=<newly_generated_key>

# Note: Changing master key renders existing index inaccessible
# Consider this a password reset that affects ALL users
```

### "IntegrityError: Checksum verification failed"

**Cause:** File corrupted during upload/download

**Solution:**
1. **Re-download the file:**
   ```bash
   # First attempt failed, try again
   # Checksum verified on each download
   ```

2. **Re-upload if error persists:**
   ```bash
   # Delete corrupted file (remote)
   # Verify original local file is not corrupted
   # Re-upload with new password
   ```

3. **Increase chunk size:**
   ```bash
   # In .env, try larger chunks
   DISSTORE_CHUNK_SIZE=1800
   ```

---

## Performance Problems

### Slow File Uploads

**Causes:**
- Slow internet connection
- Discord API rate limiting
- Large file size
- Small chunk size (too many messages)

**Solutions:**
```bash
# 1. Check internet speed
# 2. Wait 30-60 seconds for rate limit reset
# 3. Increase DISSTORE_CHUNK_SIZE in .env
DISSTORE_CHUNK_SIZE=1800

# 4. Try uploading smaller file first
# 5. Close other network applications
# 6. Try during off-peak hours (fewer servers using Discord)
```

### Slow File Downloads

**Causes:**
- Same as uploads
- Slow disk I/O
- Many fragments to retrieve

**Solutions:**
```bash
# 1. Check internet connection
# 2. Verify disk has space:
df -h  # Linux/macOS
dir    # Windows

# 3. Try smaller file first
# 4. Use SSD if available (faster I/O)
# 5. Close Discord client (reduces bandwidth competition)
```

### High Memory Usage

**Cause:** Large files loaded entirely into memory

**Solution:**
```bash
# Reduce chunk size (load fewer chunks at once)
DISSTORE_CHUNK_SIZE=500

# Upload smaller files (<500 MB)
# Close other applications
# Restart system if needed
```

### CLI/GUI Very Slow or Unresponsive

**Causes:**
- System resource shortage
- Discord API throttling
- Terminal rendering slowdown

**Solutions:**
```bash
# 1. Close other applications
# 2. Restart DisStore application
# 3. Try non-Rich CLI (no colors):
export DISSTORE_NO_RICH=1
python -m cli.main

# 4. Update Python and libraries:
pip install --upgrade -r requirements.txt

# 5. Try GUI instead of CLI (or vice versa)
```

---

## Getting Help

### Before Reporting Issues

- [ ] Read this troubleshooting guide
- [ ] Check [Installation Guide](guides/INSTALLATION.md)
- [ ] Verify `.env` configuration
- [ ] Test with simple file first
- [ ] Check internet connection
- [ ] Try waiting 30 seconds (rate limits)
- [ ] Clear `.temp/` folder and restart:
  ```bash
  rm -rf .temp/
  python -m cli.main
  ```

### Creating Issue Report

**Good issue report includes:**
```markdown
## Error: [Error message]

**Environment:**
- OS: [Windows/Linux/macOS]
- Python: [version]
- DisStore: [version]

**Steps to Reproduce:**
1. ...
2. ...
3. ...

**Expected Behavior:**
[What should happen]

**Actual Behavior:**
[What actually happens]

**Error Message:**
[Full error traceback]

**Logs:**
[Relevant log output]
```

### Debug Logging

Enable debug logging to get more information:

```python
# In your script
import logging
logging.basicConfig(level=logging.DEBUG)

# Or via environment
export LOG_LEVEL=DEBUG
python -m cli.main
```

### Contact & Support

- **GitHub Issues:** Report bugs on GitHub
- **Discussions:** Ask questions in Discussions tab
- **Discord:** (if available) Join community server
- **Email:** For sensitive security issues

---

**Additional Resources:**
- [Installation Guide](guides/INSTALLATION.md)
- [User Guide](guides/USER_GUIDE.md)
- [Architecture](ARCHITECTURE.md)
- [API Reference](api/API_REFERENCE.md)
