# Running DisStore

## Install

Windows:

```powershell
python -m pip install -r requirements.txt
```

Linux:

```bash
python3 -m pip install -r requirements.txt
```

## GUI

Windows:

```powershell
python gui\main.py
```

Linux:

```bash
python3 gui/main.py
```

## CLI

Windows:

```powershell
python -m cli.main
```

Linux:

```bash
python3 -m cli.main
```

## Notes

- Create `.env` in the repository root before running.
- The CLI expects a real TTY.
- Local runtime data is written to `.temp/`, `.state/`, and `downloaded/`.
