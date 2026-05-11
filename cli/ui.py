from __future__ import annotations

import importlib
import os
import re
import sys
from dataclasses import dataclass, field
from getpass import getpass
from pathlib import Path
from typing import Any, Callable

if os.name == "nt":
    import msvcrt
else:
    import fcntl
    import select
    import termios
    import tty

_dep: dict[str, Any] = {}


class EroDep(RuntimeError):
    pass


@dataclass(frozen=True)
class OptMeniu:
    cod: str
    et: str
    alias: tuple[str, ...] = field(default_factory=tuple)


def cmd_install_dep() -> str:
    return "python -m pip install -r requirements.txt"


def asigura_dep_premium() -> None:
    if _dep:
        return
    try:
        m_console = importlib.import_module("rich.console")
        m_live = importlib.import_module("rich.live")
        m_panel = importlib.import_module("rich.panel")
        m_table = importlib.import_module("rich.table")
        m_status = importlib.import_module("rich.status")
    except ModuleNotFoundError as exc:
        mod = exc.name or "rich"
        raise EroDep(
            "CLI text-driven cu animatii necesita rich.\n"
            f"Lipseste: {mod}\n"
            f"Ruleaza: {cmd_install_dep()}"
        ) from exc

    _dep["Console"] = getattr(m_console, "Console")
    _dep["Live"] = getattr(m_live, "Live")
    _dep["Panel"] = getattr(m_panel, "Panel")
    _dep["Table"] = getattr(m_table, "Table")
    _dep["Status"] = getattr(m_status, "Status")


def _d(nm: str):
    asigura_dep_premium()
    return _dep[nm]


def _hard_clear_enabled() -> bool:
    raw = os.getenv("DISSTORE_HARD_CLEAR", "").strip().lower()
    return raw in {"1", "true", "yes", "on"}


def _norm(txt: str) -> str:
    return re.sub(r"\s+", " ", txt.strip().lower())


def _slug(txt: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", _norm(txt)).strip()


def _aliases(opt: OptMeniu) -> set[str]:
    rez = {_norm(opt.cod), _slug(opt.cod), _norm(opt.et), _slug(opt.et)}
    rez.update(_norm(a) for a in opt.alias)
    rez.update(_slug(a) for a in opt.alias)
    rez.update(part for part in _slug(opt.et).split() if len(part) > 2)
    rez.update(part for part in _slug(opt.cod).split() if len(part) > 1)
    return {v for v in rez if v}


def _resolve_choice(raw: str, opt: list[OptMeniu]) -> str | None:
    val = _norm(raw)
    if not val:
        return None

    if val.isdigit():
        idx = int(val) - 1
        if 0 <= idx < len(opt):
            return opt[idx].cod

    matches: list[str] = []
    for o in opt:
        als = _aliases(o)
        if val in als or any(a.startswith(val) for a in als):
            matches.append(o.cod)

    if len(matches) == 1:
        return matches[0]

    exact = [o.cod for o in opt if val == _norm(o.cod) or val == _slug(o.cod) or val == _norm(o.et) or val == _slug(o.et)]
    if len(exact) == 1:
        return exact[0]

    cancels = {"cancel", "quit", "q", "back", "inapoi", "renunta", "renunt", "anuleaza", "anulat"}
    if val in cancels:
        return None

    return "__ambig__" if matches or exact else "__invalid__"


class _Status:
    def __init__(self, msg: str) -> None:
        self.msg = msg

    def __enter__(self):
        print(f"[work] {self.msg}")
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class ConsoleTxt:
    def print(self, *args, **kwargs) -> None:  # noqa: ARG002
        if not args:
            print()
            return
        print(" ".join(str(a) for a in args))

    def status(self, msg: str, spinner: str = "dots"):  # noqa: ARG002
        return _Status(msg)

    def clear(self) -> None:
        if not are_tty():
            print("\n" * 2)
            return
        if _hard_clear_enabled():
            print("\033[2J\033[H", end="")
            return
        # Soft redraw: move to top and clear viewport without growing scroll output.
        print("\033[H\033[J", end="")


class ConsoleRich(ConsoleTxt):
    def __init__(self) -> None:
        self.console = _d("Console")(force_terminal=are_tty(), color_system="auto", soft_wrap=True)

    def print(self, *args, **kwargs) -> None:  # noqa: ARG002
        self.console.print(*args, **kwargs)

    def status(self, msg: str, spinner: str = "dots"):
        return self.console.status(msg, spinner=spinner)

    def clear(self) -> None:
        if not are_tty():
            self.console.print("\n" * 2)
            return
        if _hard_clear_enabled():
            self.console.clear()
            return
        # Soft redraw for page transitions.
        self.console.file.write("\033[H\033[J")
        self.console.file.flush()


def mk_console() -> ConsoleTxt:
    if are_tty():
        try:
            asigura_dep_premium()
            return ConsoleRich()
        except EroDep:
            return ConsoleTxt()
    return ConsoleTxt()


def curata_cale(cale: str) -> str:
    val = cale.strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1].strip()
    return val


