# System Schematics & Diagrams

This folder contains system architecture diagrams, data flow visualizations, and component relationships.

## Architecture Diagrams

### Application Layers

```
┌─────────────────────────────────────────────────────────┐
│ Presentation Layer (User Interface)                     │
│ ├─ CLI (cli/main.py) - Terminal interface              │
│ └─ GUI (gui/main.py) - Qt graphical interface          │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│ Application Service Layer                               │
│ ├─ AppDis (Factory & DI)                               │
│ ├─ AuthSvc (Authentication)                            │
│ ├─ StocSvc (Storage Management)                        │
│ └─ Cfg (Configuration)                                 │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│ Infrastructure & Persistence Layer                      │
│ ├─ DiscApi (Discord REST API)                          │
│ ├─ Cript (Encryption/Decryption)                       │
│ ├─ Part (File Fragmentation)                           │
│ ├─ Codor (Encoding/Decoding)                           │
│ └─ Modele (Data Models)                                │
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│ External Backend (Discord Server)                       │
│ ├─ Index Channel (User accounts)                       │
│ └─ User Categories (File storage)                      │
└─────────────────────────────────────────────────────────┘
```

### File Upload Flow

```
File Selection
    │
    ▼
┌─────────────────────┐
│ Read File (Binary)  │
└─────────────────────┘
    │
    ▼
┌─────────────────────────┐
│ Encode (Binary → Hex)   │
└─────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Encrypt (AES-256-GCM)            │
│ - Use user password              │
│ - Generate random IV & salt      │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Fragment (Split by CHUNK_SIZE)   │
│ - Default: 1500 bytes/fragment   │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Upload Fragments to Discord      │
│ - Each fragment = separate msg   │
│ - DSP:{id}:{idx}:{count}:{data}  │
└──────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────┐
│ Create & Upload Metadata         │
│ - File ID, name, size, hash      │
│ - Encrypt with user password     │
│ - DSM:{id}:{encrypted_metadata}  │
└──────────────────────────────────┘
    │
    ▼
File ID Returned to User
```

### File Download Flow

```
User Requests File
    │
    ▼
┌──────────────────────────┐
│ Fetch Metadata from Meta │
│ Channel (DSM messages)   │
└──────────────────────────┘
    │
    ▼
┌──────────────────────────┐
│ Decrypt Metadata         │
│ - Use user password      │
│ - Extract message IDs    │
└──────────────────────────┘
    │
    ▼
┌──────────────────────────┐
│ Fetch All Fragments from │
│ Patch Channel (DSP msgs) │
└──────────────────────────┘
    │
    ▼
┌──────────────────────────┐
│ Reassemble Fragments     │
│ - Sort by index          │
│ - Concatenate in order   │
└──────────────────────────┘
    │
    ▼
┌──────────────────────────┐
│ Decrypt Data             │
│ - Use user password      │
│ - Remove IV & tag        │
└──────────────────────────┘
    │
    ▼
┌──────────────────────────┐
│ Decode (Hex → Binary)    │
└──────────────────────────┘
    │
    ▼
┌──────────────────────────┐
│ Verify Checksum (SHA256) │
│ - Compare with metadata  │
└──────────────────────────┘
    │
    ▼
File Saved to downloaded/ Folder
```

### Authentication Flow

#### Signup

```
New User
    │
    ├─ Enter username
    └─ Enter password
         │
         ▼
    ┌──────────────────────┐
    │ Hash Password        │
    │ - PBKDF2-SHA256      │
    │ - 200k iterations    │
    │ - Random 16-byte salt│
    └──────────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Create User Record   │
    │ - Username           │
    │ - Password hash      │
    │ - Salt               │
    │ - Timestamp          │
    └──────────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Encrypt User Index   │
    │ - Master Key         │
    │ - AES-256-GCM        │
    └──────────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Update Discord Index │
    │ Channel Message      │
    └──────────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Create User Category │
    │ - ds-{username_slug} │
    │ - meta channel       │
    │ - patch channel      │
    └──────────────────────┘
         │
         ▼
    Account Created ✓
```

#### Login

