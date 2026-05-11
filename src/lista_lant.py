from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator


@dataclass
class Nod:
    idx: int
    val: str
    nxt: "Nod | None" = None


class ListaLantuita:
    def __init__(self) -> None:
        self.cap: Nod | None = None
        self.coada: Nod | None = None
        self.cnt = 0

    def __len__(self) -> int:
        return self.cnt

    def adauga_sf(self, idx: int, val: str) -> None:
        nod = Nod(idx=idx, val=val)
        if self.cap is None:
            self.cap = nod
            self.coada = nod
            self.cnt = 1
            return
        assert self.coada is not None
        self.coada.nxt = nod
        self.coada = nod
        self.cnt += 1

    def ins_sort(self, idx: int, val: str) -> None:
        nod_nou = Nod(idx=idx, val=val)
        if self.cap is None:
            self.cap = nod_nou
            self.coada = nod_nou
            self.cnt = 1
            return

        if idx < self.cap.idx:
            nod_nou.nxt = self.cap
            self.cap = nod_nou
            self.cnt += 1
            return

        ant = None
        crt = self.cap
        while crt is not None and crt.idx < idx:
            ant = crt
            crt = crt.nxt

        if crt is not None and crt.idx == idx:
            crt.val = val
            return

        assert ant is not None
        ant.nxt = nod_nou
        nod_nou.nxt = crt
        if crt is None:
            self.coada = nod_nou
        self.cnt += 1

    def it_nod(self) -> Iterator[Nod]:
        crt = self.cap
        while crt is not None:
            yield crt
            crt = crt.nxt

    def in_lista(self) -> list[tuple[int, str]]:
        return [(nod.idx, nod.val) for nod in self.it_nod()]

