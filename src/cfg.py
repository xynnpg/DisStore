from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

DIR_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(DIR_ROOT / ".env")


@dataclass(frozen=True)
class Cfg:
    tkn_disc: str
    id_gld: str
    cheie_idx: str
    nm_idx: str = "disstore-index"
    lim_usr: int = 50
    dim_frag: int = 1500
    dir_tmp: Path = DIR_ROOT / ".temp"
    dir_dwn: Path = DIR_ROOT / "downloaded"
    dir_state: Path = DIR_ROOT / ".state"


def incarca_cfg() -> Cfg:
    tkn_disc = os.getenv("DISCORD_TOKEN", "").strip()
    id_gld = os.getenv("DISCORD_GUILD_ID", "").strip()
    cheie_idx = os.getenv("DISSTORE_MASTER_KEY", "").strip()
    nm_idx = os.getenv("DISSTORE_INDEX_CHANNEL", "disstore-index").strip()
    lim_usr = int(os.getenv("DISSTORE_MAX_USERS", "50"))
    dim_frag = int(os.getenv("DISSTORE_CHUNK_SIZE", "1500"))

    if not tkn_disc:
        raise ValueError("Lipseste DISCORD_TOKEN in .env")
    if not id_gld:
        raise ValueError("Lipseste DISCORD_GUILD_ID in .env")
    if not cheie_idx:
        raise ValueError("Lipseste DISSTORE_MASTER_KEY in .env")
    if lim_usr < 1 or lim_usr > 50:
        raise ValueError("DISSTORE_MAX_USERS trebuie intre 1 si 50")
    if dim_frag < 100 or dim_frag > 1800:
        raise ValueError("DISSTORE_CHUNK_SIZE trebuie intre 100 si 1800")

    cfg = Cfg(
        tkn_disc=tkn_disc,
        id_gld=id_gld,
        cheie_idx=cheie_idx,
        nm_idx=nm_idx or "disstore-index",
        lim_usr=lim_usr,
        dim_frag=dim_frag,
    )
    cfg.dir_tmp.mkdir(parents=True, exist_ok=True)
    cfg.dir_dwn.mkdir(parents=True, exist_ok=True)
    cfg.dir_state.mkdir(parents=True, exist_ok=True)
    return cfg