def are_tty() -> bool:
    return bool(sys.stdin.isatty() and sys.stdout.isatty())


def cere_tty() -> None:
    if not are_tty():
        raise RuntimeError("CLI text-driven ruleaza doar in terminal interactiv (TTY).")


def clear(cs: ConsoleTxt) -> None:
    cs.clear()


def _ascii_logo() -> str:
    return "\n".join(
        [
            " ____  _     ____  _____ _______ ____  ____  _____ ",
            "|  _ \\| |   / ___||_   _|  _   / ___||  _ \\| ____|",
            "| | | | |   \\___ \\  | | | | |  \\___ \\| |_) |  _|  ",
            "| |_| | |___ ___) | | | | |_| | ___) |  _ <| |___ ",
            "|____/|_____|____/  |_| |_____/ |____/|_| \\_\\_____|",
        ]
    )


def afis_hdr(cs: ConsoleTxt, usr: str | None = None, sterge_dupa: bool | None = None) -> None:
    lns = [
        "[bold]" + _ascii_logo() + "[/bold]",
        "",
        "[bold]MULTI-TOOL MODE[/bold]  |  secure discord-backed file storage",
        "[dim]Navigation: number, code, label, alias, ↑↓ / k j, Enter, Esc[/dim]",
    ]
    if usr:
        lns.append(f"[bold]Session:[/bold] {usr}")
    if sterge_dupa is not None:
        state = "ON" if sterge_dupa else "OFF"
        lns.append(f"[bold]Auto-delete after download:[/bold] {state}")
    subt = "\n".join(lns)

    if isinstance(cs, ConsoleRich):
        panel = _d("Panel")
        cs.print(panel.fit(subt, title="[bold]DISSTORE MULTI-TOOL[/bold]", border_style="white"))
        return

    cs.print("=======================================================================")
    cs.print(_ascii_logo())
    cs.print("MULTI-TOOL MODE | secure discord-backed file storage")
    cs.print("Navigation: number | code | label | alias | arrows/kj | Enter | Esc")
    if usr:
        cs.print(f"Session: {usr}")
    if sterge_dupa is not None:
        cs.print(f"Auto-delete after download: {'ON' if sterge_dupa else 'OFF'}")
    cs.print("=======================================================================")


def _menu_text(titlu: str, opt: list[OptMeniu], txt_ok: str, txt_cancel: str) -> str:
    sep = "=" * max(52, len(titlu) + 6)
    lns = [sep, f"{titlu}".upper(), sep, ""]
    for idx, o in enumerate(opt, start=1):
        alias = ", ".join(sorted(_aliases(o)))
        lns.append(f" [{idx:>2}] {o.et}  <{o.cod}>")
        if alias:
            lns.append(f"      aliases :: {alias}")
    lns.extend(
        [
            "",
            "-" * len(sep),
            f"ACTION: {txt_ok} | BACK: {txt_cancel}",
            "INPUT: number, code, label, alias",
            "KEYS : ↑↓ / k j move | Enter select | Esc cancel | ? help",
        ]
    )
    return "\n".join(lns)


