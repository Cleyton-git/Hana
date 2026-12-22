
import random

from PySide6.QtCore import QObject, QTimer


class Blink(QObject):

    def __init__(self, controller):
        super().__init__(controller)

        self.controller = controller

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.piscar)

        self.agendar_piscada()

    def agendar_piscada(self):
        self.timer.start(random.randint(2500, 6000))

    def piscar(self):

        if self.controller.ocupada:
            self.agendar_piscada()
            return

        self.controller.iniciar_piscada()

        QTimer.singleShot(
            130,
            self.voltar_normal
        )

    def voltar_normal(self):
        self.controller.finalizar_piscada()
        self.agendar_piscada()
