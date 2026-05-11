from __future__ import annotations

from pathlib import Path


def citeste_bin(cale: str | Path) -> bytes:
    pth = Path(cale)
    if not pth.exists() or not pth.is_file():
        raise FileNotFoundError(f"Fisier inexistent: {pth}")
    return pth.read_bytes()


def scrie_bin(cale: str | Path, dat: bytes) -> None:
    pth = Path(cale)
    pth.parent.mkdir(parents=True, exist_ok=True)
    pth.write_bytes(dat)


def bin_la_hex(dat: bytes) -> str:
    return dat.hex()


def hex_la_bin(txt_hex: str) -> bytes:
    try:
        return bytes.fromhex(txt_hex)
    except ValueError as exc:
        raise ValueError("Date hex invalide") from exc

