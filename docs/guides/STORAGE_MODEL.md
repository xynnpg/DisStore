# Storage Model & Discord Backend Architecture

**Table of Contents:**
- [Discord Structure](#discord-structure)
- [Data Storage Format](#data-storage-format)
- [Message Organization](#message-organization)
- [File Storage Lifecycle](#file-storage-lifecycle)
- [Scalability & Limits](#scalability--limits)

---

## Discord Structure

### Guild Organization

DisStore uses a single Discord guild (server) with organized channels and categories:

```
Guild (DISCORD_GUILD_ID)
│
├── Index Channel
│   └── disstore-index (user account index)
│
└── User Categories (one per account)
    ├── ds-alice_smith
    │   ├── meta (file metadata)
    │   └── patch (file fragments)
    │
    ├── ds-bob_jones
    │   ├── meta
    │   └── patch
    │
    └── ds-charlie_brown
        ├── meta
        └── patch
```

### Channel Types

| Channel | Purpose | Content | Encryption |
|---------|---------|---------|-----------|
| **disstore-index** | User account registry | Encrypted JSON of all users | Master Key AES-256-GCM |
| **{user}/meta** | File metadata | Encrypted file information | User Password AES-256-GCM |
| **{user}/patch** | File fragments | Encrypted file data chunks | User Password AES-256-GCM |

---

## Data Storage Format

### Index Channel Message

**Channel:** `disstore-index`  
**Message Count:** 1 (shared by all users)  
**Update Frequency:** On signup/account changes  
**Max Size:** ~2000 characters per Discord message

```json
{
  "version": "1.0",
  "users": {
    "alice_smith": {
      "sare": "a1b2c3d4e5f6... (hex)",
      "verificare": "hash_digest... (hex)",
      "id_categorie": "1234567890",
      "data_crearii": "2024-01-15T10:30:00Z"
    },
    "bob_jones": {
      "sare": "f6e5d4c3b2a1... (hex)",
      "verificare": "different_hash... (hex)",
      "id_categorie": "9876543210",
      "data_crearii": "2024-01-14T15:45:00Z"
    }
  },
  "encrypted": "base64_encrypted_entire_index"
}
```

**Encryption Process:**
```
Index JSON →
  Serialize to JSON string →
  Encrypt with Master Key (AES-256-GCM) →
  Base64 encode →
  Store in Discord message
```

### Metadata Channel Messages

**Channel:** `{user}/meta` (one per user)  
**Message Count:** One per stored file  
**Message Format:** `DSM:{file_id}:{encrypted_data}`  

```
Message Content:
DSM:abc123def456:base64_encrypted_metadata

Encrypted Metadata (decrypted):
{
  "id": "abc123def456",
  "nume": "document.pdf",
  "dimensiune": 2342525,
  "hash": "e3b0c44298fc1c14...(SHA256 hex)",
  "data_crearii": "2024-01-15T11:20:00Z",
  "fragmente_count": 2,
  "mesaj_ids": ["msg_id_1", "msg_id_2"]
}
```

**Metadata Fields:**
| Field | Type | Purpose |
|-------|------|---------|
| `id` | str | Unique file identifier |
| `nume` | str | Original filename |
| `dimensiune` | int | File size in bytes |
| `hash` | str | SHA-256 checksum (hex) |
| `data_crearii` | str | Upload timestamp |
| `fragmente_count` | int | Number of fragments |
| `mesaj_ids` | list | Discord message IDs of fragments |

### Fragment Channel Messages

**Channel:** `{user}/patch` (one per user)  
**Message Count:** One per file fragment  
**Message Format:** `DSP:{file_id}:{frag_idx}:{total_frags}:{fragment_data}`  

```
Message Content:
DSP:abc123def456:0:2:base64_encrypted_fragment_data

Structure:
  DSP = Discord Storag Patch marker
  abc123def456 = File ID
  0 = Fragment index (0-based)
  2 = Total fragments in file
  base64_... = Encrypted fragment data (AES-256-GCM)
```

**Fragment Distribution:**

File splits into fragments based on `DISSTORE_CHUNK_SIZE`:

```
Original File (5000 bytes)
└─ Default chunk size: 1500 bytes

After Encryption & Base64:
├─ Fragment 0: bytes 0-1500 (encrypted) → Message 1
├─ Fragment 1: bytes 1500-3000 (encrypted) → Message 2
└─ Fragment 2: bytes 3000-5000 (encrypted) → Message 3
```

---

## Message Organization

### Message ID Mapping

Files are reconstructed by matching Discord message IDs to fragment indices:

```python
# In metadata
"mesaj_ids": {
  0: "1234567890",      # Fragment 0 → Message ID
  1: "1234567891",      # Fragment 1 → Message ID
  2: "1234567892"       # Fragment 2 → Message ID
}

# Download process:
1. Read metadata → get mesaj_ids mapping
2. For each mesaj_id, fetch message from Discord
3. Extract fragment data from message content
4. Reassemble in fragment index order
5. Decrypt and verify checksum
```

### Category Structure

Each user gets a dedicated category with two channels:

```
Category: ds-alice_smith
├── Channel 1: meta
│   └── Messages: [DSM:file_id_1:...], [DSM:file_id_2:...], ...
│
└── Channel 2: patch
    └── Messages: [DSP:file_id_1:0:...], [DSP:file_id_1:1:...], ...
```

**Why Separate Channels?**
- **Performance:** Easier to list metadata without fetching all fragments
- **Organization:** Clear separation of concerns
- **Scalability:** Can optimize query patterns independently

---

## File Storage Lifecycle

### 1. Upload Sequence

```
1. User provides file + password
   ↓
2. [Encryption] File → AES-256-GCM encrypted
   ↓
3. [Fragmentation] Encrypted data → chunks
   ↓
4. [Discord] Each chunk → separate patch message (DSP)
   ↓
5. [Metadata Creation] Create file metadata (name, size, hash)
   ↓
6. [Encryption] Metadata → AES-256-GCM encrypted
   ↓
7. [Discord] Metadata → meta message (DSM)
   ↓
8. [Local Cache] File ID saved locally for future reference
```

**Discord API Calls:**
- `1x POST` to meta channel (metadata)
- `N x POST` to patch channel (N = fragment count)
- `1x UPDATE` to index channel (if new user)

### 2. Download Sequence

```
1. User provides file ID + password
   ↓
2. [Discord] Fetch all messages from user's meta channel
   ↓
3. [Decrypt] Find and decrypt metadata (DSM tag)
   ↓
4. [Verify] Match file ID from request with metadata
   ↓
5. [Discord] For each fragment ID in metadata:
   │   ├─ Fetch message from patch channel
   │   └─ Extract encrypted fragment data (DSP tag)
   ↓
6. [Reassemble] Concatenate fragments by index order
   ↓
7. [Decrypt] Reassembled data → AES-256-GCM decrypted
   ↓
8. [Verify] SHA-256 checksum matches metadata hash
   ↓
9. [Output] Write decrypted data to file
```

**Discord API Calls:**
- `1x GET` all meta messages (1 page, ~100 messages)
- `N x GET` patch messages (N = fragment count)

### 3. Delete Sequence

```
1. User provides file ID
   ↓
2. [Discord] Fetch all meta messages
   ↓
3. [Match] Find metadata matching file ID
   ↓
4. [Extract] Get message IDs from metadata (mesaj_ids list)
   ↓
5. [Discord] Delete all fragment messages (DSP)
   ↓
6. [Discord] Delete metadata message (DSM)
```

**Discord API Calls:**
- `N+1 x DELETE` (N fragments + 1 metadata)

---

## Scalability & Limits

### Discord Message Limits

| Limit | Value | Impact |
|-------|-------|--------|
| **Message Size** | 2000 characters | Limits fragment after Base64 encoding |
| **Channels/Server** | ~500 | Supports ~250 users (2 channels each) |
| **Messages/Channel** | ~100 million | ~100GB storage per channel at 1500 bytes/msg |
| **Guild Storage** | Unlimited (practical) | Limited by message count, not data volume |

### Storage Calculations

**Example: 1GB File Upload**

```
File Size: 1,000,000,000 bytes (1 GB)
Chunk Size: 1500 bytes
Fragments: 1,000,000,000 / 1500 = ~666,667 fragments

Discord Messages: ~666,667 messages
Discord Space: ~666,667 × 2000 char limit = 1.3 GB
Actual Used: ~1 GB (fragments) + overhead

Time to Upload:
  Rate limit: ~50 messages/sec (conservative)
  Upload time: 666,667 / 50 ≈ 3.7 hours

Recommendation: Split into smaller files (<100 MB each)
```

### Bottlenecks

| Bottleneck | Current Limit | Mitigation |
|-----------|---------------|-----------|
| **Fragment Size** | 1500 bytes default | Increase to 1800 in `.env` |
| **API Rate Limit** | Discord's limits | Implement exponential backoff |
| **Memory Usage** | Large file reassembly | Stream processing (future) |
| **Network Bandwidth** | ISP limits | Sequential uploads |

### Optimization Strategies

1. **Increase Chunk Size** (if stable network):
   ```env
   DISSTORE_CHUNK_SIZE=1800
   ```

2. **Reduce Max Users** (for more channels per user):
   ```env
   DISSTORE_MAX_USERS=10
   ```

3. **Batch Operations** (upload multiple files):
   - Spread uploads over time
   - Avoid rate limiting

4. **Local Caching** (reduce Discord calls):
   - Cache metadata locally
   - Invalidate on remote changes

---

### Maximum User Capacity

**Calculation:**
```
Discord Categories per Guild: ~500
Users per Guild: 500 / 1 category per user = 500
Configured Limit: DISSTORE_MAX_USERS (default 50)

With 50 users:
├─ 50 user categories × 2 channels = 100 channels
├─ 1 index channel
└─ Total: 101 channels (well under 500 limit)

Storage per User:
├─ Files: ~100 per user typical
├─ Fragments per file: 1-1000+ (varies by file size)
└─ Total messages: 10,000s possible per user
```

---

## Discord Message Encoding

### Message Content Structure

**Raw Discord Message:**
```
Channel: patch
Message ID: 1234567890
Content (2000 chars max): "DSP:abc123:0:2:base64_data_here..."
Author: DisStore Bot
Created: 2024-01-15 11:20:00
```

**Parsed Structure:**
```
DSP:abc123:0:2:base64_xyz...
 │   │    │ │   └─ Encrypted fragment data (Base64)
 │   │    │ └────── Total fragment count (2)
 │   │    └─────── Fragment index (0 = first)
 │   └──────────── File ID (abc123)
 └─ Tag (DSP = Discord Storage Patch)
```

### Base64 Encoding Chain

```
Original File Data (binary)
    ↓
[Encrypt] AES-256-GCM → encrypted bytes
    ↓
[Fragment] Split into 1500 byte chunks
    ↓
[Base64] Each chunk → text (fits Discord)
    ↓
[Discord] "DSP:file_id:idx:count:base64_data"
    ↓
[Retrieve] Fetch from Discord
    ↓
[Base64 Decode] → encrypted bytes
    ↓
[Decrypt] AES-256-GCM → original data
```

---

**Next Steps:**
- [Architecture Overview](../ARCHITECTURE.md)
- [User Guide](USER_GUIDE.md)
- [API Reference](../api/API_REFERENCE.md)
