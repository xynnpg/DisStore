from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class SesUsr:
    usr: str
    par: str
    id_cat: str
    id_meta: str
    id_patch: str


@dataclass
class MetaFis:
    id_fis: str
    nm_full: str
    dim_bin: int
    cnt_frag: int
    sha256: str
    id_msg_meta: str | None = None


@dataclass
class RezDwn:
    cale: Path
    sters_remote: bool

