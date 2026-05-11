# System Architecture & Design

**[Română](#arhitectura-sistemului---română) | [English](#system-architecture---english)**

---

## System Architecture - English

### Overview

DisStore is built on a three-layer architecture that separates concerns and enables independent testing and scaling:

```
┌──────────────────────────────────────────────────────────┐
│              PRESENTATION LAYER (UI)                     │
│  ┌─────────────────────────┐  ┌─────────────────────────┐│
│  │   CLI Interface (Rich)  │  │  GUI Interface (Qt)     ││
│  │  - Menu navigation      │  │  - Graphical windows    ││
│  │  - Keyboard shortcuts   │  │  - Mouse interaction    ││
│  │  - Text-based display   │  │  - Styled components    ││
│  └─────────────────────────┘  └─────────────────────────┘│
└──────────────────┬───────────────────────────────────────┘
                   │
┌──────────────────▼───────────────────────────────────────┐
│         APPLICATION SERVICE LAYER                        │
│  ┌──────────────────────────────────────────────────────┐│
│  │  AppDis (Factory & Dependency Injection)            ││
│  │  - Creates and injects service instances            ││
│  │  - Manages application lifecycle                    ││
│  │  - Coordinates between services                     ││
│  ├──────────────────────────────────────────────────────┤│
│  │  AuthSvc (Authentication Service)                  ││
│  │  - signup(username, password) → User account       ││
│  │  - login(username, password) → Session token       ││
│  │  - verify_password(user, pwd) → bool               ││
│  ├──────────────────────────────────────────────────────┤│
│  │  StocSvc (Storage Service)                         ││
│  │  - upload_fisier(file, password) → file_id         ││
│  │  - download_fisier(file_id, password) → bytes      ││
│  │  - lista_fisiere(username) → File[]                ││
│  │  - delete_fisier(file_id) → success                ││
│  ├──────────────────────────────────────────────────────┤│
│  │  Cfg (Configuration Manager)                       ││
│  │  - Load environment variables                      ││
│  │  - Validate configuration                          ││
│  │  - Create runtime directories                      ││
│  └──────────────────────────────────────────────────────┘│
└──────────────────┬───────────────────────────────────────┘
                   │
┌──────────────────▼───────────────────────────────────────┐
│      INFRASTRUCTURE & PERSISTENCE LAYER                  │
│  ┌──────────────────────────────────────────────────────┐│
│  │  DiscApi (Discord REST API Wrapper)                ││
│  │  - fetch_canale_categoria() → channels            ││
│  │  - send_mesaj_canal(channel, content)             ││
│  │  - fetch_mesaje_canal(channel) → messages[]       ││
│  │  - delete_mesaj(message_id) → success             ││
│  │  - Handles rate limiting & retry logic            ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  Cript (Cryptography & Encryption)                 ││
│  │  - cript_aes_gcm(data, password) → encrypted       ││
│  │  - decript_aes_gcm(encrypted, password) → data     ││
│  │  - hash_parola(password) → hash_digest             ││
│  │  - verify_parola(password, digest) → bool          ││
│  │  - Algorithm: AES-256-GCM, PBKDF2-SHA256           ││
│  │  - Parameters: 200k iterations, 16-byte IV, salt   ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  Part (File Fragmentation)                          ││
│  │  - fragmenteaza_fisier(data) → Fragment[]          ││
│  │  - reasambleaza_fisier(fragments) → data           ││
│  │  - verify_integritate(fragments) → bool            ││
│  │  - Strategy: Split by CHUNK_SIZE, track index      ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  Codor (Encoding/Decoding)                          ││
│  │  - hex_encode(data) → hex_string                   ││
│  │  - hex_decode(hex_string) → data                   ││
│  │  - base64_encode(data) → base64_string             ││
│  │  - base64_decode(base64_string) → data             ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  Modele (Data Models)                               ││
│  │  - User: username, password_hash, salt, created_at ││
│  │  - File: id, nume, dimensiune, hash, created_at    ││
│  │  - Fragment: id, file_id, index, data, msg_id      ││
│  └──────────────────────────────────────────────────────┘│
└──────────────────┬───────────────────────────────────────┘
                   │
┌──────────────────▼───────────────────────────────────────┐
│         EXTERNAL BACKEND (DISCORD SERVER)                │
│                                                          │
│  Guild (DISCORD_GUILD_ID)                              │
│  │                                                      │
│  ├── Index Channel (disstore-index)                   │
│  │   └── Single Message: {                            │
│  │       "version": "1.0",                            │
│  │       "users": {                                   │
│  │         "username1": {                             │
│  │           "sare": "salt_hex",                      │
│  │           "verificare": "hash_hex",                │
│  │           "id_categorie": "category_id",           │
│  │           "data_crearii": "timestamp"              │
│  │         }                                          │
│  │       },                                           │
│  │       "encrypted": "base64_encrypted_json"        │
│  │     }                                              │
│  │                                                    │
│  └── User Categories (ds-username_slug)              │
│      │                                                │
│      ├── Metadata Channel (meta)                     │
│      │   └── File Metadata Messages:                │
│      │       DSM:{file_id}:{encrypted_metadata}      │
│      │       {name, size, hash, fragments, dates}    │
│      │                                               │
│      └── Patches Channel (patch)                    │
│          └── File Fragment Messages:                │
│              DSP:{file_id}:{frag_idx}:{total}:{data}│
│              (One message per fragment)             │
│                                                     │
└─────────────────────────────────────────────────────────┘
```

### Data Flow

#### 1. Upload Workflow

```
User selects file
    ↓
File read from disk → binary data
    ↓
[Encoding] binary → hexadecimal string
    ↓
[Encryption] hex string → AES-256-GCM encrypted
    ↓
[Fragmentation] encrypted data → chunks of CHUNK_SIZE bytes
    ↓
[Discord] Each chunk → separate Discord message (DSP tag)
    ↓
[Metadata] file_id, name, size, sha256, chunk_count, msg_ids
    ↓
[Encryption] metadata → AES-256-GCM encrypted
    ↓
[Discord] metadata → Discord meta channel message (DSM tag)
    ↓
Local cache updated with file_id, timestamps
```

#### 2. Download Workflow

```
User selects file from list
    ↓
[Discord] Fetch metadata from meta channel (DSM tag)
    ↓
[Decryption] metadata → plaintext JSON
    ↓
[Discord] Fetch all fragment messages from patch channel
    ↓
[Reassembly] fragments → concatenate in order by index
    ↓
[Decryption] encrypted data → plaintext hexadecimal
    ↓
[Decoding] hex → binary data
    ↓
[Verification] sha256(binary) == metadata.hash
    ↓
File written to downloaded/ folder
```

#### 3. Authentication Workflow

```
Signup:
  User enters username & password
    ↓
  [Hashing] password → PBKDF2-SHA256 hash with random salt
    ↓
  Create User record: {username, hash, salt, timestamp}
    ↓
  [Encryption] all users → master key encrypted JSON
    ↓
  [Discord] index message updated with new user
    ↓
  Session established, credentials cached locally

Login:
  User enters username & password
    ↓
  [Discord] Fetch index message from index channel
    ↓
  [Decryption] index message → user records
    ↓
  [Verification] PBKDF2(pwd, salt) == stored_hash (constant-time)
    ↓
  Session established, credentials cached locally
```

### Module Responsibilities

| Module | Purpose | Key Operations |
|--------|---------|-----------------|
| **src/app.py** | Factory & DI container | Create services, manage lifecycle |
| **src/auth.py** | User authentication | signup, login, verify_password |
| **src/stoc.py** | File storage orchestration | upload, download, list, delete |
| **src/disc.py** | Discord API wrapper | channel ops, message management |
| **src/cript.py** | Encryption/decryption | AES-256-GCM, PBKDF2, hashing |
| **src/codor.py** | Encoding/decoding | hex, base64 conversion |
| **src/cfg.py** | Configuration management | load env, validate, create dirs |
| **src/modele.py** | Data models | User, File, Fragment dataclasses |
| **src/part.py** | File fragmentation | split, reassemble, verify |
| **src/lista_lant.py** | Linked list | maintain fragment order |
| **src/sesiune_locala.py** | Session management | encrypt/decrypt local credentials |
| **cli/main.py** | CLI orchestration | workflows, menu loops |
| **cli/ui.py** | Terminal UI | Rich/plain rendering, input |
| **gui/main.py** | Qt application | window management, events |
| **gui/fer_main.py** | Main window | file listing, upload/download |
| **gui/fer_login.py** | Login window | signup/login forms |
| **gui/workeri.py** | Worker threads | async Discord operations |
| **gui/stil.py** | Qt styling | CSS themes |

### Key Design Patterns

#### 1. Dependency Injection (AppDis)
Services are created once and injected where needed, avoiding tight coupling.

```python
app = AppDis(cfg)
auth_svc = app.auth_svc()  # Reuses same instance
stoc_svc = app.stoc_svc()  # Reuses same instance
```

#### 2. Encryption Layers
Data is encrypted at multiple levels for defense-in-depth:
- **Master Index** encrypted with master key
- **Files** encrypted with user password
- **Session** encrypted for local storage

#### 3. Fragment Strategy
Large files split into chunks to fit Discord's message limits:
- Default chunk size: 1500 bytes
- Each chunk = separate Discord message
- Linked list maintains order during reassembly

#### 4. Error Handling
Custom exceptions for specific failure modes:
- `ParolaIncorecta` - Wrong password
- `UtilizatorExista` - Duplicate username
- `ErrorDiscord` - Discord API errors
- `UtilizatorNegasit` - User not found

### Security Considerations

#### Encryption Scheme
- **Algorithm:** AES-256-GCM (authenticated encryption)
- **Key Derivation:** PBKDF2-SHA256 with 200k iterations
- **IV:** 16-byte random per operation (stored in ciphertext)
- **Salt:** Random per user account
- **Integrity:** GCM mode provides authentication tag

#### Password Storage
- Passwords never stored in plaintext
- PBKDF2 hash with random salt stored in Discord
- Constant-time comparison to prevent timing attacks

#### Local Session
- Credentials encrypted with same PBKDF2-derived key
- Stored in `.state/` directory (user's machine)
- Optional: user can disable auto-login

---

## Arhitectura Sistemului - Română

### Privire de Ansamblu

DisStore este construit pe o arhitectură cu trei niveluri care separă responsabilitățile și permite testarea și scalarea independentă:

```
┌──────────────────────────────────────────────────────────┐
│         STRATUL PREZENTARE (Interfață)                  │
│  ┌─────────────────────────┐  ┌─────────────────────────┐│
│  │  Interfață CLI (Rich)   │  │  Interfață GUI (Qt)     ││
│  │  - Navigare meniu       │  │  - Ferestre grafice     ││
│  │  - Scurtături tastatură  │  │  - Interacție mouse     ││
│  │  - Afișare text         │  │  - Componente stilate   ││
│  └─────────────────────────┘  └─────────────────────────┘│
└──────────────────┬───────────────────────────────────────┘
                   │
┌──────────────────▼───────────────────────────────────────┐
│      STRATUL SERVICIU APLICAȚIE                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  AppDis (Fabrică & Injecție Dependență)            ││
│  │  - Creează și injectează instanțe de serviciu      ││
│  │  - Gestionează ciclu de viață aplicație            ││
│  │  - Coordonează între servicii                      ││
│  ├──────────────────────────────────────────────────────┤│
│  │  AuthSvc (Serviciu Autentificare)                 ││
│  │  - signup(utilizator, parolă) → Cont utilizator   ││
│  │  - login(utilizator, parolă) → Token sesiune      ││
│  │  - verify_password(utilizator, pwd) → bool        ││
│  ├──────────────────────────────────────────────────────┤│
│  │  StocSvc (Serviciu Stocare)                        ││
│  │  - upload_fisier(fișier, parolă) → file_id        ││
│  │  - download_fisier(file_id, parolă) → bytes       ││
│  │  - lista_fisiere(utilizator) → Fișier[]           ││
│  │  - delete_fisier(file_id) → success               ││
│  ├──────────────────────────────────────────────────────┤│
│  │  Cfg (Gestionar Configurație)                      ││
│  │  - Încarcă variabile mediu                        ││
│  │  - Validează configurație                         ││
│  │  - Creează directoare runtime                     ││
│  └──────────────────────────────────────────────────────┘│
└──────────────────┬───────────────────────────────────────┘
                   │
┌──────────────────▼───────────────────────────────────────┐
│  STRATUL INFRASTRUCTURĂ & PERSISTENȚĂ                    │
│  ┌──────────────────────────────────────────────────────┐│
│  │  DiscApi (Învelitoare REST API Discord)            ││
│  │  - fetch_canale_categoria() → canale             ││
│  │  - send_mesaj_canal(canal, conținut)             ││
│  │  - fetch_mesaje_canal(canal) → mesaje[]          ││
│  │  - delete_mesaj(message_id) → succes             ││
│  │  - Gestionează rate limiting & retry logic       ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  Cript (Criptografie & Criptare)                   ││
│  │  - cript_aes_gcm(date, parolă) → criptat         ││
│  │  - decript_aes_gcm(criptat, parolă) → date       ││
│  │  - hash_parola(parolă) → hash_digest             ││
│  │  - verify_parola(parolă, digest) → bool          ││
│  │  - Algoritm: AES-256-GCM, PBKDF2-SHA256          ││
│  │  - Parametri: 200k iterații, IV 16-byte, sare   ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  Part (Fragmentare Fișiere)                         ││
│  │  - fragmenteaza_fisier(date) → Fragment[]         ││
│  │  - reasambleaza_fisier(fragmente) → date          ││
│  │  - verify_integritate(fragmente) → bool           ││
│  │  - Strategie: Împarte după CHUNK_SIZE, urmărește ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  Codor (Codare/Decodare)                            ││
│  │  - hex_encode(date) → șir_hex                     ││
│  │  - hex_decode(șir_hex) → date                     ││
│  │  - base64_encode(date) → șir_base64               ││
│  │  - base64_decode(șir_base64) → date               ││
│  └──────────────────────────────────────────────────────┘│
│                                                          │
│  ┌──────────────────────────────────────────────────────┐│
│  │  Modele (Modele Date)                               ││
│  │  - Utilizator: utilizator, hash_parolă, sare     ││
│  │  - Fișier: id, nume, dimensiune, hash            ││
│  │  - Fragment: id, file_id, index, date, msg_id    ││
│  └──────────────────────────────────────────────────────┘│
└──────────────────┬───────────────────────────────────────┘
                   │
┌──────────────────▼───────────────────────────────────────┐
│    BACKEND EXTERN (SERVER DISCORD)                       │
│                                                          │
│  Guild (DISCORD_GUILD_ID)                              │
│  │                                                      │
│  ├── Canal Index (disstore-index)                    │
│  │   └── Mesaj unic: {utilizatori, versiune, date}  │
│  │       Criptat cu cheia master                     │
│  │                                                    │
│  └── Categorii Utilizator (ds-username_slug)        │
│      │                                                │
│      ├── Canal Metadate (meta)                      │
│      │   └── Mesaje metadate fișier (DSM tag)       │
│      │                                               │
│      └── Canal Fragmente (patch)                    │
│          └── Mesaje fragmente fișier (DSP tag)      │
│                                                     │
└─────────────────────────────────────────────────────────┘
```

### Flux de Date

#### 1. Flux Încărcare Fișier

```
Utilizator selectează fișier
    ↓
Citire fișier din disc → date binare
    ↓
[Codare] binar → șir hexazecimal
    ↓
[Criptare] șir hex → AES-256-GCM criptat
    ↓
[Fragmentare] date criptate → bucăți de CHUNK_SIZE bytes
    ↓
[Discord] Fiecare bucată → mesaj Discord separat (tag DSP)
    ↓
[Metadate] file_id, nume, dimensiune, sha256, count
    ↓
[Criptare] metadate → AES-256-GCM criptat
    ↓
[Discord] metadate → mesaj canal meta Discord (tag DSM)
    ↓
Cache local actualizat cu file_id, marcaj timp
```

#### 2. Flux Descărcare Fișier

```
Utilizator selectează fișier din listă
    ↓
[Discord] Preluare metadate din canalul meta (tag DSM)
    ↓
[Decriptare] metadate → JSON clar
    ↓
[Discord] Preluare toate mesajele fragmente din canalul patch
    ↓
[Reasamblare] fragmente → concatenare în ordine după index
    ↓
[Decriptare] date criptate → hexazecimal clar
    ↓
[Decodare] hex → date binare
    ↓
[Verificare] sha256(binar) == metadate.hash
    ↓
Fișier scris în folderul downloaded/
```

---

**Version:** 1.0 | **Last Updated:** May 2026
