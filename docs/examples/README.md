# DisStore Code Examples

Complete code samples for common DisStore workflows.

**Examples:**
1. [Basic Setup](#basic-setup)
2. [Signup & Login](#signup--login)
3. [Upload & Download](#upload--download)
4. [Batch Operations](#batch-operations)
5. [Custom Encryption](#custom-encryption)
6. [Error Handling](#error-handling)

---

## Basic Setup

### Initialize DisStore

```python
#!/usr/bin/env python3
"""
Basic DisStore setup and initialization.
"""

from src.cfg import Cfg
from src.app import AppDis

# Load configuration from .env
cfg = Cfg()
print(f"✓ Configuration loaded")
print(f"  - Guild ID: {cfg.guild_id}")
print(f"  - Chunk Size: {cfg.chunk_size} bytes")

# Initialize application
app = AppDis(cfg)
print(f"✓ Application initialized")

# Get services
auth_svc = app.auth_svc()
stoc_svc = app.stoc_svc()
print(f"✓ Services ready")
```

---

## Signup & Login

### Create New Account

```python
#!/usr/bin/env python3
"""
User signup with account creation.
"""

from src.cfg import Cfg
from src.app import AppDis
from src.auth import UtilizatorExista, ParolaIncorecta

cfg = Cfg()
app = AppDis(cfg)
auth_svc = app.auth_svc()

# New user credentials
username = "alice_smith"
password = "MySecurePassword123!"

try:
    # Create account
    user = auth_svc.signup(
        username=username,
        password=password
    )
    print(f"✓ Account created for {user.username}")
    print(f"  - User ID: {user.id_categorie}")
    print(f"  - Created: {user.data_crearii}")
    
except UtilizatorExista:
    print(f"✗ Username '{username}' already exists")
except Exception as e:
    print(f"✗ Error: {e}")
```

### Login to Existing Account

```python
#!/usr/bin/env python3
"""
User login with credential verification.
"""

from src.cfg import Cfg
from src.app import AppDis
from src.auth import ParolaIncorecta, UtilizatorNegasit

cfg = Cfg()
app = AppDis(cfg)
auth_svc = app.auth_svc()

# Login credentials
username = "alice_smith"
password = "MySecurePassword123!"

try:
    # Authenticate
    user = auth_svc.login(
        username=username,
        password=password
    )
    print(f"✓ Login successful for {user.username}")
    print(f"  - User ID: {user.id_categorie}")
    
except ParolaIncorecta:
    print(f"✗ Incorrect password")
except UtilizatorNegasit:
    print(f"✗ User '{username}' not found")
except Exception as e:
    print(f"✗ Error: {e}")
```

---

## Upload & Download

### Upload File

```python
#!/usr/bin/env python3
"""
Upload a file with encryption.
"""

from src.cfg import Cfg
from src.app import AppDis

cfg = Cfg()
app = AppDis(cfg)
stoc_svc = app.stoc_svc()

# Login first (see above)
username = "alice_smith"

# File to upload
local_file = "/path/to/document.pdf"
encryption_password = "FilePassword123!"

try:
    # Upload and encrypt
    file_id = stoc_svc.upload_fisier(
        username=username,
        cale_fisier=local_file,
        parola_criptare=encryption_password
    )
    
    print(f"✓ File uploaded successfully")
    print(f"  - File ID: {file_id}")
    print(f"  - Store this ID for downloading")
    
except FileNotFoundError:
    print(f"✗ File not found: {local_file}")
except Exception as e:
    print(f"✗ Upload failed: {e}")
```

### Download File

```python
#!/usr/bin/env python3
"""
Download and decrypt a file.
"""

from src.cfg import Cfg
from src.app import AppDis

cfg = Cfg()
app = AppDis(cfg)
stoc_svc = app.stoc_svc()

# User who owns the file
username = "alice_smith"
file_id = "file_id_from_upload"
encryption_password = "FilePassword123!"

try:
    # Download and decrypt
    file_data = stoc_svc.download_fisier(
        username=username,
        file_id=file_id,
        parola_criptare=encryption_password
    )
    
    # Save to downloaded folder
    output_path = f"downloaded/document_restored.pdf"
    with open(output_path, 'wb') as f:
        f.write(file_data)
    
    print(f"✓ File downloaded successfully")
    print(f"  - Saved to: {output_path}")
    print(f"  - Size: {len(file_data)} bytes")
    print(f"  - Checksum verified ✓")
    
except Exception as e:
    print(f"✗ Download failed: {e}")
```

### List Files

```python
#!/usr/bin/env python3
"""
List all files for a user.
"""

from src.cfg import Cfg
from src.app import AppDis

cfg = Cfg()
app = AppDis(cfg)
stoc_svc = app.stoc_svc()

username = "alice_smith"

try:
    # Get file list
    files = stoc_svc.lista_fisiere(username=username)
    
    if not files:
        print(f"✓ No files stored")
    else:
        print(f"✓ Found {len(files)} files:")
        print()
        
        for file in files:
            print(f"  📄 {file.nume}")
            print(f"     ID: {file.id}")
            print(f"     Size: {file.dimensiune} bytes")
            print(f"     Hash: {file.hash[:16]}...")
            print(f"     Created: {file.data_crearii}")
            print(f"     Fragments: {file.fragmente_count}")
            print()
            
except Exception as e:
    print(f"✗ List failed: {e}")
```

---

## Batch Operations

### Upload Multiple Files

```python
#!/usr/bin/env python3
"""
Upload multiple files sequentially.
"""

from pathlib import Path
from src.cfg import Cfg
from src.app import AppDis

cfg = Cfg()
app = AppDis(cfg)
stoc_svc = app.stoc_svc()

username = "alice_smith"
files_to_upload = [
    ("path/to/file1.pdf", "password1"),
    ("path/to/file2.jpg", "password1"),
    ("path/to/file3.zip", "password2"),
]

uploaded_files = []

for file_path, password in files_to_upload:
    try:
        print(f"Uploading {Path(file_path).name}...", end=" ")
        
        file_id = stoc_svc.upload_fisier(
            username=username,
            cale_fisier=file_path,
            parola_criptare=password
        )
        
        uploaded_files.append((file_path, file_id, password))
        print("✓")
        
    except Exception as e:
        print(f"✗ ({e})")

print(f"\n✓ Uploaded {len(uploaded_files)}/{len(files_to_upload)} files")

# Save file IDs for later
print("\nFile IDs for future reference:")
for file_path, file_id, _ in uploaded_files:
    print(f"  {Path(file_path).name}: {file_id}")
```

### Download Multiple Files

```python
#!/usr/bin/env python3
"""
Download multiple files with checksums.
"""

from src.cfg import Cfg
from src.app import AppDis

cfg = Cfg()
app = AppDis(cfg)
stoc_svc = app.stoc_svc()

username = "alice_smith"

# File IDs to download
files_to_download = {
    "file_id_1": "password1",
    "file_id_2": "password1",
    "file_id_3": "password2",
}

successful = []
failed = []

for file_id, password in files_to_download.items():
    try:
        print(f"Downloading {file_id}...", end=" ")
        
        file_data = stoc_svc.download_fisier(
            username=username,
            file_id=file_id,
            parola_criptare=password
        )
        
        # Save file
        output_path = f"downloaded/{file_id}.bin"
        with open(output_path, 'wb') as f:
            f.write(file_data)
        
        successful.append(file_id)
        print("✓")
        
    except Exception as e:
        failed.append((file_id, str(e)))
        print(f"✗ ({e})")

print(f"\n✓ Downloaded: {len(successful)}/{len(files_to_download)}")
if failed:
    print("✗ Failed:")
    for file_id, error in failed:
        print(f"  - {file_id}: {error}")
```

---

## Custom Encryption

### Direct Encryption Example

```python
#!/usr/bin/env python3
"""
Direct encryption without storage.
"""

from src.cript import Cript

cript = Cript()

# Data to encrypt
plaintext = "This is a secret message that only I know!"
password = "MyEncryptionKey123!"

print(f"Plaintext: {plaintext}")
print(f"Password: {password}")
print()

# Encrypt
encrypted = cript.cript_aes_gcm(plaintext, password)
print(f"Encrypted: {encrypted[:50]}...")
print()

# Decrypt
decrypted = cript.decript_aes_gcm(encrypted, password)
print(f"Decrypted: {decrypted}")
print()

# Verify
assert decrypted == plaintext
print("✓ Encryption/decryption successful!")
```

### Password Hashing Example

```python
#!/usr/bin/env python3
"""
Password hashing for user accounts.
"""

from src.cript import Cript

cript = Cript()

# Password to hash
password = "UserPassword123!"

# Hash the password
hash_data = cript.hash_parola(password)
print(f"Password Hash: {hash_data['hash'][:32]}...")
print(f"Salt: {hash_data['salt'][:32]}...")
print()

# Later, verify password
user_input = "UserPassword123!"
is_correct = cript.verify_parola(user_input, hash_data)
print(f"Verification: {'✓ Correct' if is_correct else '✗ Wrong'}")

# Wrong password
wrong_input = "WrongPassword"
is_wrong = cript.verify_parola(wrong_input, hash_data)
print(f"Wrong password: {'✗ Detected!' if not is_wrong else '✓ Passed (error!)'}")
```

---

## Error Handling

### Comprehensive Error Handling

```python
#!/usr/bin/env python3
"""
Complete error handling example.
"""

from src.cfg import Cfg
from src.app import AppDis
from src.auth import ParolaIncorecta, UtilizatorExista, UtilizatorNegasit
from src.disc import ErrorDiscord

def safe_login(username: str, password: str) -> bool:
    """Login with comprehensive error handling."""
    
    try:
        cfg = Cfg()
        app = AppDis(cfg)
        auth_svc = app.auth_svc()
        
        # Attempt login
        user = auth_svc.login(username, password)
        print(f"✓ Login successful: {user.username}")
        return True
        
    except ParolaIncorecta:
        print(f"✗ Incorrect password for {username}")
        return False
        
    except UtilizatorNegasit:
        print(f"✗ User {username} not found")
        print("  Hint: Create account first with signup")
        return False
        
    except ErrorDiscord as e:
        print(f"✗ Discord connection error")
        print(f"  Details: {e}")
        print("  Hint: Check internet connection and DISCORD_TOKEN")
        return False
        
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

def safe_upload(username: str, file_path: str, password: str) -> str:
    """Upload with comprehensive error handling."""
    
    try:
        cfg = Cfg()
        app = AppDis(cfg)
        stoc_svc = app.stoc_svc()
        
        # Attempt upload
        file_id = stoc_svc.upload_fisier(username, file_path, password)
        print(f"✓ File uploaded: {file_id}")
        return file_id
        
    except FileNotFoundError:
        print(f"✗ File not found: {file_path}")
        return None
        
    except PermissionError:
        print(f"✗ Permission denied reading file: {file_path}")
        return None
        
    except ErrorDiscord:
        print(f"✗ Discord error during upload")
        print("  Hint: Try again in 30 seconds (rate limiting)")
        return None
        
    except Exception as e:
        print(f"✗ Upload failed: {e}")
        return None

# Usage
if __name__ == "__main__":
    # Safe login
    if safe_login("alice", "password123"):
        # Safe upload
        file_id = safe_upload(
            "alice",
            "documents/report.pdf",
            "file_password"
        )
```

---

**Next Steps:**
- [API Reference](../api/API_REFERENCE.md)
- [User Guide](../guides/USER_GUIDE.md)
- [Architecture](../ARCHITECTURE.md)