def _menu_panel(titlu: str, opt: list[OptMeniu], txt_ok: str, txt_cancel: str, sel: int, buf: str) -> str:
    lns = [f"[bold]{titlu.upper()}[/bold]", ""]
    for idx, o in enumerate(opt, start=1):
        mk = "[bold]>[/bold]" if idx - 1 == sel else "[dim]-[/dim]"
        alias = ", ".join(sorted(_aliases(o)))
        lns.append(f"{mk} [bold]{idx:>2}[/bold]  {o.et} [dim]<{o.cod}>[/dim]")
        if alias:
            lns.append(f"   [dim]aliases :: {alias}[/dim]")
    lns.extend(
        [
            "",
            f"[dim]ACTION: {txt_ok} | BACK: {txt_cancel}[/dim]",
            "[dim]INPUT: number, code, label, alias[/dim]",
            "[dim]KEYS: ↑↓ / k j | Enter | Esc | ?[/dim]",
            "",
            f"[bold]INPUT[/bold] :: {buf or '[dim]-[/dim]'}",
        ]
    )
    return "\n".join(lns)


def _read_key() -> str:
    if os.name == "nt":
        ch = msvcrt.getwch()
        if ch in {"\r", "\n"}:
            return "enter"
        if ch in {"\b"}:
            return "backspace"
        if ch == "\x1b":
            return "esc"
        if ch in {"\x00", "\xe0"}:
            key_code = msvcrt.getwch()
            arrows = {"H": "up", "P": "down", "M": "right", "K": "left"}
            return arrows.get(key_code, "esc")
        return ch

    # Use os.read() exclusively (unbuffered) so that the escape sequence bytes
    # are never split between Python's stdio buffer and the raw fd. Mixing
    # sys.stdin.read() (buffered) with os.read() was the root cause: Python
    # could buffer the full \x1b[A sequence on the first read, leaving nothing
    # for the subsequent os.read() call, which then caused [A or [B to leak
    # into the menu input buffer as printable characters.
    fd = sys.stdin.fileno()
    try:
        ch_raw = os.read(fd, 1)
    except OSError:
        return "enter"
    if not ch_raw:
        return "enter"
    ch = ch_raw.decode("utf-8", errors="replace")

    if ch == "\x1b":
        # Wait up to 50 ms for the rest of the escape sequence.
        # A bare Esc keypress produces no follow-up bytes and times out cleanly.
        ready, _, _ = select.select([fd], [], [], 0.05)
        if ready:
            next_bytes = os.read(fd, 6)
            if next_bytes.startswith(b"[") and len(next_bytes) > 1:
                key_code = chr(next_bytes[1])
                arrows = {"A": "up", "B": "down", "C": "right", "D": "left"}
                if key_code in arrows:
                    return arrows[key_code]
        return "esc"

    if ch in {"\r", "\n"}:
        return "enter"
    if ch in {"\x7f", "\b"}:
        return "backspace"

    return ch


