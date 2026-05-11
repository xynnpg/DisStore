from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path
from typing import Any

from .cfg import Cfg
from .codor import bin_la_hex, citeste_bin, hex_la_bin, scrie_bin
from .cript import cripteaza_text, decripteaza_text
from .disc import DiscApi
from .lista_lant import ListaLantuita
from .modele import MetaFis, RezDwn, SesUsr
from .part import lipeste_lista, sparge_txt

TAG_META = "DSM:"
TAG_PATCH = "DSP:"


class StocSvc:
    def __init__(self, api: DiscApi, cfg: Cfg) -> None:
        self.api = api
        self.cfg = cfg

    def _id_nou(self) -> str:
        return uuid.uuid4().hex[:14]

    def _parse_meta(self, msg: dict[str, Any], par: str) -> dict[str, Any] | None:
        txt = str(msg.get("content", ""))
        if not txt.startswith(TAG_META):
            return None
        try:
            _, id_fis, env = txt.split(":", 2)
            raw = decripteaza_text(env, par)
            dat = json.loads(raw)
            dat["id"] = id_fis
            dat["id_msg_meta"] = str(msg["id"])
            return dat
        except Exception:
            return None

    def lista_meta(self, ses: SesUsr) -> list[dict[str, Any]]:
        msgs = self.api.lista_msg(ses.id_meta, lim=500)
        rez: list[dict[str, Any]] = []
        for msg in msgs:
            dat = self._parse_meta(msg, ses.par)
            if dat is not None:
                rez.append(dat)
        return rez

    def incarca(self, ses: SesUsr, cale_fis: str | Path) -> MetaFis:
        pth = Path(cale_fis)
        if not pth.exists() or not pth.is_file():
            raise FileNotFoundError(f"Fisier invalid: {pth}")

        dat_bin = citeste_bin(pth)
        txt_hex = bin_la_hex(dat_bin)
        txt_enc = cripteaza_text(txt_hex, ses.par)

        id_fis = self._id_nou()
        pth_tmp = self.cfg.dir_tmp / f"{id_fis}.dis"
        pth_tmp.write_text(txt_enc, encoding="utf-8")

        lst_frag = sparge_txt(txt_enc, self.cfg.dim_frag)
        lst_lant = ListaLantuita()
        for idx, frag in lst_frag:
            lst_lant.ins_sort(idx, frag)

        ids_msg: list[str] = [""] * len(lst_frag)
        cnt_tot = len(lst_frag)
        for nod in lst_lant.it_nod():
            txt_msg = f"{TAG_PATCH}{id_fis}:{nod.idx}:{cnt_tot}:{nod.val}"
            rsp = self.api.trimite_msg(ses.id_patch, txt_msg)
            ids_msg[nod.idx] = str(rsp["id"])

        pth_tmp.unlink(missing_ok=True)

        sha = hashlib.sha256(dat_bin).hexdigest()
        meta = {
            "id": id_fis,
            "nm": pth.stem,
            "ext": pth.suffix,
            "nm_full": pth.name,
            "dim_bin": len(dat_bin),
            "dim_hex": len(txt_hex),
            "cnt_frag": cnt_tot,
            "ids_msg": ids_msg,
            "sha": sha,
        }
        env_meta = cripteaza_text(json.dumps(meta, separators=(",", ":")), ses.par)
        rsp_meta = self.api.trimite_msg(ses.id_meta, f"{TAG_META}{id_fis}:{env_meta}")

        return MetaFis(
            id_fis=id_fis,
            nm_full=pth.name,
            dim_bin=len(dat_bin),
            cnt_frag=cnt_tot,
            sha256=sha,
            id_msg_meta=str(rsp_meta["id"]),
        )

    def _gaseste_meta(self, ses: SesUsr, cheie: str) -> dict[str, Any]:
        metas = self.lista_meta(ses)
        for meta in metas:
            if meta.get("id") == cheie or meta.get("nm_full") == cheie:
                return meta
        raise ValueError("Fisierul cerut nu exista in metadata")

    def descarca(self, ses: SesUsr, cheie: str, sterge_remote: bool = False) -> RezDwn:
        meta = self._gaseste_meta(ses, cheie)
        id_fis = str(meta["id"])
        cnt_frag = int(meta["cnt_frag"])
        ids_msg = list(meta["ids_msg"])

        lst_lant = ListaLantuita()
        for id_msg in ids_msg:
            msg = self.api.preia_msg(ses.id_patch, str(id_msg))
            txt = str(msg.get("content", ""))
            if not txt.startswith(TAG_PATCH):
                raise ValueError("Mesaj patch invalid")
            try:
                _, id_mes, idx_s, cnt_s, frag = txt.split(":", 4)
                if id_mes != id_fis:
                    raise ValueError("Patch nu apartine fisierului cerut")
                idx = int(idx_s)
                cnt = int(cnt_s)
                if cnt != cnt_frag:
                    raise ValueError("Numar fragmente inconsistent")
                lst_lant.ins_sort(idx, frag)
            except ValueError:
                raise
            except Exception as exc:
                raise ValueError("Format patch invalid") from exc

        txt_enc = lipeste_lista(lst_lant, cnt_frag)
        txt_hex = decripteaza_text(txt_enc, ses.par)
        dat_bin = hex_la_bin(txt_hex)
        sha = hashlib.sha256(dat_bin).hexdigest()
        if sha != meta["sha"]:
            raise ValueError("Integritate invalida (SHA diferit)")

        nm_full = str(meta.get("nm_full", f"{id_fis}.bin"))
        pth_out = self.cfg.dir_dwn / nm_full
        if pth_out.exists():
            idx = 1
            while True:
                alt = self.cfg.dir_dwn / f"{pth_out.stem}_{idx}{pth_out.suffix}"
                if not alt.exists():
                    pth_out = alt
                    break
                idx += 1

        scrie_bin(pth_out, dat_bin)

        if sterge_remote:
            for id_msg in ids_msg:
                self.api.sterge_msg(ses.id_patch, str(id_msg))
            self.api.sterge_msg(ses.id_meta, str(meta["id_msg_meta"]))

        return RezDwn(cale=pth_out, sters_remote=sterge_remote)

    def sterge_fis(self, ses: SesUsr, cheie: str) -> None:
        meta = self._gaseste_meta(ses, cheie)
        for id_msg in meta["ids_msg"]:
            self.api.sterge_msg(ses.id_patch, str(id_msg))
        self.api.sterge_msg(ses.id_meta, str(meta["id_msg_meta"]))
