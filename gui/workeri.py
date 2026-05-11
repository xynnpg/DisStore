from __future__ import annotations

from typing import Any, Callable

from PySide6.QtCore import QObject, QRunnable, Signal, Slot


class SemW(QObject):
    gata = Signal(object)
    ero = Signal(str)
    fin = Signal()


class Worker(QRunnable):
    def __init__(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.sem = SemW()

    @Slot()
    def run(self) -> None:
        try:
            rez = self.fn(*self.args, **self.kwargs)
            self.sem.gata.emit(rez)
        except Exception as exc:
            self.sem.ero.emit(str(exc))
        finally:
            self.sem.fin.emit()

