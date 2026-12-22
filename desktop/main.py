
import sys
import ctypes
from pathlib import Path

from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from desktop.animacoes.controlador import AnimationController
from desktop.sinais import SinaisDesktop
from desktop.animacoes.arrastar import Arrastar


class HanaDesktop(QLabel):

    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        caminho = Path(__file__).resolve().parent / "assets" / "hana"

        self.imagem = QPixmap(str(caminho / "normal.png"))

        if self.imagem.isNull():
            raise FileNotFoundError(
                "Não foi possível carregar normal.png"
            )

        # Tamanho fixo da área da Hana
        self.resize(280, 400)

        tela = QApplication.primaryScreen().geometry()

        x = 1500
        y = tela.height() - self.height() + 42

        self.move(x, y)

        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents,
            False
        )

        self.animacoes = AnimationController(
            self,
            caminho
        )

        self.arrastar = Arrastar(
            self,
            self.animacoes
        )


def iniciar_desktop():

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    hana = HanaDesktop()
    hana.sinais = SinaisDesktop()

    hana.sinais.fala_iniciada.connect(
        hana.animacoes.iniciar_fala
    )

    hana.sinais.fala_finalizada.connect(
        hana.animacoes.finalizar_fala
    )

    hana.show()

    ctypes.windll.user32.SetWindowPos(
        int(hana.winId()),
        -1,
        0, 0, 0, 0,
        0x0001 | 0x0002 | 0x0010
    )

    return app, hana


if __name__ == "__main__":
    app, hana = iniciar_desktop()
    sys.exit(app.exec())
