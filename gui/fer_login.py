from __future__ import annotations

from PySide6.QtCore import Qt, QThreadPool, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.app import AppDis
from src.sesiune_locala import StareLoginLocala

from .fer_main import FerMain
from .workeri import Worker


class FerLogin(QWidget):
    def __init__(self, app: AppDis) -> None:
        super().__init__()
        self.app = app
        self.pool = QThreadPool.globalInstance()
        self.stare = StareLoginLocala(app.cfg)
        self.busy = False
        self._wks: list[Worker] = []
        self.fer_main: FerMain | None = None
        self._init_ui()
        QTimer.singleShot(0, self._autologin_saved)

    def _init_ui(self) -> None:
        self.setWindowTitle("DisStore // Access")
        self.setObjectName("appRoot")
        self.resize(920, 560)

        self.lbl_eyebrow = QLabel("DISSTORE CONTROL ACCESS")
        self.lbl_eyebrow.setObjectName("eyebrow")
        self.lbl_titlu = QLabel("Discord vault access")
        self.lbl_titlu.setObjectName("titlu")
        self.lbl_sub = QLabel("Signed sessions are stored locally in .state/.dt.st and restored on launch.")
        self.lbl_sub.setObjectName("subtitlu")
        self.lbl_sub.setWordWrap(True)
        self.lbl_meta = QLabel("Use the saved session, or enter credentials to create a new one.")
        self.lbl_meta.setObjectName("meta")
        self.lbl_meta.setWordWrap(True)
        self.lbl_chip = QLabel("LOCAL SESSION MEMORY")
        self.lbl_chip.setObjectName("chip")
        self.lbl_chip2 = QLabel("ENCRYPTED")
        self.lbl_chip2.setObjectName("chip")
        self.in_usr = QLineEdit()
        self.in_usr.setPlaceholderText("Username")
        self.in_usr.setClearButtonEnabled(True)
        self.in_par = QLineEdit()
        self.in_par.setPlaceholderText("Parola")
        self.in_par.setEchoMode(QLineEdit.EchoMode.Password)
        self.in_par.setClearButtonEnabled(True)

        self.prg = QProgressBar()
        self.prg.setRange(0, 0)
        self.prg.setVisible(False)

        self.btn_login = QPushButton("Login")
        self.btn_login.setObjectName("btnPrimar")
        self.btn_sign = QPushButton("Sign Up")
        self.btn_sign.setObjectName("btnSoft")
        self.btn_login.setMinimumHeight(40)
        self.btn_sign.setMinimumHeight(40)

        left = QFrame()
        left.setObjectName("card")
        lay_left = QVBoxLayout()
        lay_left.setContentsMargins(24, 24, 24, 24)
        lay_left.setSpacing(14)
        lay_left.addWidget(self.lbl_eyebrow)
        lay_left.addWidget(self.lbl_titlu)
        lay_left.addWidget(self.lbl_sub)
        lay_left.addWidget(self.lbl_meta)

        chip_row = QHBoxLayout()
        chip_row.setSpacing(8)
        chip_row.addWidget(self.lbl_chip)
        chip_row.addWidget(self.lbl_chip2)
        chip_row.addStretch(1)
        lay_left.addLayout(chip_row)
        sign_lbl = QLabel("SIGNAL")
        sign_lbl.setObjectName("meta")
        sign_txt = QLabel("The GUI will try the saved session first, then fall back to manual login.")
        sign_txt.setObjectName("panelHint")
        sign_txt.setWordWrap(True)
        lay_left.addWidget(sign_lbl)
        lay_left.addWidget(sign_txt)
        lay_left.addStretch(1)
        left.setLayout(lay_left)

        right = QFrame()
        right.setObjectName("card")
        lay_card = QVBoxLayout()
        lay_card.setContentsMargins(24, 24, 24, 24)
        lay_card.setSpacing(12)
        title = QLabel("ACCESS FORM")
        title.setObjectName("panelTitle")
        hint = QLabel("Type credentials or let the remembered session take over.")
        hint.setObjectName("panelHint")
        self.lbl_state = QLabel("Waiting for saved session...")
        self.lbl_state.setObjectName("meta")
        lay_card.addWidget(title)
        lay_card.addWidget(hint)
        lay_card.addSpacing(4)
        lay_card.addWidget(QLabel("User"))
        lay_card.addWidget(self.in_usr)
        lay_card.addWidget(QLabel("Parola"))
        lay_card.addWidget(self.in_par)
        lay_card.addWidget(self.prg)

        lay_btn = QHBoxLayout()
        lay_btn.setSpacing(10)
        lay_btn.addWidget(self.btn_login)
        lay_btn.addWidget(self.btn_sign)
        lay_card.addLayout(lay_btn)
        lay_card.addWidget(self.lbl_state)
        right.setLayout(lay_card)

        root = QHBoxLayout()
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)
        root.addWidget(left, 1)
        root.addWidget(right, 1)
        self.setLayout(root)

        self.btn_login.clicked.connect(self.login)
        self.btn_sign.clicked.connect(self.signup)
        self.in_par.returnPressed.connect(self.login)

    def _date(self) -> tuple[str, str]:
        usr = self.in_usr.text().strip()
        par = self.in_par.text().strip()
        if not usr or not par:
            raise ValueError("Completeaza username si parola")
        return usr, par

    def _salveaza_sesiune(self, usr: str, par: str) -> None:
        self.stare.salveaza(usr, par)

    def _sterge_sesiune(self) -> None:
        self.stare.sterge()

    def _ero(self, txt: str) -> None:
        QMessageBox.critical(self, "Eroare", txt)

    def _set_busy(self, busy: bool, msg: str = "") -> None:
        self.busy = busy
        self.prg.setVisible(busy)
        if busy:
            self.lbl_state.setText(msg)
        self.btn_login.setEnabled(not busy)
        self.btn_sign.setEnabled(not busy)
        self.in_usr.setEnabled(not busy)
        self.in_par.setEnabled(not busy)

    def _deschide_main(self, ses) -> None:
        self._salveaza_sesiune(ses.usr, ses.par)
        self.fer_main = FerMain(self.app, ses)
        self.fer_main.show()
        self.hide()

    def _run_auth(self, fn, msg: str, usr: str, par: str, *, clear_saved_on_fail: bool) -> None:
        if self.busy:
            return
        self._set_busy(True, msg)
        wk = Worker(fn, usr, par)
        self._wks.append(wk)
        wk.sem.gata.connect(self._deschide_main)
        wk.sem.ero.connect(lambda txt: self._on_auth_fail(txt, clear_saved_on_fail=clear_saved_on_fail))
        wk.sem.fin.connect(lambda: self._set_busy(False))
        wk.sem.fin.connect(lambda: self._wks.remove(wk) if wk in self._wks else None)
        self.pool.start(wk)

    def _on_auth_fail(self, txt: str, *, clear_saved_on_fail: bool) -> None:
        if clear_saved_on_fail:
            self._sterge_sesiune()
            self.lbl_state.setText("Saved session failed. Enter credentials again.")
        else:
            self.lbl_state.setText("Login failed. Session file was left untouched.")
        self._ero(txt)

    def _autologin_saved(self) -> None:
        try:
            dat = self.stare.incarca()
        except Exception as exc:
            self._sterge_sesiune()
            self.lbl_state.setText("Saved session was unreadable and was cleared.")
            self._ero(str(exc))
            return
        if dat is None:
            self.lbl_state.setText("No saved session found.")
            return
        usr, par = dat
        self.in_usr.setText(usr)
        self.in_par.setText(par)
        self._run_auth(self.app.auth.login, "Autologin in curs...", usr, par, clear_saved_on_fail=True)

    def login(self) -> None:
        try:
            usr, par = self._date()
        except Exception as exc:
            self._ero(str(exc))
            return
        self._run_auth(self.app.auth.login, "Autentificare in curs...", usr, par, clear_saved_on_fail=False)

    def signup(self) -> None:
        try:
            usr, par = self._date()
        except Exception as exc:
            self._ero(str(exc))
            return
        self._run_auth(self.app.auth.signup, "Creez contul...", usr, par, clear_saved_on_fail=False)
