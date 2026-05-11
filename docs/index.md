# DisStore Documentation Hub

**[English](#english) | [Română](#română)**

---

## English

Welcome to the DisStore documentation! This is a comprehensive guide to using, installing, and understanding the DisStore Discord-backed file storage system.

### Quick Navigation

#### 🚀 **Getting Started**
- [Installation & Configuration](./guides/INSTALLATION.md) - Setup guide for all platforms
- [User Guide](./guides/USER_GUIDE.md) - How to signup, login, upload, download, and delete files

#### 📚 **Learning the System**
- [Architecture Overview](./ARCHITECTURE.md) - System design, component interaction, and data flows
- [Cryptography & Security](./guides/CRYPTOGRAPHY.md) - Encryption schemes and security model
- [Storage Model](./guides/STORAGE_MODEL.md) - How files are fragmented and stored in Discord

#### 💻 **Development**
- [API Reference](./api/API_REFERENCE.md) - Complete module, class, and function documentation
- [Examples](./examples/README.md) - Code samples for common workflows
- [Contributing Guide](./CONTRIBUTING.md) - Development setup and contribution guidelines

#### 🔧 **Troubleshooting & Support**
- [Troubleshooting Guide](./TROUBLESHOOTING.md) - Common issues and solutions
- [FAQ](./FAQ.md) - Frequently asked questions

#### 📖 **Additional Resources**
- [CLI Reference](./guides/CLI_REFERENCE.md) - Terminal UI keyboard shortcuts and navigation
- [GUI Reference](./guides/GUI_REFERENCE.md) - Graphical interface walkthrough
- [Testing Guide](./TESTING.md) - Running and writing tests

---

## What is DisStore?

DisStore is a Python-based file storage system that uses Discord servers as a secure backend. It encrypts files locally, fragments them, and stores the fragments in Discord, allowing you to:

✅ Store files securely with end-to-end encryption  
✅ Use a free Discord server as your storage backend  
✅ Upload, download, and remotely delete files  
✅ Manage multiple user accounts  
✅ Access files via CLI (terminal) or GUI (graphical interface)  

---

## Key Features

| Feature | Details |
|---------|---------|
| **End-to-End Encryption** | AES-256-GCM with PBKDF2 key derivation |
| **File Fragmentation** | Splits files into secure Discord-compatible chunks |
| **Multi-User** | Support for up to 50 user accounts per server |
| **Session Management** | Automatic login via local encrypted credentials |
| **Dual Interface** | Rich terminal UI or Qt-based graphical interface |
| **Cross-Platform** | Windows, Linux, macOS support |

---

### File Structure

```
DisStore/
├── docs/                          # This documentation
│   ├── index.md                   # You are here
│   ├── ARCHITECTURE.md            # System design
│   ├── README_EN.md              # English overview
│   ├── README_RO.md              # Romanian overview
│   ├── CONTRIBUTING.md            # Development guidelines
│   ├── FAQ.md                     # Frequently asked questions
│   ├── TESTING.md                 # Testing guide
│   ├── api/
│   │   └── API_REFERENCE.md      # Module reference
│   ├── guides/
│   │   ├── INSTALLATION.md       # Setup & config
│   │   ├── USER_GUIDE.md         # User workflows
│   │   ├── CRYPTOGRAPHY.md       # Security details
│   │   ├── STORAGE_MODEL.md      # Storage architecture
│   │   ├── CLI_REFERENCE.md      # Terminal UI
│   │   ├── GUI_REFERENCE.md      # Graphical UI
│   │   └── TROUBLESHOOTING.md    # Common issues
│   ├── examples/
│   │   ├── README.md             # Examples overview
│   │   ├── basic_usage.py        # Basic workflow
│   │   ├── custom_encryption.py  # Advanced usage
│   │   └── batch_operations.py   # Multiple files
│   └── schematics/
│       ├── system_architecture.md
│       ├── upload_flow.md
│       ├── download_flow.md
│       └── data_structures.md
├── src/                           # Core application logic
├── cli/                           # Command-line interface
├── gui/                           # Graphical interface
├── requirements.txt               # Python dependencies
├── pyproject.toml                 # Project metadata
└── README.md                      # Quick start (English)
```

---

### What's Inside the Docs

- **ARCHITECTURE.md** - Deep dive into how DisStore works, including system diagrams and component interaction
- **INSTALLATION.md** - Step-by-step setup for Windows, Linux, and macOS
- **USER_GUIDE.md** - End-to-end walkthroughs for every feature
- **CRYPTOGRAPHY.md** - Technical details about encryption, key derivation, and security
- **API_REFERENCE.md** - Documentation of every module, class, and function in the codebase
- **Examples/** - Ready-to-run Python scripts demonstrating common tasks
- **TROUBLESHOOTING.md** - Solutions to common problems and error messages

---

---

## Română

Bine ați venit în documentația DisStore! Aceasta este un ghid complet pentru utilizarea, instalarea și înțelegerea sistemului DisStore de stocare a fișierelor bazat pe Discord.

### Navigare Rapidă

#### 🚀 **Începuturile**
- [Instalare & Configurare](./guides/INSTALLATION.md) - Ghid de configurare pentru toate platformele
- [Ghidul Utilizatorului](./guides/USER_GUIDE.md) - Cum să vă înregistrați, să vă conectați, să încărcați, descărcați și ștergeți fișiere

#### 📚 **Învățarea Sistemului**
- [Privire de Ansamblu asupra Arhitecturii](./ARCHITECTURE.md) - Designul sistemului, interacțiunea componentelor și fluxurile de date
- [Criptografie & Securitate](./guides/CRYPTOGRAPHY.md) - Scheme de criptare și modelul de securitate
- [Modelul de Stocare](./guides/STORAGE_MODEL.md) - Cum sunt fragmentate și stocate fișierele în Discord

#### 💻 **Dezvoltare**
- [Referință API](./api/API_REFERENCE.md) - Documentația completă a modulelor, claselor și funcțiilor
- [Exemple](./examples/README.md) - Eșantioane de cod pentru fluxurile comune
- [Ghidul Contribuitorului](./CONTRIBUTING.md) - Configurarea dezvoltării și liniile directoare de contribuție

#### 🔧 **Depanare & Suport**
- [Ghidul Depanării](./TROUBLESHOOTING.md) - Probleme comune și soluții
- [Întrebări Frecvente](./FAQ.md) - Răspunsuri la întrebări frecvente

#### 📖 **Resurse Suplimentare**
- [Referință CLI](./guides/CLI_REFERENCE.md) - Comenzi de tastatură și navigare în UI-ul terminal
- [Referință GUI](./guides/GUI_REFERENCE.md) - Prezentare a interfeței grafice
- [Ghidul Testării](./TESTING.md) - Executarea și scrierea testelor

---

### Ce este DisStore?

DisStore este un sistem de stocare a fișierelor bazat pe Python care utilizează servere Discord ca backend securizat. Criptează fișierele local, le fragmentează și stochează fragmentele în Discord, permițând să:

✅ Stocați fișiere sigur cu criptare end-to-end  
✅ Utilizați un server Discord gratuit ca backend de stocare  
✅ Încărcați, descărcați și ștergeți fișiere la distanță  
✅ Gestionați mai multe conturi de utilizator  
✅ Accesați fișierele prin CLI (terminal) sau GUI (interfață grafică)  

---

### Caracteristici Principale

| Caracteristică | Detalii |
|---|---|
| **Criptare End-to-End** | AES-256-GCM cu derivare de cheie PBKDF2 |
| **Fragmentarea Fișierelor** | Împarte fișierele în bucăți securizate compatibile cu Discord |
| **Multi-Utilizator** | Suport pentru până la 50 conturi de utilizator pe server |
| **Gestionarea Sesiunilor** | Conectare automată prin credențiale locale criptate |
| **Interfață Duală** | UI bogat de terminal sau interfață grafică bazată pe Qt |
| **Suport Multi-Platformă** | Windows, Linux, macOS |

---

### Structura Fișierelor

```
DisStore/
├── docs/                          # Această documentație
│   ├── index.md                   # Sunteți aici
│   ├── ARCHITECTURE.md            # Designul sistemului
│   ├── README_EN.md              # Privire de ansamblu în engleză
│   ├── README_RO.md              # Privire de ansamblu în română
│   ├── CONTRIBUTING.md            # Liniile directoare de dezvoltare
│   ├── FAQ.md                     # Întrebări frecvente
│   ├── TESTING.md                 # Ghidul testării
│   ├── api/
│   │   └── API_REFERENCE.md      # Referință modul
│   ├── guides/
│   │   ├── INSTALLATION.md       # Configurare
│   │   ├── USER_GUIDE.md         # Fluxuri de utilizator
│   │   ├── CRYPTOGRAPHY.md       # Detalii de securitate
│   │   ├── STORAGE_MODEL.md      # Arhitectura de stocare
│   │   ├── CLI_REFERENCE.md      # UI Terminal
│   │   ├── GUI_REFERENCE.md      # UI Grafic
│   │   └── TROUBLESHOOTING.md    # Probleme comune
│   ├── examples/
│   │   ├── README.md             # Prezentare generale
│   │   ├── basic_usage.py        # Flux de lucru de bază
│   │   ├── custom_encryption.py  # Utilizare avansată
│   │   └── batch_operations.py   # Mai multe fișiere
│   └── schematics/
│       ├── system_architecture.md
│       ├── upload_flow.md
│       ├── download_flow.md
│       └── data_structures.md
├── src/                           # Logica principală a aplicației
├── cli/                           # Interfață de linie de comandă
├── gui/                           # Interfață grafică
├── requirements.txt               # Dependențe Python
├── pyproject.toml                 # Metadate proiect
└── README.md                      # Start rapid (Engleză)
```

---

### Ce Se Găsește în Docuri

- **ARCHITECTURE.md** - Analiză aprofundată a modului cum funcționează DisStore, inclusiv diagrame de sistem și interacțiune componentelor
- **INSTALLATION.md** - Instrucțiuni pas cu pas pentru configurare pe Windows, Linux și macOS
- **USER_GUIDE.md** - Prezentări complete pentru fiecare caracteristică
- **CRYPTOGRAPHY.md** - Detalii tehnice despre criptare, derivare de cheie și securitate
- **API_REFERENCE.md** - Documentația fiecărui modul, clasă și funcție din cod
- **Examples/** - Scripturi Python gata de utilizare care demonstrează sarcini comune
- **TROUBLESHOOTING.md** - Soluții la probleme comune și mesaje de eroare

---

**Last Updated:** May 2026  
**Version:** 1.0
