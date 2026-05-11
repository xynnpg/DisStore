from __future__ import annotations

import json

from .cfg import Cfg
from .cript import cripteaza_text, decripteaza_text, gen_verf, verif_par
from .disc import DiscApi
from .modele import SesUsr

TAG_IDX = "DSINDEX:"


class AuthSvc:
    def __init__(self, api: DiscApi, cfg: Cfg) -> None:
        self.api = api
        self.cfg = cfg

    def _preia_idx(self) -> tuple[dict, str, str]:
        id_ch_idx = self.api.gaseste_sau_creeaza_index(self.cfg.nm_idx)
        msgs = self.api.lista_msg(id_ch_idx, lim=100)
        for msg in msgs:
            txt = str(msg.get("content", ""))
            if not txt.startswith(TAG_IDX):
                continue
            env = txt[len(TAG_IDX) :]
            raw = decripteaza_text(env, self.cfg.cheie_idx)
            dat = json.loads(raw)
            return dat, id_ch_idx, str(msg["id"])

        dat_init = {"ver": 1, "usr": {}}
        env_init = cripteaza_text(json.dumps(dat_init, separators=(",", ":")), self.cfg.cheie_idx)
        msg_idx = self.api.trimite_msg(id_ch_idx, f"{TAG_IDX}{env_init}")
        return dat_init, id_ch_idx, str(msg_idx["id"])

    def _salveaza_idx(self, dat: dict, id_ch_idx: str, id_msg_idx: str) -> None:
        raw = json.dumps(dat, separators=(",", ":"), sort_keys=True)
        env = cripteaza_text(raw, self.cfg.cheie_idx)
        self.api.editeaza_msg(id_ch_idx, id_msg_idx, f"{TAG_IDX}{env}")

    def signup(self, usr: str, par: str) -> SesUsr:
        usr = usr.strip()
        if len(usr) < 3:
            raise ValueError("Username prea scurt (minim 3)")
        if len(par) < 6:
            raise ValueError("Parola prea scurta (minim 6)")

        idx, id_ch_idx, id_msg_idx = self._preia_idx()
        mp_usr = idx.get("usr", {})

        if usr in mp_usr:
            raise ValueError("Utilizator deja existent")
        if len(mp_usr) >= self.cfg.lim_usr:
            raise ValueError(f"S-a atins limita de {self.cfg.lim_usr} utilizatori")

        id_cat, id_meta, id_patch = self.api.asigura_usr(usr)
        sare, verf = gen_verf(par)
        mp_usr[usr] = {
            "sare": sare,
            "verf": verf,
            "id_cat": id_cat,
            "id_meta": id_meta,
            "id_patch": id_patch,
        }
        idx["usr"] = mp_usr
        self._salveaza_idx(idx, id_ch_idx, id_msg_idx)

        return SesUsr(
            usr=usr,
            par=par,
            id_cat=id_cat,
            id_meta=id_meta,
            id_patch=id_patch,
        )

    def login(self, usr: str, par: str) -> SesUsr:
        usr = usr.strip()
        idx, _, _ = self._preia_idx()
        rec = idx.get("usr", {}).get(usr)
        if rec is None:
            raise ValueError("Utilizator inexistent")
        if not verif_par(par, rec["sare"], rec["verf"]):
            raise ValueError("Parola invalida")

        return SesUsr(
            usr=usr,
            par=par,
            id_cat=str(rec["id_cat"]),
            id_meta=str(rec["id_meta"]),
            id_patch=str(rec["id_patch"]),
        )