def _interactive_meniu(
    titlu: str,
    opt: list[OptMeniu],
    *,
    txt_ok: str,
    txt_cancel: str,
    cs: ConsoleTxt,
) -> str | None:
    fd = None
    old = None
    sel = 0
    buf = ""
    nota = ""

    def _render_panel() -> Any:
        panel = _d("Panel")
        body = _menu_panel(titlu, opt, txt_ok, txt_cancel, sel, buf)
        if nota:
            body += f"\n\n[dim]{nota}[/dim]"
        return panel.fit(body, border_style="white")

    try:
        if os.name != "nt":
            fd = sys.stdin.fileno()
            old = termios.tcgetattr(fd)
            tty.setcbreak(fd)
        if isinstance(cs, ConsoleRich) and not _hard_clear_enabled():
            Live = _d("Live")
            with Live(_render_panel(), console=cs.console, refresh_per_second=20, transient=False) as live:
                while True:
                    live.update(_render_panel(), refresh=True)
                    key = _read_key()
                    if key == "up" or key == "k":  # vim-style up
                        sel = (sel - 1) % len(opt)
                        buf = ""
                        nota = ""
                        continue
                    if key == "down" or key == "j":  # vim-style down
                        sel = (sel + 1) % len(opt)
                        buf = ""
                        nota = ""
                        continue
                    if key == "esc":
                        if not buf:
                            return None
                        buf = ""
                        nota = ""
                        continue
                    if key == "backspace":
                        buf = buf[:-1]
                        nota = ""
                        if buf:
                            rez = _resolve_choice(buf, opt)
                            if rez not in ("__ambig__", "__invalid__", None):
                                for idx, o in enumerate(opt):
                                    if o.cod == rez:
                                        sel = idx
                                        break
                        continue
                    if key == "enter":
                        if not buf:
                            return opt[sel].cod
                        rez = _resolve_choice(buf, opt)
                        if rez in {"__ambig__", "__invalid__"}:
                            nota = "Optiune invalida/ambigua. Foloseste indexul, codul sau un alias clar."
                            buf = ""
                            continue
                        return rez
                    if len(key) == 1 and key.isprintable():
                        buf += key
                        nota = ""
                        rez = _resolve_choice(buf, opt)
                        if rez in {"__ambig__", "__invalid__"} or rez is None:
                            continue
                        for idx, o in enumerate(opt):
                            if o.cod == rez:
                                sel = idx
                                break
        else:
            while True:
                cs.clear()
                if isinstance(cs, ConsoleRich):
                    cs.print(_render_panel())
                else:
                    cs.print(_menu_panel(titlu, opt, txt_ok, txt_cancel, sel, buf))
                key = _read_key()
                if key == "up" or key == "k":  # vim-style up
                    sel = (sel - 1) % len(opt)
                    buf = ""
                    continue
                if key == "down" or key == "j":  # vim-style down
                    sel = (sel + 1) % len(opt)
                    buf = ""
                    continue
                if key == "esc":
                    if not buf:
                        return None
                    buf = ""
                    continue
                if key == "backspace":
                    buf = buf[:-1]
                    if buf:
                        rez = _resolve_choice(buf, opt)
                        if rez not in ("__ambig__", "__invalid__", None):
                            for idx, o in enumerate(opt):
                                if o.cod == rez:
                                    sel = idx
                                    break
                    continue
                if key == "enter":
                    if not buf:
                        return opt[sel].cod
                    rez = _resolve_choice(buf, opt)
                    if rez in {"__ambig__", "__invalid__"}:
                        cs.print("Optiune invalida sau ambigua. Foloseste indexul, codul sau un alias clar.")
                        buf = ""
                        continue
                    return rez
                if len(key) == 1 and key.isprintable():
                    buf += key
                    rez = _resolve_choice(buf, opt)
                    if rez == "__ambig__":
                        continue
                    if rez == "__invalid__":
                        continue
                    if rez is None:
                        continue
                    for idx, o in enumerate(opt):
                        if o.cod == rez:
                            sel = idx
                            break
    finally:
        if fd is not None and old is not None:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


def alege_meniu(
    titlu: str,
    opt: list[OptMeniu],
    *,
    txt_ok: str = "Executa",
    txt_cancel: str = "Inapoi",
    cs: ConsoleTxt | None = None,
) -> str | None:
    if not opt:
        return None

    cs = cs or mk_console()
    if are_tty() and isinstance(cs, ConsoleRich):
        return _interactive_meniu(titlu, opt, txt_ok=txt_ok, txt_cancel=txt_cancel, cs=cs)
    while True:
        if isinstance(cs, ConsoleRich):
            panel = _d("Panel")
            cs.print(panel.fit(_menu_text(titlu, opt, txt_ok, txt_cancel), border_style="white"))
        else:
            cs.print(_menu_text(titlu, opt, txt_ok, txt_cancel))
        raw = citeste_txt("> ")
        if raw.strip() in {"?", "help", "/help"}:
            cs.print("Accepted input: number, code, label, alias, cancel/back/exit, ?")
            continue
        rez = _resolve_choice(raw, opt)
        if rez == "__ambig__":
            cs.print("Optiune ambigua. Foloseste numarul din lista.")
            continue
        if rez == "__invalid__":
            cs.print("Optiune invalida. Incearca din nou.")
            continue
        return rez


