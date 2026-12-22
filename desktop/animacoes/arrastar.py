from PySide6.QtCore import QObject, QEvent, Qt

class Arrastar(QObject):
    def __init__(self, personagem, animacoes):
        super().__init__(personagem)

        self.personagem = personagem
        self.animacoes = animacoes

        self.arrastando = False
        self.offset = None

        self.personagem.installEventFilter(self)

    def eventFilter(self, objeto, evento):

        if objeto is not self.personagem:
            return False

        # Começou a segurar a personagem
        if evento.type() == QEvent.Type.MouseButtonPress:

            if evento.button() == Qt.MouseButton.LeftButton:

                self.arrastando = True

                posicao_mouse = evento.globalPosition().toPoint()
                self.offset = posicao_mouse - self.personagem.pos()

                self.animacoes.iniciar_puxao()

                return True

        # Movimentação da personagem
        elif evento.type() == QEvent.Type.MouseMove:

            if self.arrastando:

                if evento.buttons() & Qt.MouseButton.LeftButton:

                    posicao_mouse = evento.globalPosition().toPoint()

                    self.personagem.move(
                        posicao_mouse - self.offset
                    )

                return True

        # Soltou a personagem
        elif evento.type() == QEvent.Type.MouseButtonRelease:

            if evento.button() == Qt.MouseButton.LeftButton:

                self.arrastando = False
                self.offset = None

                self.animacoes.finalizar_puxao()

                return True

        return False
