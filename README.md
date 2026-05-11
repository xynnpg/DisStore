<div align="center">

# 🔐 DisStore

### Discord-Backed Encrypted File Storage

[![License: GPL-3.0](https://img.shields.io/badge/License-GPL%203.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776ab?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-success)](https://github.com/xynnpg/DisStore)
[![Status](https://img.shields.io/badge/Status-Active%20Development-brightgreen)](https://github.com/xynnpg/DisStore)

**[🇬🇧 English](#-english) · [🇷🇴 Română](#-română)**

---

*Encrypt locally. Store on Discord. Own your data.*

</div>

---

## 🇬🇧 English

### What is DisStore?

DisStore is a secure, end-to-end encrypted file storage system that uses Discord servers as its backend. Files are encrypted and fragmented on your machine **before** anything leaves it — Discord never sees your data in plaintext.

> **Honest disclaimer:** Using Discord as a storage backend may violate their Terms of Service. This is an experimental project. Use at your own discretion.

---

### ✨ Key Features

| | Feature | Details |
|-|---------|---------|
| 🔐 | **End-to-End Encryption** | AES-256-GCM with PBKDF2 key derivation (200k iterations) |
| 📦 | **Automatic Fragmentation** | Large files split into secure, Discord-compatible chunks |
| 🎯 | **Discord-Powered** | Your own server as a free, distributed storage backend |
| 👥 | **Multi-User** | Up to 50 accounts per Discord server |
| 💾 | **Session Caching** | Encrypted local session — no password re-entry |
| 🖥️ | **Dual Interface** | Rich terminal UI (CLI) **or** Qt graphical interface (GUI) |
| ✅ | **Cross-Platform** | Windows, Linux, macOS |

---

### 🚀 Quick Start

#### 1 · Install

```bash
# Linux / macOS
python3 -m pip install -r requirements.txt

# Windows
python -m pip install -r requirements.txt
```

#### 2 · Configure

Create a `.env` file in the project root:

```env
DISCORD_TOKEN=your_bot_token_here
DISCORD_GUILD_ID=your_guild_id
DISSTORE_MASTER_KEY=your_master_encryption_key
DISSTORE_INDEX_CHANNEL=disstore-index
DISSTORE_MAX_USERS=50
DISSTORE_CHUNK_SIZE=1500
```

→ [Full Installation & Configuration Guide](docs/guides/INSTALLATION.md)

#### 3 · Run

```bash
# Terminal interface (CLI)
python3 -m cli.main        # Linux / macOS
python  -m cli.main        # Windows

# Graphical interface (GUI)
python3 gui/main.py        # Linux / macOS
python  gui/main.py        # Windows
```

---

### 🗂️ What You Can Do

| Operation | Description |
|-----------|-------------|
| **Signup** | Create a new encrypted user account stored in Discord |
| **Login** | Authenticate and restore your previous session |
| **Upload** | Encrypt, fragment, and send a file to Discord storage |
| **Download** | Retrieve, reassemble, verify, and decrypt a file |
| **List Files** | Browse all stored files with size, date, and checksum |
| **Delete** | Permanently remove a file and all its fragments from Discord |

---

### 🏗️ Architecture

DisStore is structured in three layers:

```
┌─────────────────────────────────────┐
│         User Interface Layer        │
│   ┌──────────────┐  ┌──────────────┐│
│   │  CLI (Rich)  │  │  GUI (Qt)    ││
│   └──────────────┘  └──────────────┘│
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Application Service Layer      │
│   AppDis · AuthSvc · StocSvc · Cfg  │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│        Infrastructure Layer         │
│  DiscApi · Cript · Part · Codor     │
│               ↓                     │
│        Discord Server               │
│  (Index Channel + User Categories)  │
└─────────────────────────────────────┘
```

→ [Full Architecture Documentation](docs/ARCHITECTURE.md)

---

### 📦 Requirements

- **Python 3.10+**
- **Discord Bot Token** — [Discord Developer Portal](https://discord.com/developers/applications)
- **Discord Server** — A server you own, used as the storage backend
- **Master Encryption Key** — A 32+ character string for index encryption

#### Dependencies

```
discord.py        # Discord API
requests          # HTTP library
cryptography      # AES-256-GCM encryption
pydantic          # Data validation
rich              # Enhanced terminal UI (optional)
PySide6           # Graphical interface (optional)
python-dotenv     # Environment configuration
```

---

### 💡 Usage Examples

**CLI — Upload a file:**
```bash
python3 -m cli.main
# Main Menu → [U] Upload → enter path → enter password
```

**GUI — Download a file:**
```bash
python3 gui/main.py
# Select file in list → [Download] → enter password → saved to downloaded/
```

**Python API:**
```python
from src.app import AppDis
from src.cfg import Cfg

cfg = Cfg()
app = AppDis(cfg)

# Signup
app.auth_svc().signup("username", "password")

# Upload
stoc = app.stoc_svc()
stoc.upload_fisier("local_file.zip", "encryption_password")

# List files
for f in stoc.lista_fisiere("username"):
    print(f"{f.nume}: {f.dimensiune} bytes")

# Download
stoc.download_fisier("username", "file_id", "encryption_password")
```

→ [More Examples](docs/examples/README.md)

---

### 🔒 Security Notes

> ⚠️ **Important considerations before using DisStore:**

1. **Passwords** — PBKDF2-derived with 200k iterations. Use strong, unique passwords. There is no recovery.
2. **Master Key** — `DISSTORE_MASTER_KEY` protects the entire account index. Back it up securely.
3. **Bot Token** — Keep it secret. Store only in `.env`, never commit to version control.
4. **Local Storage** — Session credentials are stored in encrypted form. Protect your machine.
5. **Discord ToS** — Using Discord as a storage backend may violate their Terms of Service.

→ [Cryptography & Security Details](docs/guides/CRYPTOGRAPHY.md)

---

### 📁 Directory Structure

```
DisStore/
├── src/                  # Core logic (auth, crypto, storage, Discord API)
├── cli/                  # Terminal interface
├── gui/                  # Graphical interface (Qt)
├── docs/                 # All documentation
│   ├── index.md          # Documentation hub
│   ├── ARCHITECTURE.md   # System design
│   ├── CONTRIBUTING.md   # Contribution guidelines
│   ├── FAQ.md            # Frequently asked questions
│   ├── TESTING.md        # Testing guide
│   ├── TROUBLESHOOTING.md
│   ├── README_RO.md      # Romanian overview
│   ├── guides/
│   │   ├── INSTALLATION.md
│   │   ├── USER_GUIDE.md
│   │   ├── CRYPTOGRAPHY.md
│   │   ├── STORAGE_MODEL.md
│   │   ├── CLI_REFERENCE.md
│   │   └── GUI_REFERENCE.md
│   ├── api/
│   │   └── API_REFERENCE.md
│   ├── examples/
│   │   └── README.md
│   └── schematics/
│       └── README.md
├── downloaded/           # Downloaded files (created at runtime)
├── .temp/                # Temporary files (created at runtime)
├── .state/               # Session state (created at runtime)
├── requirements.txt
├── pyproject.toml
└── LICENSE
```

---

### 📚 Documentation

| Document | Description |
|---|---|
| 📖 [Documentation Hub](docs/index.md) | Central index — start here |
| 🚀 [Installation & Setup](docs/guides/INSTALLATION.md) | Setup guide for all platforms |
| 📚 [User Guide](docs/guides/USER_GUIDE.md) | Signup, login, upload, download, delete |
| 🔐 [Cryptography & Security](docs/guides/CRYPTOGRAPHY.md) | Encryption schemes and security model |
| 🗄️ [Storage Model](docs/guides/STORAGE_MODEL.md) | How files are fragmented and stored |
| ⚙️ [Architecture & Design](docs/ARCHITECTURE.md) | System design and component interaction |
| 🖥️ [CLI Reference](docs/guides/CLI_REFERENCE.md) | Terminal UI keyboard shortcuts and screens |
| 🖱️ [GUI Reference](docs/guides/GUI_REFERENCE.md) | Graphical interface walkthrough |
| 🔧 [API Reference](docs/api/API_REFERENCE.md) | Complete module, class, and function docs |
| 💡 [Code Examples](docs/examples/README.md) | Ready-to-run Python scripts |
| 🔍 [Schematics & Diagrams](docs/schematics/README.md) | System flow diagrams |
| 🤔 [Troubleshooting](docs/TROUBLESHOOTING.md) | Common issues and solutions |
| ❓ [FAQ](docs/FAQ.md) | Frequently asked questions |
| 🧪 [Testing Guide](docs/TESTING.md) | Running and writing tests |
| 🤝 [Contributing](docs/CONTRIBUTING.md) | Development setup and PR process |

---

### ⚖️ License

DisStore is licensed under the **GNU General Public License v3.0 or later** (GPL-3.0-or-later).

See [LICENSE](LICENSE) for the full text. For a plain-language summary, see the [Legal & Terms section](docs/FAQ.md#legal--terms-questions) in the FAQ.

---

### 👤 Credits

**Author:** xynnpg &nbsp;·&nbsp; **Language:** Python 3.10+ &nbsp;·&nbsp; **Status:** Active Development

---

<div align="center">

**Last Updated:** May 2026 &nbsp;|&nbsp; **Version:** 1.0.0

🌟 For full documentation, guides, and examples → **[docs/index.md](docs/index.md)**

</div>

---
---

## 🇷🇴 Română

### Ce este DisStore?

DisStore este un sistem de stocare a fișierelor sigur, criptat end-to-end, care folosește servere Discord ca backend. Fișierele sunt criptate și fragmentate pe mașina ta **înainte** de a fi trimise — Discord nu vede niciodată datele tale în formă necriptată.

> **Avertisment sincer:** Utilizarea Discord ca backend de stocare poate încălca Termenii lor de Serviciu. Acesta este un proiect experimental. Utilizați pe propria răspundere.

---

### ✨ Caracteristici Principale

| | Caracteristică | Detalii |
|-|----------------|---------|
| 🔐 | **Criptare End-to-End** | AES-256-GCM cu derivare de cheie PBKDF2 (200k iterații) |
| 📦 | **Fragmentare Automată** | Fișierele mari sunt împărțite în bucăți securizate, compatibile cu Discord |
| 🎯 | **Alimentat de Discord** | Propriul tău server ca backend de stocare gratuit și distribuit |
| 👥 | **Multi-Utilizator** | Până la 50 conturi pe server Discord |
| 💾 | **Cache Sesiune** | Sesiune locală criptată — fără re-introducere parolă |
| 🖥️ | **Interfață Duală** | UI terminal Rich (CLI) **sau** interfață grafică Qt (GUI) |
| ✅ | **Multi-Platformă** | Windows, Linux, macOS |

---

### 🚀 Start Rapid

#### 1 · Instalare

```bash
# Linux / macOS
python3 -m pip install -r requirements.txt

# Windows
python -m pip install -r requirements.txt
```

#### 2 · Configurare

Creați un fișier `.env` în rădăcina proiectului:

```env
DISCORD_TOKEN=your_bot_token_here
DISCORD_GUILD_ID=your_guild_id
DISSTORE_MASTER_KEY=your_master_encryption_key
DISSTORE_INDEX_CHANNEL=disstore-index
DISSTORE_MAX_USERS=50
DISSTORE_CHUNK_SIZE=1500
```

→ [Ghid Complet de Instalare & Configurare](docs/guides/INSTALLATION.md)

#### 3 · Rulare

```bash
# Interfață terminal (CLI)
python3 -m cli.main        # Linux / macOS
python  -m cli.main        # Windows

# Interfață grafică (GUI)
python3 gui/main.py        # Linux / macOS
python  gui/main.py        # Windows
```

---

### 🗂️ Ce Poți Face

| Operație | Descriere |
|----------|-----------|
| **Înregistrare** | Creați un cont nou de utilizator criptat, stocat în Discord |
| **Autentificare** | Autentificați-vă și restaurați sesiunea anterioară |
| **Încărcare** | Criptați, fragmentați și trimiteți un fișier în stocarea Discord |
| **Descărcare** | Preluați, reasamblați, verificați și decriptați un fișier |
| **Listă Fișiere** | Vizualizați toate fișierele stocate cu dimensiune, dată și sumă de control |
| **Ștergere** | Eliminați permanent un fișier și toate fragmentele sale din Discord |

---

### 🏗️ Arhitectură

DisStore este structurat în trei niveluri:

```
┌─────────────────────────────────────┐
│      Stratul Interfață Utilizator   │
│   ┌──────────────┐  ┌──────────────┐│
│   │  CLI (Rich)  │  │  GUI (Qt)    ││
│   └──────────────┘  └──────────────┘│
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│    Stratul Serviciu Aplicație       │
│  AppDis · AuthSvc · StocSvc · Cfg   │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Stratul Infrastructură         │
│  DiscApi · Cript · Part · Codor     │
│               ↓                     │
│        Server Discord               │
│  (Canal Index + Categorii Utilizator│
└─────────────────────────────────────┘
```

→ [Documentație Arhitectură Completă](docs/ARCHITECTURE.md)

---

### 📦 Cerințe

- **Python 3.10+**
- **Token Bot Discord** — [Discord Developer Portal](https://discord.com/developers/applications)
- **Server Discord** — Un server propriu, utilizat ca backend de stocare
- **Cheie Master de Criptare** — Un șir de 32+ caractere pentru criptarea indexului

#### Dependențe

```
discord.py        # API Discord
requests          # Bibliotecă HTTP
cryptography      # Criptare AES-256-GCM
pydantic          # Validare date
rich              # UI terminal îmbunătățit (opțional)
PySide6           # Interfață grafică (opțional)
python-dotenv     # Configurație mediu
```

---

### 💡 Exemple de Utilizare

**CLI — Încarcă un fișier:**
```bash
python3 -m cli.main
# Meniu Principal → [U] Upload → introdu calea → introdu parola
```

**GUI — Descarcă un fișier:**
```bash
python3 gui/main.py
# Selectează fișierul → [Download] → introdu parola → salvat în downloaded/
```

**API Python:**
```python
from src.app import AppDis
from src.cfg import Cfg

cfg = Cfg()
app = AppDis(cfg)

# Înregistrare
app.auth_svc().signup("utilizator", "parola")

# Încărcare
stoc = app.stoc_svc()
stoc.upload_fisier("fisier_local.zip", "parola_criptare")

# Listare fișiere
for f in stoc.lista_fisiere("utilizator"):
    print(f"{f.nume}: {f.dimensiune} bytes")

# Descărcare
stoc.download_fisier("utilizator", "file_id", "parola_criptare")
```

→ [Mai Multe Exemple](docs/examples/README.md)

---

### 🔒 Note de Securitate

> ⚠️ **Considerații importante înainte de a folosi DisStore:**

1. **Parole** — Derivate prin PBKDF2 cu 200k iterații. Folosiți parole puternice și unice. Nu există recuperare.
2. **Cheie Master** — `DISSTORE_MASTER_KEY` protejează întregul index de conturi. Faceți backup în siguranță.
3. **Token Bot** — Păstrați-l secret. Stocați doar în `.env`, nu comiteți niciodată în controlul versiunilor.
4. **Stocare Locală** — Credențialele sesiunii sunt stocate criptat. Protejați-vă mașina.
5. **Termenii Discord** — Utilizarea Discord ca backend de stocare poate încălca Termenii lor de Serviciu.

→ [Detalii Criptografie & Securitate](docs/guides/CRYPTOGRAPHY.md)

---

### 📁 Structura Directoarelor

```
DisStore/
├── src/                  # Logică principală (auth, crypto, stocare, API Discord)
├── cli/                  # Interfață terminal
├── gui/                  # Interfață grafică (Qt)
├── docs/                 # Toată documentația
│   ├── index.md          # Hub documentație
│   ├── ARCHITECTURE.md   # Design sistem
│   ├── CONTRIBUTING.md   # Ghid contribuție
│   ├── FAQ.md            # Întrebări frecvente
│   ├── TESTING.md        # Ghid testare
│   ├── TROUBLESHOOTING.md
│   ├── README_RO.md      # Această pagină (română)
│   ├── guides/
│   │   ├── INSTALLATION.md
│   │   ├── USER_GUIDE.md
│   │   ├── CRYPTOGRAPHY.md
│   │   ├── STORAGE_MODEL.md
│   │   ├── CLI_REFERENCE.md
│   │   └── GUI_REFERENCE.md
│   ├── api/
│   │   └── API_REFERENCE.md
│   ├── examples/
│   │   └── README.md
│   └── schematics/
│       └── README.md
├── downloaded/           # Fișiere descărcate (creat la runtime)
├── .temp/                # Fișiere temporare (creat la runtime)
├── .state/               # Stare sesiune (creat la runtime)
├── requirements.txt
├── pyproject.toml
└── LICENSE
```

---

### 📚 Documentație

| Document | Descriere |
|---|---|
| 📖 [Hub Documentație](docs/index.md) | Index central — începeți de aici |
| 🚀 [Instalare & Configurare](docs/guides/INSTALLATION.md) | Ghid de configurare pentru toate platformele |
| 📚 [Ghid Utilizator](docs/guides/USER_GUIDE.md) | Înregistrare, autentificare, încărcare, descărcare, ștergere |
| 🔐 [Criptografie & Securitate](docs/guides/CRYPTOGRAPHY.md) | Scheme de criptare și model de securitate |
| 🗄️ [Model Stocare](docs/guides/STORAGE_MODEL.md) | Cum sunt fragmentate și stocate fișierele |
| ⚙️ [Arhitectură & Design](docs/ARCHITECTURE.md) | Design sistem și interacțiunea componentelor |
| 🖥️ [Referință CLI](docs/guides/CLI_REFERENCE.md) | Comenzi tastatură și ecrane UI terminal |
| 🖱️ [Referință GUI](docs/guides/GUI_REFERENCE.md) | Prezentare interfață grafică |
| 🔧 [Referință API](docs/api/API_REFERENCE.md) | Documentație completă module, clase, funcții |
| 💡 [Exemple Cod](docs/examples/README.md) | Scripturi Python gata de utilizare |
| 🔍 [Schematice & Diagrame](docs/schematics/README.md) | Diagrame de flux ale sistemului |
| 🤔 [Depanare](docs/TROUBLESHOOTING.md) | Probleme comune și soluții |
| ❓ [Întrebări Frecvente](docs/FAQ.md) | FAQ |
| 🧪 [Ghid Testare](docs/TESTING.md) | Rularea și scrierea testelor |
| 🤝 [Contribuție](docs/CONTRIBUTING.md) | Configurare dezvoltare și proces PR |

---

### ⚖️ Licență

DisStore este licențiat sub **GNU General Public License v3.0 sau mai recent** (GPL-3.0-or-later).

Vezi [LICENSE](LICENSE) pentru textul complet. Pentru un rezumat în limbaj accesibil, vezi [secțiunea Juridică & Termeni](docs/FAQ.md#legal--terms-questions) din FAQ.

---

### 👤 Credite

**Autor:** xynnpg &nbsp;·&nbsp; **Limbă:** Python 3.10+ &nbsp;·&nbsp; **Status:** Dezvoltare Activă

---

<div align="center">

**Actualizat:** Mai 2026 &nbsp;|&nbsp; **Versiune:** 1.0.0

🌟 Pentru documentație completă, ghiduri și exemple → **[docs/index.md](docs/index.md)**

</div>
