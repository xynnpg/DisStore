from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QThreadPool, QTimer, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.app import AppDis
from src.modele import SesUsr
from src.sesiune_locala import StareLoginLocala

from .workeri import Worker


class FerMain(QMainWindow):
    def __init__(self, app: AppDis, ses: SesUsr) -> None:
        super().__init__()
        self.app = app
        self.ses = ses
        self.stare = StareLoginLocala(app.cfg)
        self.pool = QThreadPool.globalInstance()
        self.busy = False
        self._wks: list[Worker] = []
        self.lst_meta: list[dict] = []
        self._init_ui()
        self.refresh()

    def _init_ui(self) -> None:
        self.setWindowTitle(f"DisStore // {self.ses.usr}")
        self.setObjectName("appRoot")
        self.resize(1280, 820)

        ctr = QWidget()
        lay = QVBoxLayout()
        lay.setContentsMargins(22, 22, 22, 22)
        lay.setSpacing(16)

        top = QFrame()
        top.setObjectName("card")
        lay_top = QHBoxLayout()
        lay_top.setContentsMargins(18, 18, 18, 18)
        lay_top.setSpacing(18)
        left_top = QVBoxLayout()
        self.lbl_eyebrow = QLabel("DASHBOARD / FILE VAULT")
        self.lbl_eyebrow.setObjectName("eyebrow")
        self.lbl_usr = QLabel("Secure storage control")
        self.lbl_usr.setObjectName("titlu")
        self.lbl_sub = QLabel(f"Session user: {self.ses.usr}")
        self.lbl_sub.setObjectName("subtitlu")
        self.lbl_sub.setWordWrap(True)
        self.lbl_meta = QLabel("Encrypted session file: .state/.dt.st")
        self.lbl_meta.setObjectName("meta")
        self.lbl_meta.setWordWrap(True)
        left_top.addWidget(self.lbl_eyebrow)
        left_top.addWidget(self.lbl_usr)
        left_top.addWidget(self.lbl_sub)
        left_top.addWidget(self.lbl_meta)
        lay_top.addLayout(left_top, 2)

        right_top = QVBoxLayout()
        right_top.setSpacing(8)
        self.lbl_count = QLabel("0 FILES")
        self.lbl_count.setObjectName("chip")
        self.lbl_save = QLabel("LOCAL SAVE ENABLED")
        self.lbl_save.setObjectName("chip")
        self.lbl_toggle = QLabel("REMOTE DELETE OFF")
        self.lbl_toggle.setObjectName("chip")
        self.chk_sterge = QCheckBox("Delete remote after download")
        right_top.addWidget(self.lbl_count)
        right_top.addWidget(self.lbl_save)
        right_top.addWidget(self.lbl_toggle)
        right_top.addWidget(self.chk_sterge)
        right_top.addStretch(1)
        lay_top.addLayout(right_top, 1)
        top.setLayout(lay_top)

        act = QFrame()
        act.setObjectName("card")
        lay_act = QHBoxLayout()
        lay_act.setContentsMargins(16, 16, 16, 16)
        lay_act.setSpacing(10)
        self.btn_refresh = QPushButton("Refresh")
        self.btn_up = QPushButton("Upload")
        self.btn_up.setObjectName("btnPrimar")
        self.btn_down = QPushButton("Download")
        self.btn_down.setObjectName("btnSoft")
        self.btn_del = QPushButton("Delete remote")
        self.btn_del.setObjectName("btnSoft")
        self.in_filtru = QLineEdit()
        self.in_filtru.setPlaceholderText("Filtreaza dupa id / nume...")
        lay_act.addWidget(self.btn_refresh)
        lay_act.addWidget(self.btn_up)
        lay_act.addWidget(self.btn_down)
        lay_act.addWidget(self.btn_del)
        lay_act.addStretch(1)
        lay_act.addWidget(self.in_filtru, 1)
        act.setLayout(lay_act)

        self.tbl = QTableWidget(0, 4)
        self.tbl.setHorizontalHeaderLabels(["ID", "Nume", "Bytes", "Frag"])
        self.tbl.setSortingEnabled(True)
        self.tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tbl.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.horizontalHeader().setStretchLastSection(True)
        self.tbl.setAlternatingRowColors(True)
        self.tbl.setShowGrid(False)
        self.tbl.verticalHeader().setDefaultSectionSize(34)
        self.tbl.setWordWrap(False)

        self.lbl_empty = QLabel("Nu exista fisiere inca. Incarca primul fisier pentru a incepe.")
        self.lbl_empty.setObjectName("meta")
        self.lbl_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_empty.setMinimumHeight(64)
        self.lbl_empty.setWordWrap(True)

        self.prg = QProgressBar()
        self.prg.setRange(0, 0)
        self.prg.setVisible(False)

        self.log = QTextEdit()
        self.log.setPlaceholderText("Jurnal activitati...")
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(220)

        self.pnl_left = QFrame()
        self.pnl_left.setObjectName("card")
        lay_left = QVBoxLayout()
        lay_left.setContentsMargins(16, 16, 16, 16)
        lay_left.setSpacing(12)
        left_hdr = QHBoxLayout()
        left_title = QLabel("STORED FILES")
        left_title.setObjectName("panelTitle")
        self.lbl_count2 = QLabel("0 items")
        self.lbl_count2.setObjectName("panelHint")
        left_hdr.addWidget(left_title)
        left_hdr.addStretch(1)
        left_hdr.addWidget(self.lbl_count2)
        lay_left.addLayout(left_hdr)
        lay_left.addWidget(self.tbl, 1)
        lay_left.addWidget(self.lbl_empty)
        self.pnl_left.setLayout(lay_left)

        self.pnl_right = QFrame()
        self.pnl_right.setObjectName("card")
        lay_right = QVBoxLayout()
        lay_right.setContentsMargins(16, 16, 16, 16)
        lay_right.setSpacing(12)
        right_hdr = QVBoxLayout()
        right_title = QLabel("TRANSACTION LOG")
        right_title.setObjectName("panelTitle")
        right_hint = QLabel("Live status, upload/download results, and errors.")
        right_hint.setObjectName("panelHint")
        right_hint.setWordWrap(True)
        right_hdr.addWidget(right_title)
        right_hdr.addWidget(right_hint)
        lay_right.addLayout(right_hdr)
        lay_right.addWidget(self.log, 1)
        self.pnl_right.setLayout(lay_right)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.addWidget(self.pnl_left)
        split.addWidget(self.pnl_right)
        split.setChildrenCollapsible(False)
        split.setStretchFactor(0, 3)
        split.setStretchFactor(1, 2)

        lay.addWidget(top)
        lay.addWidget(act)
        lay.addWidget(self.prg)
        lay.addWidget(split, 1)
        ctr.setLayout(lay)
        self.setCentralWidget(ctr)
        self.statusBar().showMessage("Pregatit")

        self.btn_refresh.clicked.connect(self.refresh)
        self.btn_up.clicked.connect(self.up_fis)
        self.btn_down.clicked.connect(self.down_fis)
        self.btn_del.clicked.connect(self.del_fis)
        self.in_filtru.textChanged.connect(self.filtreaza)
        self.chk_sterge.stateChanged.connect(lambda _: self._update_toggle_label())
        self._update_toggle_label()

    def _stamp(self) -> str:
        return datetime.now().strftime("%H:%M:%S")

    def _log(self, txt: str) -> None:
        self.log.append(f"[{self._stamp()}] {txt}")

    def _ero(self, txt: str) -> None:
        QMessageBox.critical(self, "Eroare", txt)
        self._log(f"Eroare: {txt}")

    def _info(self, txt: str) -> None:
        QMessageBox.information(self, "Info", txt)
        self._log(txt)

    def _set_busy(self, busy: bool, msg: str = "") -> None:
        self.busy = busy
        self.prg.setVisible(busy)
        for btn in (self.btn_refresh, self.btn_up, self.btn_down, self.btn_del):
            btn.setEnabled(not busy)
        self.chk_sterge.setEnabled(not busy)
        self.in_filtru.setEnabled(not busy)
        self.tbl.setEnabled(not busy)
        self.statusBar().showMessage(msg if busy else "Pregatit")

    def _run_async(self, msg: str, fn, on_ok) -> None:
        if self.busy:
            return
        self._set_busy(True, msg)
        self._log(msg)
        wk = Worker(fn)
        self._wks.append(wk)
        wk.sem.gata.connect(on_ok)
        wk.sem.ero.connect(self._ero)
        wk.sem.fin.connect(lambda: self._set_busy(False))
        wk.sem.fin.connect(lambda: self._wks.remove(wk) if wk in self._wks else None)
        self.pool.start(wk)

    def _rows_from_meta(self) -> None:
        self.tbl.setSortingEnabled(False)
        self.tbl.setRowCount(len(self.lst_meta))
        for lin, meta in enumerate(self.lst_meta):
            it_id = QTableWidgetItem(str(meta["id"]))
            it_nm = QTableWidgetItem(str(meta["nm_full"]))
            it_b = QTableWidgetItem(str(meta["dim_bin"]))
            it_f = QTableWidgetItem(str(meta["cnt_frag"]))
            it_id.setData(Qt.ItemDataRole.UserRole, str(meta["id"]))
            self.tbl.setItem(lin, 0, it_id)
            self.tbl.setItem(lin, 1, it_nm)
            self.tbl.setItem(lin, 2, it_b)
            self.tbl.setItem(lin, 3, it_f)
        self.tbl.setSortingEnabled(True)
        self.filtreaza(self.in_filtru.text())
        self.lbl_count.setText(f"{len(self.lst_meta)} FILES")
        self.lbl_count2.setText(f"{len(self.lst_meta)} items")
        self.lbl_empty.setVisible(not self.lst_meta)

    def filtreaza(self, txt: str) -> None:
        q = txt.strip().lower()
        vizibile = 0
        for lin in range(self.tbl.rowCount()):
            id_fis = (self.tbl.item(lin, 0).text() if self.tbl.item(lin, 0) else "").lower()
            nm = (self.tbl.item(lin, 1).text() if self.tbl.item(lin, 1) else "").lower()
            asc = (q in id_fis) or (q in nm)
            self.tbl.setRowHidden(lin, not asc)
            if asc:
                vizibile += 1
        if self.tbl.rowCount() == 0:
            self.lbl_empty.setText("Nu exista fisiere inca. Incarca primul fisier pentru a incepe.")
            self.lbl_empty.setVisible(True)
        elif vizibile == 0:
            self.lbl_empty.setText("Niciun rezultat pentru filtrul curent.")
            self.lbl_empty.setVisible(True)
        else:
            self.lbl_empty.setVisible(False)

    def refresh(self) -> None:
        self._run_async(
            "Preiau metadata...",
            lambda: self.app.stoc.lista_meta(self.ses),
            self._on_refresh_ok,
        )

    def _on_refresh_ok(self, metas) -> None:
        self.lst_meta = list(metas or [])
        self._rows_from_meta()
        self.statusBar().showMessage(f"{len(self.lst_meta)} fisiere")
        self._update_toggle_label()
        if not self.lst_meta:
            self._log("Nu exista fisiere in cont.")
        else:
            self._log(f"Lista actualizata: {len(self.lst_meta)} fisiere.")

    def _id_selectat(self) -> str:
        lin = self.tbl.currentRow()
        if lin < 0:
            raise ValueError("Selecteaza un fisier din tabel.")
        it = self.tbl.item(lin, 0)
        if it is None:
            raise ValueError("Rand invalid.")
        return str(it.data(Qt.ItemDataRole.UserRole) or it.text())

    def up_fis(self) -> None:
        cale, _ = QFileDialog.getOpenFileName(self, "Alege fisier")
        if not cale:
            return
        self._run_async(
            "Upload in curs...",
            lambda: self.app.stoc.incarca(self.ses, cale),
            self._on_up_ok,
        )

    def _on_up_ok(self, meta) -> None:
        self._info(f"Upload OK: id={meta.id_fis}")
        QTimer.singleShot(0, self.refresh)

    def down_fis(self) -> None:
        try:
            id_fis = self._id_selectat()
        except Exception as exc:
            self._ero(str(exc))
            return
        sterge = self.chk_sterge.isChecked()
        self._run_async(
            "Download in curs...",
            lambda: self.app.stoc.descarca(self.ses, id_fis, sterge_remote=sterge),
            self._on_down_ok,
        )

    def _on_down_ok(self, rez) -> None:
        self._info(f"Download OK: {rez.cale}")
        QTimer.singleShot(0, self.refresh)

    def del_fis(self) -> None:
        try:
            id_fis = self._id_selectat()
        except Exception as exc:
            self._ero(str(exc))
            return
        ok = QMessageBox.question(
            self,
            "Confirmare",
            "Stergi fisierul selectat de pe Discord?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ok != QMessageBox.StandardButton.Yes:
            return
        self._run_async(
            "Stergere remota in curs...",
            lambda: self.app.stoc.sterge_fis(self.ses, id_fis),
            self._on_del_ok,
        )

    def _on_del_ok(self, _rez=None) -> None:
        self._info("Stergere remote OK")
        QTimer.singleShot(0, self.refresh)

    def _salveaza_sesiune(self) -> None:
        self.stare.salveaza(self.ses.usr, self.ses.par)

    def _update_toggle_label(self) -> None:
        self.lbl_toggle.setText("REMOTE DELETE ON" if self.chk_sterge.isChecked() else "REMOTE DELETE OFF")

    def closeEvent(self, event) -> None:  # noqa: N802
        self._salveaza_sesiune()
        event.accept()
