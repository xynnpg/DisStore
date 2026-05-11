from __future__ import annotations

from .lista_lant import ListaLantuita


def sparge_txt(txt: str, dim: int) -> list[tuple[int, str]]:
    if dim < 1:
        raise ValueError("dim trebuie > 0")
    if not txt:
        return [(0, "")]
    rez: list[tuple[int, str]] = []
    idx = 0
    for pos in range(0, len(txt), dim):
        rez.append((idx, txt[pos : pos + dim]))
        idx += 1
    return rez


def lista_din_frag(lst_frag: list[tuple[int, str]]) -> ListaLantuita:
    lst = ListaLantuita()
    for idx, val in lst_frag:
        lst.ins_sort(idx, val)
    return lst


def lipeste_lista(lst: ListaLantuita, cnt_asteptat: int) -> str:
    if len(lst) != cnt_asteptat:
        raise ValueError("Numar fragmente incomplet")
    buc: list[str] = []
    idx_exp = 0
    for nod in lst.it_nod():
        if nod.idx != idx_exp:
            raise ValueError("Ordine fragmente invalida")
        buc.append(nod.val)
        idx_exp += 1
    return "".join(buc)

