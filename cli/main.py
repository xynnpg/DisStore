from __future__ import annotations

import sys
from pathlib import Path

DIR_ROOT = Path(__file__).resolve().parent.parent
if str(DIR_ROOT) not in sys.path:
    sys.path.insert(0, str(DIR_ROOT))

from src.app import AppDis
from src.modele import SesUsr
from src.sesiune_locala import StareLoginLocala
from cli.ui import (
    OptMeniu,
    afis_empty,
    afis_hdr,
    alege_cale_fis,
    alege_meniu,
    cere_tty,
    citeste_txt,
    clear,
    mk_console,
    ruleaza_cu_loading,
    tabel_meta,
    valida_fis_local,
)


class CliDis:
    def __init__(self, app: AppDis) -> None:
        self.app = app
        self.cs = mk_console()
        self.stare = StareLoginLocala(app.cfg)

    def _citeste_non_gol(self, lbl: str, *, secret: bool = False) -> str:
        val = citeste_txt(lbl, secret=secret)
        if not val:
            raise ValueError("Camp gol")
        return val

    def _salveaza_autologin(self, ses: SesUsr) -> None:
        self.stare.salveaza(ses.usr, ses.par)

    def _sterge_autologin(self) -> None:
        self.stare.sterge()

    def _autologin(self) -> SesUsr | None:
        try:
            dat = self.stare.incarca()
        except Exception as exc:
            self.cs.print(f"Eroare sesiune salvata: {exc}")
            self._sterge_autologin()
            return None
        if dat is None:
            return None
        usr, par = dat
        try:
            ses = ruleaza_cu_loading(self.cs, "Reiau sesiunea salvata...", lambda: self.app.auth.login(usr, par))
        except Exception as exc:
            self.cs.print(f"Sesiune salvata invalida: {exc}")
            self._sterge_autologin()
            return None
        self.cs.print(f"Bine ai revenit, {ses.usr}.")
        return ses

    def _afis_metas(self, ses: SesUsr) -> list[dict]:
        metas = ruleaza_cu_loading(self.cs, "Preiau metadata...", lambda: self.app.stoc.lista_meta(ses))
        if not metas:
            afis_empty(self.cs, "Nu exista fisiere stocate.")
            return []
        self.cs.print(tabel_meta(metas))
        return metas

    def _alege_meta(self, ses: SesUsr, titlu: str, *, txt_ok: str) -> str:
        metas = self._afis_metas(ses)
        if not metas:
            raise ValueError("Nu ai fisiere disponibile")
        opt = [OptMeniu(str(m["id"]), f"{m['nm_full']} ({m['dim_bin']} bytes)") for m in metas]
        op = alege_meniu(titlu, opt, txt_ok=txt_ok, txt_cancel="Inapoi", cs=self.cs)
        if op is None:
            raise ValueError("Actiune anulata")
        return op

    def _upload(self, ses: SesUsr) -> None:
        clear(self.cs)
        afis_hdr(self.cs, usr=ses.usr)
        cale = alege_cale_fis(self.cs)
        if not cale:
            self.cs.print("Upload anulat.")
            return
        pth = valida_fis_local(cale)
        meta = ruleaza_cu_loading(self.cs, "Incarc fisierul pe Discord...", lambda: self.app.stoc.incarca(ses, pth))
        self.cs.print(f"Upload OK | id={meta.id_fis} | frag={meta.cnt_frag}")

    def _download(self, ses: SesUsr, sterge_dupa: bool) -> None:
        clear(self.cs)
        afis_hdr(self.cs, usr=ses.usr, sterge_dupa=sterge_dupa)
        cheie = self._alege_meta(ses, "Alege fisier pentru download", txt_ok="Download")
        rez = ruleaza_cu_loading(
            self.cs,
            "Reconstruiesc fisierul...",
            lambda: self.app.stoc.descarca(ses, cheie, sterge_remote=sterge_dupa),
        )
        self.cs.print(f"Download OK -> {rez.cale}")

    def _sterge(self, ses: SesUsr) -> None:
        clear(self.cs)
        afis_hdr(self.cs, usr=ses.usr)
        cheie = self._alege_meta(ses, "Alege fisier pentru stergere remota", txt_ok="Sterge")
        ok = alege_meniu(
            "Confirmare stergere",
            [OptMeniu("da", "Da, sterge remote"), OptMeniu("nu", "Nu, renunta")],
            txt_ok="Confirma",
            txt_cancel="Renunta",
            cs=self.cs,
        )
        if ok != "da":
            self.cs.print("Stergere anulata.")
            return
        ruleaza_cu_loading(self.cs, "Sterg datele remote...", lambda: self.app.stoc.sterge_fis(ses, cheie))
        self.cs.print("Stergere remote OK.")

    def _alege_iesire_usr(self) -> str | None:
        op = alege_meniu(
            "Iesire sesiune",
            [
                OptMeniu("exit", "Exit aplicatie", ("exit", "quit")),
                OptMeniu("logout", "Logout", ("logout", "out")),
            ],
            txt_ok="Alege",
            txt_cancel="Inapoi",
            cs=self.cs,
        )
        if op == "logout":
            self._sterge_autologin()
        return op

    def meniu_usr(self, ses: SesUsr) -> str | None:
        sterge_dupa = False
        while True:
            clear(self.cs)
            afis_hdr(self.cs, usr=ses.usr, sterge_dupa=sterge_dupa)
            op = alege_meniu(
                "Meniu utilizator",
                [
                    OptMeniu("ls", "Lista fisiere"),
                    OptMeniu("up", "Upload fisier"),
                    OptMeniu("down", "Download fisier"),
                    OptMeniu("del", "Sterge fisier remote"),
                    OptMeniu("tog", "Toggle delete dupa download"),
                    OptMeniu("exit", "Exit", ("logout", "out", "quit")),
                ],
                cs=self.cs,
            )
            if op in (None, "exit"):
                decizie = self._alege_iesire_usr()
                if decizie == "exit":
                    return "exit"
                if decizie == "logout":
                    return None
                if decizie is None:
                    continue
                continue
            try:
                if op == "ls":
                    clear(self.cs)
                    afis_hdr(self.cs, usr=ses.usr, sterge_dupa=sterge_dupa)
                    self._afis_metas(ses)
                elif op == "up":
                    self._upload(ses)
                elif op == "down":
                    self._download(ses, sterge_dupa=sterge_dupa)
                elif op == "del":
                    self._sterge(ses)
                elif op == "tog":
                    sterge_dupa = not sterge_dupa
                    self.cs.print(f"Delete dupa download -> {'ON' if sterge_dupa else 'OFF'}")
            except Exception as exc:
                self.cs.print(f"Eroare: {exc}")
            _ = citeste_txt("Apasa Enter pentru a continua...")

    def porneste(self) -> None:
        ses = self._autologin()
        if ses is not None:
            rez = self.meniu_usr(ses)
            if rez == "exit":
                self.cs.print("La revedere.")
                return

        while True:
            clear(self.cs)
            afis_hdr(self.cs)
            op = alege_meniu(
                "Meniu principal",
                [
                    OptMeniu("signup", "Sign up"),
                    OptMeniu("login", "Login"),
                    OptMeniu("exit", "Exit"),
                ],
                txt_ok="Continua",
                txt_cancel="Exit",
                cs=self.cs,
            )
            if op in (None, "exit"):
                self.cs.print("La revedere.")
                return
            try:
                if op == "signup":
                    usr = self._citeste_non_gol("Username > ")
                    par = self._citeste_non_gol("Parola > ", secret=True)
                    ses = ruleaza_cu_loading(self.cs, "Creez contul...", lambda: self.app.auth.signup(usr, par))
                    self._salveaza_autologin(ses)
                    self.cs.print("Cont creat. Esti logat.")
                    rez = self.meniu_usr(ses)
                    if rez == "exit":
                        self.cs.print("La revedere.")
                        return
                elif op == "login":
                    usr = self._citeste_non_gol("Username > ")
                    par = self._citeste_non_gol("Parola > ", secret=True)
                    ses = ruleaza_cu_loading(self.cs, "Autentificare...", lambda: self.app.auth.login(usr, par))
                    self._salveaza_autologin(ses)
                    self.cs.print("Login reusit.")
                    rez = self.meniu_usr(ses)
                    if rez == "exit":
                        self.cs.print("La revedere.")
                        return
            except Exception as exc:
                self.cs.print(f"Eroare: {exc}")
                _ = citeste_txt("Apasa Enter pentru a continua...")


def main() -> None:
    try:
        cere_tty()
    except RuntimeError as exc:
        print(exc)
        raise SystemExit(1)

    cs = mk_console()
    try:
        app = AppDis.din_env()
    except Exception as exc:
        cs.print(f"Eroare configurare: {exc}")
        raise SystemExit(1)

    cli = CliDis(app)
    cli.porneste()


if __name__ == "__main__":
    main()