```
Existing User
    │
    ├─ Enter username
    └─ Enter password
         │
         ▼
    ┌──────────────────────┐
    │ Fetch Index Message  │
    │ From Discord         │
    └──────────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Decrypt Index        │
    │ - Master Key         │
    │ - AES-256-GCM        │
    └──────────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Find User in Index   │
    │ - Get salt & hash    │
    └──────────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Derive Key from      │
    │ Entered Password     │
    │ - PBKDF2-SHA256      │
    │ - Same iterations    │
    └──────────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │ Constant-Time        │
    │ Comparison           │
    │ - Compare hashes     │
    └──────────────────────┘
         │
    ┌────┴────┐
    │          │
    YES        NO
    │          │
    ▼          ▼
 Login OK   Wrong Password
             (fail)
```

## Data Structures

### Discord Guild Structure

```
Guild (DISCORD_GUILD_ID)
│
├── Index Channel (disstore-index)
│   └── Message 1:
│       {
│         version: "1.0",
│         users: {
│           "alice": {hash, salt, category_id, created},
│           "bob": {hash, salt, category_id, created}
│         },
│         encrypted: "base64_encrypted_data"
│       }
│
├── Category: ds-alice_smith
│   ├── Channel: meta
│   │   └── Message 1: DSM:file_id_1:encrypted_metadata
│   │   └── Message 2: DSM:file_id_2:encrypted_metadata
│   │
│   └── Channel: patch
│       └── Message 1: DSP:file_id_1:0:3:encrypted_fragment
│       └── Message 2: DSP:file_id_1:1:3:encrypted_fragment
│       └── Message 3: DSP:file_id_1:2:3:encrypted_fragment
│
└── Category: ds-bob_jones
    ├── Channel: meta
    │   └── ...metadata messages...
    │
    └── Channel: patch
        └── ...fragment messages...
```

### Encryption Process Breakdown

```
Input: Plaintext "Hello World"
       Password "MyPassword123"
       
Step 1: Key Derivation
├─ Random Salt: 16 bytes
├─ PBKDF2(password, salt, 200000 iters)
└─ Output: 32-byte key
         
Step 2: Encryption
├─ Random IV: 16 bytes
├─ AES-256-GCM encrypt(plaintext, key, IV)
├─ Output: Ciphertext + Auth Tag (16 bytes)
└─ Combine: IV || Ciphertext || Tag
         
Step 3: Encoding
├─ Input: Binary (IV + Ciphertext + Tag)
└─ Base64 encode for Discord storage
         
Final Output: "JpZL2kf9...base64_string..."
```

## Performance Metrics

### Upload Performance

```
File Size: 1 MB
Chunk Size: 1500 bytes
Fragments: ~667
Time Estimate: ~2 minutes

Breaking down:
├─ Read file: ~10ms
├─ Encryption: ~100ms
├─ Fragmentation: ~50ms
├─ Discord uploads (667 msgs @ 1msg/sec): ~11 min
│  (Rate limited by Discord API)
├─ Metadata creation: ~50ms
└─ Total: ~11 minutes
```

### Download Performance

```
File Size: 1 MB
Fragments: ~667
Time Estimate: ~5-10 minutes

Breaking down:
├─ Fetch metadata: ~500ms
├─ Fetch all fragments: ~5-10 min
│  (Rate limited, ~1-2 msgs/sec)
├─ Reassembly: ~50ms
├─ Decryption: ~100ms
└─ Total: ~5-10 minutes
```

## Connection Diagram

```
User Machine
    │
    ├─ CLI/GUI Interface
    │   │
    │   ▼
    ├─ DisStore Python App
    │   │
    │   ├─ AuthSvc ─────┐
    │   ├─ StocSvc ─────┼─ DiscApi
    │   ├─ Cript ───────┤  (REST API)
    │   └─ Part ────────┘
    │                    │
    └────────────────────┼──────────── HTTPS/TLS 1.2+
                         │
                    Discord API
                         │
                    Discord Servers
```

---

For detailed documentation, see:
- [ARCHITECTURE.md](../ARCHITECTURE.md) - Full system design
- [STORAGE_MODEL.md](../guides/STORAGE_MODEL.md) - Discord backend details
- [USER_GUIDE.md](../guides/USER_GUIDE.md) - How workflows operate
