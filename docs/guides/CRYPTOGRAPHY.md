# Cryptography & Security

**Table of Contents:**
- [Encryption Overview](#encryption-overview)
- [Encryption Scheme](#encryption-scheme)
- [Key Derivation](#key-derivation)
- [Password Storage](#password-storage)
- [Security Model](#security-model)
- [Threat Model](#threat-model)
- [Considerations & Limitations](#considerations--limitations)

---

## Encryption Overview

DisStore uses **AES-256-GCM** (Advanced Encryption Standard with Galois/Counter Mode) for all encryption operations. This provides:

✅ **Confidentiality** - Data cannot be read without key  
✅ **Integrity** - Data cannot be modified without detection  
✅ **Authenticity** - Origin of data can be verified  

### Encryption Layers

DisStore encrypts data at three levels:

```
Level 1: Master Index
  ↓ AES-256-GCM(Master Key)
  └─ User account list
  
Level 2: File Metadata
  ↓ AES-256-GCM(User Password)
  └─ File name, size, checksum
  
Level 3: File Content
  ↓ AES-256-GCM(User Password)
  └─ Actual file data (split into fragments)
```

---

## Encryption Scheme

### Algorithm: AES-256-GCM

| Property | Value |
|----------|-------|
| **Algorithm** | AES-256-GCM (NIST approved) |
| **Key Size** | 256 bits (32 bytes) |
| **Block Size** | 128 bits (16 bytes) |
| **Mode** | GCM (Galois/Counter Mode) |
| **IV Size** | 128 bits (16 bytes, randomized per operation) |
| **Tag Size** | 128 bits (authentication tag) |
| **Implementation** | Python `cryptography` library (via OpenSSL) |

### How AES-256-GCM Works

```
Plaintext Data
    ↓
[Encryption Engine]
├─ Split into 128-bit blocks
├─ Each block encrypted with AES-256 (256-bit key)
├─ Counter mode for parallelization
├─ Galois field multiplication for authentication tag
    ↓
Ciphertext + IV + Authentication Tag (Base64 encoded)
```

### Example Encryption Operation

```python
from src.cript import Cript

# Initialize
cript = Cript()

# Encrypt
plaintext = "This is a secret message"
password = "StrongPassword123!"
encrypted = cript.cript_aes_gcm(plaintext, password)
# Returns: iv_hex || ciphertext_hex || tag_hex (base64 encoded)

# Decrypt
decrypted = cript.decript_aes_gcm(encrypted, password)
# Returns: "This is a secret message"
```

---

## Key Derivation

### Algorithm: PBKDF2-SHA256

Keys for AES-256-GCM are **not** directly used from passwords. Instead, passwords are transformed via PBKDF2:

| Property | Value |
|----------|-------|
| **Algorithm** | PBKDF2-SHA256 |
| **Iterations** | 200,000 (cryptographically secure) |
| **Salt Size** | 16 bytes (randomly generated per user) |
| **Output Length** | 32 bytes (256 bits for AES-256 key) |
| **Hash Function** | SHA-256 |

### Why PBKDF2?

```
Problem: "MyPassword123" → AES-256 key
Solution: Slow key derivation makes brute-force attacks expensive

Attacker Cost:
├─ Fast password hashing (MD5): 1 billion guesses/second
│  └─ 8-character password crackable in ~2 minutes
│
└─ PBKDF2-200k (200k iterations): 10 guesses/second
   └─ 8-character password crackable in ~3 years
```

### Key Derivation Flow

```
Password: "MyPassword123"
    ↓
Salt: [16 random bytes]
    ↓
PBKDF2(password, salt, 200000 iterations, SHA256)
    ↓
Derived Key: [32 bytes]
    ↓
AES-256-GCM Encryption Key
```

### Unique Key Per Operation

```
User Password: "shared_password"
File 1:
  ├─ Unique Salt S1 → Derived Key K1
  ├─ AES-256-GCM(plaintext, K1, IV1) → Ciphertext1
  
File 2:
  ├─ Different Salt S2 → Derived Key K2
  ├─ AES-256-GCM(plaintext, K2, IV2) → Ciphertext2
```

Even with the same password, each file is encrypted with different key (due to unique salt).

---

## Password Storage

### Password Hashing (Not Encryption)

User passwords are **hashed**, not encrypted. This means:

✅ Password cannot be recovered even if `.env` is compromised  
✅ Only password verification is possible (login)  
❌ No password reset functionality (except create new account)  

### Hashing Process

```
User Registration:
  1. User enters password: "MyPassword123"
  2. Generate random salt: [16 bytes]
  3. PBKDF2(password, salt, 200k iterations) → hash
  4. Store in Discord: {username, hash, salt}

User Login:
  1. User enters password: "MyPassword123"
  2. Retrieve stored {hash, salt} from Discord
  3. PBKDF2(entered_password, stored_salt, 200k) → new_hash
  4. Constant-time comparison: stored_hash == new_hash
  5. Success if match, fail if mismatch
```

### Constant-Time Comparison

```python
# WRONG: Vulnerable to timing attacks
if password_hash == computed_hash:
    login()

# RIGHT: Constant-time comparison
import secrets
if secrets.compare_digest(password_hash, computed_hash):
    login()
```

DisStore uses `secrets.compare_digest()` to prevent timing-based password guessing.

---

## Security Model

### What Is Protected

| Data | Encryption | Location | Protection |
|------|-----------|----------|-----------|
| File Content | AES-256-GCM | Discord | ✅ Encrypted |
| File Metadata | AES-256-GCM | Discord | ✅ Encrypted |
| User Passwords | PBKDF2 Hash | Discord | ✅ Hashed |
| Account Index | AES-256-GCM(Master Key) | Discord | ✅ Encrypted |
| Local Credentials | AES-256-GCM(Derived Key) | `.state/` | ✅ Encrypted |

### What Is NOT Protected

| Data | Why | Risk |
|------|-----|------|
| File Sizes | Metadata overhead | 🟡 Attacker knows approx. file sizes |
| Upload Timestamps | Metadata required | 🟡 Attacker knows when you uploaded |
| Number of Files | Metadata required | 🟡 Attacker knows how many files stored |
| User Existence | Index structure | 🟡 Attacker can enumerate usernames |
| Discord Messages | Public Discord | 🟡 Attacker can see message count |

**Note:** Traffic to Discord is encrypted via HTTPS (TLS 1.2+).

---

## Threat Model

### Attacker Capabilities

#### Threat 1: Discord Server Compromise

**Scenario:** Attacker gains access to Discord server

**Impact:**
- Can read encrypted messages (useless without keys)
- Cannot modify/delete files (Discord has integrity protection)
- Cannot login (password is hashed)

**Mitigation:**
- All sensitive data is encrypted
- No recovery of passwords from hashes
- File deletion requires encryption key

#### Threat 2: Network Interception (MITM)

**Scenario:** Attacker intercepts Discord API traffic

**Impact:**
- Cannot read encrypted data (HTTPS encryption)
- Cannot inject false data (TLS provides integrity)

**Mitigation:**
- Discord API uses HTTPS/TLS 1.2+
- Certificate pinning recommended (future)

#### Threat 3: Local Machine Compromise

**Scenario:** Attacker gains access to user's machine

**Impact:**
- Can access `.state/session.enc` (encrypted credentials)
- Can read local files in `downloaded/`
- Potentially extract passwords from memory

**Mitigation:**
- Session credentials encrypted locally
- Use strong account passwords
- Regular filesystem backups
- Lock machine when away

#### Threat 4: Brute Force Password Attack

**Scenario:** Attacker tries to guess user password

**Impact:**
- Cannot crack password (PBKDF2-200k iterations slow)
- Cannot login with wrong password

**Mitigation:**
- PBKDF2 with 200,000 iterations (~10 guesses/second)
- Strong passwords recommended (12+ characters)
- Account locked after multiple failed logins (optional)

#### Threat 5: Dictionary/Rainbow Table Attack

**Scenario:** Pre-computed password tables

**Impact:**
- Rainbow tables ineffective (unique salt per user)
- Each user has different salt → different hash

**Mitigation:**
- Random 16-byte salt per user
- Different hash for same password on different accounts

---

## Considerations & Limitations

### Strengths ✅

1. **Industry-Standard Algorithms**
   - AES-256 approved by NIST
   - GCM mode provides authenticated encryption
   - PBKDF2 is cryptographically sound

2. **Defense in Depth**
   - Multiple encryption layers
   - Unique keys per operation
   - Random IVs and salts

3. **No Single Point of Failure**
   - Losing master key ≠ losing files (files still encrypted with user password)
   - Losing user password ≠ losing Discord token

4. **Zero-Knowledge**
   - Files encrypted before leaving disk
   - Discord never sees plaintext
   - Even Discord employees cannot read files

### Weaknesses ⚠️

1. **No Password Recovery**
   - If password forgotten → must create new account
   - Consider password manager (1Password, Bitwarden)

2. **Local Credential Caching**
   - Credentials stored in `.state/` (even if encrypted)
   - Machine compromise could expose credentials
   - Mitigation: Use strong machine login password

3. **File Size Leakage**
   - File size visible in metadata
   - Attacker can estimate content
   - Mitigation: Pad files before upload

4. **Timestamp Leakage**
   - Upload/download timestamps recorded
   - Attacker can infer access patterns
   - Mitigation: No perfect solution (metadata overhead)

5. **Master Key Compromise**
   - If master key stolen → all user accounts compromised
   - Mitigation: Store master key offline, rotate regularly

### Important Security Assumptions

1. **Machine Security**
   - Your computer is not compromised
   - Passwords not extracted from memory
   - Local filesystem is protected

2. **Discord Availability**
   - Discord servers remain operational
   - No data loss/deletion by Discord
   - API remains accessible

3. **Network Security**
   - ISP/Network cannot intercept HTTPS
   - Discord API endpoints not spoofed
   - No ARP spoofing/DNS hijacking

4. **Cryptographic Soundness**
   - No flaws in AES-256
   - No flaws in PBKDF2
   - Python `cryptography` library is correctly implemented

### Compliance & Standards

| Standard | Compliance |
|----------|-----------|
| **NIST Approved** | ✅ AES-256, SHA-256, PBKDF2 |
| **FIPS 140-2** | ✅ Algorithms compliant |
| **Export Control** | ✅ AES-256 approved for US export |
| **GDPR** | ⚠️ Depends on implementation |
| **HIPAA** | ⚠️ Encryption present but audit needed |

---

### Performance vs Security

| Setting | Performance | Security | Recommendation |
|---------|-----------|----------|---|
| PBKDF2 Iterations | 50,000 (faster) | Lower | Development only |
| PBKDF2 Iterations | 200,000 (default) | Strong | Production |
| PBKDF2 Iterations | 500,000 (slower) | Very Strong | Ultra-secure |
| Chunk Size | 500 bytes | Same | Slower uploads |
| Chunk Size | 1500 bytes (default) | Same | Balanced |
| Chunk Size | 1800 bytes | Same | Faster uploads |

### Recommended Security Checklist

- [ ] Master key stored securely (separate from `.env`)
- [ ] `.env` file never committed to git
- [ ] Strong passwords (12+ characters, mixed case, symbols)
- [ ] Different passwords for different accounts
- [ ] Machine encryption enabled (BitLocker, FileVault, etc.)
- [ ] Regular backups of `.state/` directory
- [ ] Discord server access restricted to you
- [ ] Bot token rotated regularly
- [ ] HTTPS only for all connections
- [ ] Regular updates of Python and dependencies

---

**Next Steps:**
- [User Guide](USER_GUIDE.md) - How to use encrypted storage
- [Architecture](../ARCHITECTURE.md) - System design overview
- [API Reference](../api/API_REFERENCE.md) - Implementation details