def citeste_txt(lbl: str, *, secret: bool = False) -> str:
    if secret and are_tty():
        return getpass(lbl).strip()
    return input(lbl).strip()


def dialog_cale_fis() -> str | None:
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.update()
        cale = filedialog.askopenfilename(title="Alege fisier pentru upload")
        root.destroy()
        return curata_cale(cale) if cale else None
    except Exception:
        return None


def alege_cale_fis(cs: ConsoleTxt) -> str | None:
    op = alege_meniu(
        "Selectie fisier upload",
        [
            OptMeniu("paste", "Lipeste / drag-and-drop calea fisierului", ("paste", "path", "text")),
            OptMeniu("pick", "Deschide file selector", ("pick", "browse", "file")),
            OptMeniu("cancel", "Anuleaza", ("cancel", "back")),
        ],
        txt_ok="Alege",
        txt_cancel="Renunta",
        cs=cs,
    )
    if op in (None, "cancel"):
        return None
    if op == "pick":
        cale = dialog_cale_fis()
        if not cale:
            cs.print("File selector indisponibil sau anulat.")
            return None
        return cale
    raw = citeste_txt("Cale fisier > ")
    cale = curata_cale(raw)
    if not cale:
        return None
    return cale


def tabel_meta(metas: list[dict[str, Any]]) -> Any:
    if not metas:
        return ""

    try:
        Table = _d("Table")
    except EroDep:
        id_w = 16
        nm_w = 32
        b_w = 12
        f_w = 8
        sep = f"+{'-' * id_w}+{'-' * nm_w}+{'-' * b_w}+{'-' * f_w}+"
        hdr = f"|{'ID'.ljust(id_w)}|{'Nume'.ljust(nm_w)}|{'Bytes'.rjust(b_w)}|{'Frag'.rjust(f_w)}|"
        lns = [sep, hdr, sep]
        for m in metas:
            lns.append(
                f"|{str(m.get('id', '')).ljust(id_w)[:id_w]}"
                f"|{str(m.get('nm_full', '')).ljust(nm_w)[:nm_w]}"
                f"|{str(m.get('dim_bin', '')).rjust(b_w)[:b_w]}"
                f"|{str(m.get('cnt_frag', '')).rjust(f_w)[:f_w]}|"
            )
        lns.append(sep)
        return "\n".join(lns)

    tab = Table(title="Fisiere stocate", expand=False)
    tab.add_column("ID", overflow="fold", style="white")
    tab.add_column("Nume", overflow="fold", style="white")
    tab.add_column("Bytes", justify="right", style="white")
    tab.add_column("Frag", justify="right", style="white")
    for m in metas:
        tab.add_row(str(m.get("id", "")), str(m.get("nm_full", "")), str(m.get("dim_bin", "")), str(m.get("cnt_frag", "")))
    return tab


def afis_empty(cs: ConsoleTxt, txt: str) -> None:
    if isinstance(cs, ConsoleRich):
        cs.print(f"[dim]- {txt}[/dim]")
        return
    cs.print(f"- {txt}")


def ruleaza_cu_loading(cs: ConsoleTxt, msg: str, fn: Callable[[], Any]) -> Any:
    with cs.status(f"{msg}"):
        return fn()


def valida_fis_local(cale: str) -> Path:
    pth = Path(cale).expanduser().resolve()
    if not pth.exists() or not pth.is_file():
        raise FileNotFoundError(f"Fisier inexistent: {pth}")
    return pth
