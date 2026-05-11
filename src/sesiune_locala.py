from __future__ import annotations

import json
from pathlib import Path

from .cfg import Cfg
from .cript import cripteaza_text, decripteaza_text


class StareLoginLocala:
    def __init__(self, cfg: Cfg) -> None:
        self.cfg = cfg
        self.pth = cfg.dir_state / ".dt.st"
        self.pth.parent.mkdir(parents=True, exist_ok=True)

    def salveaza(self, usr: str, par: str) -> None:
        dat = json.dumps({"usr": usr, "par": par}, separators=(",", ":"))
        env = cripteaza_text(dat, self.cfg.cheie_idx)
        self.pth.write_text(env, encoding="utf-8")

    def incarca(self) -> tuple[str, str] | None:
        if not self.pth.exists():
            return None
        env = self.pth.read_text(encoding="utf-8").strip()
        if not env:
            return None
        raw = decripteaza_text(env, self.cfg.cheie_idx)
        dat = json.loads(raw)
        usr = str(dat.get("usr", "")).strip()
        par = str(dat.get("par", ""))
        if not usr or not par:
            raise ValueError("Datele locale de autentificare sunt incomplete")
        return usr, par

    def sterge(self) -> None:
        if self.pth.exists():
            self.pth.unlink()
