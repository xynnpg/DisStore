from __future__ import annotations

import re
import time
from typing import Any

import requests


class EroDisc(RuntimeError):
    pass


class DiscApi:
    URL_BAZA = "https://discord.com/api/v10"

    def __init__(self, tkn: str, id_gld: str, tmout: int = 30) -> None:
        self.tkn = tkn
        self.id_gld = id_gld
        self.tmout = tmout

    def _hdr(self) -> dict[str, str]:
        return {
            "Authorization": f"Bot {self.tkn}",
            "Content-Type": "application/json",
        }

    def _req(
        self,
        mtd: str,
        cale: str,
        dat: dict[str, Any] | None = None,
        prm: dict[str, Any] | None = None,
    ) -> Any:
        url = f"{self.URL_BAZA}{cale}"
        for _ in range(6):
            rsp = requests.request(
                mtd,
                url,
                headers=self._hdr(),
                json=dat,
                params=prm,
                timeout=self.tmout,
            )
            if rsp.status_code == 429:
                t_astept = float(rsp.json().get("retry_after", 1.5))
                time.sleep(max(t_astept, 0.5))
                continue
            if rsp.status_code >= 400:
                raise EroDisc(f"Discord API eroare {rsp.status_code}: {rsp.text[:300]}")
            if rsp.status_code == 204 or not rsp.text:
                return {}
            return rsp.json()
        raise EroDisc("Rate limit persistent la Discord API")

    def lista_canale(self) -> list[dict[str, Any]]:
        return self._req("GET", f"/guilds/{self.id_gld}/channels")

    def gaseste_canal(
        self,
        nm: str,
        tip: int | None = None,
        id_parinte: str | None = None,
    ) -> dict[str, Any] | None:
        for ch in self.lista_canale():
            if ch.get("name") != nm:
                continue
            if tip is not None and ch.get("type") != tip:
                continue
            if id_parinte is not None and str(ch.get("parent_id")) != str(id_parinte):
                continue
            return ch
        return None

    def creeaza_categorie(self, nm: str) -> str:
        dat = {"name": nm, "type": 4}
        rsp = self._req("POST", f"/guilds/{self.id_gld}/channels", dat=dat)
        return str(rsp["id"])

    def creeaza_canal_text(self, nm: str, id_parinte: str | None = None) -> str:
        dat: dict[str, Any] = {"name": nm, "type": 0}
        if id_parinte is not None:
            dat["parent_id"] = str(id_parinte)
        rsp = self._req("POST", f"/guilds/{self.id_gld}/channels", dat=dat)
        return str(rsp["id"])

    def gaseste_sau_creeaza_index(self, nm_idx: str) -> str:
        ch = self.gaseste_canal(nm_idx, tip=0, id_parinte=None)
        if ch is not None:
            return str(ch["id"])
        return self.creeaza_canal_text(nm_idx, id_parinte=None)

    def asigura_usr(self, usr: str) -> tuple[str, str, str]:
        usr_slug = re.sub(r"[^a-z0-9\-]+", "-", usr.lower()).strip("-")
        if not usr_slug:
            raise ValueError("Username invalid pentru Discord")
        nm_cat = f"ds-{usr_slug}"

        cat = self.gaseste_canal(nm_cat, tip=4)
        if cat is None:
            id_cat = self.creeaza_categorie(nm_cat)
        else:
            id_cat = str(cat["id"])

        ch_meta = self.gaseste_canal("meta", tip=0, id_parinte=id_cat)
        if ch_meta is None:
            id_meta = self.creeaza_canal_text("meta", id_parinte=id_cat)
        else:
            id_meta = str(ch_meta["id"])

        ch_patch = self.gaseste_canal("patch", tip=0, id_parinte=id_cat)
        if ch_patch is None:
            id_patch = self.creeaza_canal_text("patch", id_parinte=id_cat)
        else:
            id_patch = str(ch_patch["id"])
        return id_cat, id_meta, id_patch

    def trimite_msg(self, id_ch: str, txt: str) -> dict[str, Any]:
        return self._req("POST", f"/channels/{id_ch}/messages", dat={"content": txt})

    def editeaza_msg(self, id_ch: str, id_msg: str, txt: str) -> dict[str, Any]:
        return self._req("PATCH", f"/channels/{id_ch}/messages/{id_msg}", dat={"content": txt})

    def sterge_msg(self, id_ch: str, id_msg: str) -> None:
        self._req("DELETE", f"/channels/{id_ch}/messages/{id_msg}")

    def preia_msg(self, id_ch: str, id_msg: str) -> dict[str, Any]:
        return self._req("GET", f"/channels/{id_ch}/messages/{id_msg}")

    def lista_msg(self, id_ch: str, lim: int = 100) -> list[dict[str, Any]]:
        rez: list[dict[str, Any]] = []
        id_inainte: str | None = None
        lim_ram = lim
        while lim_ram > 0:
            pas = min(100, lim_ram)
            prm: dict[str, Any] = {"limit": pas}
            if id_inainte is not None:
                prm["before"] = id_inainte
            pag = self._req("GET", f"/channels/{id_ch}/messages", prm=prm)
            if not pag:
                break
            rez.extend(pag)
            lim_ram -= len(pag)
            id_inainte = str(pag[-1]["id"])
            if len(pag) < pas:
                break
        return rez

