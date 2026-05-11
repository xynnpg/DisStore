# DisStore - Stocare de Fișiere Criptate Bazată pe Discord

[![Licență: GPL-3.0](https://img.shields.io/badge/Licență-GPL%203.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/downloads/)
[![Platformă: Windows|Linux|macOS](https://img.shields.io/badge/Platformă-Windows%7CLinux%7CmacOS-success)]()

**[English Documentation](README.md) | [Complete Hub](docs/index.md)**

## Ce este DisStore?

DisStore este un sistem de stocare a fișierelor sigur, criptat end-to-end, care folosește servere Discord ca backend. Încărcați fișierele o dată, stocați-le criptate și fragmentate pe Discord, și descărcați-le oricând—fără a fi nevoie să aveți încredere în furnizori de cloud terți.

### Caracteristici Principale

- 🔐 **Criptare End-to-End** - Criptare AES-256-GCM cu derivare de cheie PBKDF2
- 🎯 **Alimentat de Discord** - Folosește canale Discord ca backend de stocare distribuit
- 📦 **Fragmentare Automată** - Fișierele mari sunt împărțite automat în bucăți securizate
- 👥 **Multi-Utilizator** - Suport pentru până la 50 utilizatori pe server Discord
- 💾 **Cache Sesiune Local** - Reconectare rapidă cu credențiale memorate
- 🖥️ **Interfață Duală** - UI bogat de terminal (CLI) sau interfață grafică (GUI)
- ✅ **Multi-Platformă** - Windows, Linux, macOS

## Start Rapid

### 1. Instalare

```bash
# Linux/macOS
python3 -m pip install -r requirements.txt

# Windows
python -m pip install -r requirements.txt
```

### 2. Configurare

Creați un fișier `.env` în rădăcina depozitului:

```env
DISCORD_TOKEN=your_bot_token_here
DISCORD_GUILD_ID=your_guild_id
DISSTORE_MASTER_KEY=your_master_encryption_key
DISSTORE_INDEX_CHANNEL=disstore-index
DISSTORE_MAX_USERS=50
DISSTORE_CHUNK_SIZE=1500
```

[Detalii Configurare →](docs/guides/INSTALLATION.md#configuration)

### 3. Rulare

**Interfață Terminal:**
```bash
python3 -m cli.main        # Linux/macOS
python -m cli.main         # Windows
```

**Interfață Grafică:**
```bash
python3 gui/main.py        # Linux/macOS
python gui/main.py         # Windows
```

## Funcționalități Principale

| Funcție | Descriere |
|---------|-----------|
| **Înregistrare** | Creați un nou cont de utilizator criptat stocat în Discord |
| **Autentificare** | Autentificați-vă și restaurați sesiunea anterioară |
| **Încărcare** | Criptați și fragmentați fișierele, trimiteți la stocarea Discord |
| **Descărcare** | Preluați, reasamblați, verificați și decriptați fișiere |
| **Listă Fișiere** | Vizualizați toate fișierele stocate cu metadate (dimensiune, dată, verificare) |
| **Ștergere la Distanță** | Eliminați securizat fișierele din Discord |

## Arhitectură

DisStore folosește o arhitectură pe trei niveluri:

```
┌─────────────────────────────────────┐
│    Stratul Interfață Utilizator     │
│   ┌──────────────┐  ┌──────────────┐│
│   │ CLI (Rich)   │  │ GUI (Qt)     ││
│   └──────────────┘  └──────────────┘│
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  Stratul Serviciu Aplicație         │
│   ┌──────────────────────────────┐  │
│   │ AppDis (Injectare Dependență)│  │
│   ├──────────────────────────────┤  │
│   │ • AuthSvc (Autentificare)    │  │
│   │ • StocSvc (Gestionare Stocare│  │
│   │ • Cfg (Configurație)         │  │
│   └──────────────────────────────┘  │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  Stratul Infrastructură             │
│   ┌──────────────────────────────┐  │
│   │ DiscApi (REST API Discord)   │  │
│   ├──────────────────────────────┤  │
│   │ • Cript (Criptare/Crypto)    │  │
│   │ • Part (Fragmentare)         │  │
│   │ • Codor (Codare/Decodare)    │  │
│   └──────────────────────────────┘  │
│                ↓                    │
│         Server Discord             │
│ (Canal Index + Categorii Utilizator)│
└─────────────────────────────────────┘
```

[Arhitectura Completă →](docs/ARCHITECTURE.md)

## Cerințe

- **Python 3.10+**
- **Token Bot Discord** - Creați la [Discord Developer Portal](https://discord.com/developers/applications)
- **Server Discord (Guild)** - Propriul server pentru backend de stocare
- **Cheie Master de Criptare** - Șir de 32+ caractere pentru criptarea indexului

### Dependențe

```
discord.py                # API Discord
requests                  # Bibliotecă HTTP
cryptography             # Utilitare criptare
pydantic                 # Validare date
rich                     # UI Terminal îmbunătățit (opțional)
PySide6                  # Interfață grafică (opțional)
python-dotenv            # Configurație mediu
```

[Ghid Instalare →](docs/guides/INSTALLATION.md)

## Structura Directoarelor

```
DisStore/
├── src/                       # Aplicație principală (auth, crypto, stocare, API Discord)
├── cli/                       # Interfață linie de comandă
├── gui/                       # Interfață grafică (Qt)
├── docs/                      # Documentație cuprinzătoare
│   ├── index.md              # Hub documentație
│   ├── ARCHITECTURE.md        # Designul sistemului
│   ├── guides/               # Ghiduri practice
│   ├── api/                  # Referință API
│   ├── examples/             # Eșantioane cod
│   └── schematics/           # Diagrame
├── downloaded/                # Director descărcări (creat la runtime)
├── .temp/                     # Fișiere temporare (creat la runtime)
├── .state/                    # Stare sesiune (creat la runtime)
├── requirements.txt           # Dependențe Python
├── pyproject.toml            # Metadate proiect
├── README.md                 # Acest fișier
└── LICENSE                   # GPL-3.0-or-later
```

## Utilizare

### CLI - Încarcă un Fișier

```bash
python3 -m cli.main
# Selectează "Upload" → Alege fișier → Introdu parolă
```

### GUI - Descarcă un Fișier

```bash
python3 gui/main.py
# Clic "Download" → Selectează fișier → Confirmă
```

### API Python

```python
from src.app import AppDis
from src.cfg import Cfg

# Inițializare
cfg = Cfg()
app = AppDis(cfg)

# Înregistrare
auth_svc = app.auth_svc()
auth_svc.signup("username", "password")

# Încărcare
stoc_svc = app.stoc_svc()
stoc_svc.upload_fisier("local_file.zip", "encryption_password")

# Listare fișiere
files = stoc_svc.lista_fisiere("username")
for file in files:
    print(f"{file.nume}: {file.dimensiune} bytes")

# Descărcare
stoc_svc.download_fisier("username", "file_id", "local_password")
```

[Mai Multe Exemple →](docs/examples/README.md)

## Note de Securitate

⚠️ **Considerații Importante:**

1. **Gestionare Parolă** - Parolele sunt derivate cu PBKDF2 cu 200k iterații. Alegeți parolele puternice și unice.
2. **Cheie Master** - `DISSTORE_MASTER_KEY` protejează indexul de conturi. Păstrați-o sigur și cu backup.
3. **Acces Discord** - Tokenul bot ar trebui ținut secret. Stocați în `.env` și nu verificați în control versiune.
4. **Stocare Locală** - Credențialele sesiuni sunt stocate local în formă criptată. Protejați-vă mașina.
5. **Termenii Discord** - Folosirea Discord ca backend de stocare poate încălca ToS-ul lor. Utilizați pe propria răspundere.

[Detalii Securitate & Criptografie →](docs/guides/CRYPTOGRAPHY.md)

## Documentație

- 📖 [Hub Documentație Completă](docs/index.md)
- 🚀 [Ghid Instalare & Configurare](docs/guides/INSTALLATION.md)
- 📚 [Ghid Utilizator & Fluxuri](docs/guides/USER_GUIDE.md)
- 🔧 [Referință API](docs/api/API_REFERENCE.md)
- ⚙️ [Arhitectură & Design](docs/ARCHITECTURE.md)
- 🤔 [Depanare & Întrebări Frecvente](docs/TROUBLESHOOTING.md)
- 💡 [Eșantioane Cod](docs/examples/README.md)
- 📖 [Liniile Directoare Contribuție](docs/CONTRIBUTING.md)

## Licență

DisStore este licențiat sub **GNU General Public License v3.0 sau mai recent** (GPL-3.0-or-later).

Vezi [LICENSE](LICENSE) pentru textul complet.

## Credite

**Autor:** xynnpg  
**Licență:** GPL-3.0-or-later  
**Limbă:** Python 3.10+  
**Status:** Dezvoltare Activă

---

**Actualizat:** Mai 2026 | **Versiune:** 1.0.0

🌟 Pentru documentație completă, ghiduri de configurare și exemple, vezi [docs/index.md](docs/index.md)
