from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox

DIR_ROOT = Path(__file__).resolve().parent.parent
if str(DIR_ROOT) not in sys.path:
    sys.path.insert(0, str(DIR_ROOT))

from src.app import AppDis

from gui.fer_login import FerLogin
from gui.stil import aplica_stil


def main() -> None:
    qapp = QApplication(sys.argv)
    aplica_stil(qapp)
    try:
        app_dis = AppDis.din_env()
    except Exception as exc:
        QMessageBox.critical(None, "Configurare invalida", str(exc))
        raise SystemExit(1)

    fer = FerLogin(app_dis)
    fer.show()
    raise SystemExit(qapp.exec())


if __name__ == "__main__":
    main()
