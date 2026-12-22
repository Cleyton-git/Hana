
from PySide6.QtCore import QObject, Slot, Qt, QRect
from PySide6.QtGui import QPixmap, QImage, QPainter
from desktop.animacoes.blink import Blink


class AnimationController(QObject):

    def __init__(self, personagem, caminho):
        super().__init__(personagem)

        self.personagem = personagem

        self.falando_ativa = False
        self.puxando_ativa = False
        self.piscada_ativa = False

        self.normal = personagem.imagem

        self.piscando = QPixmap(str(caminho / "piscando.png"))
        self.falando = QPixmap(str(caminho / "falando.png"))
        self.puxando = QPixmap(str(caminho / "arrastando.png"))

        imagens = {
            "normal.png": self.normal,
            "piscando.png": self.piscando,
            "falando.png": self.falando,
            "arrastando.png": self.puxando
        }

        for nome, imagem in imagens.items():
            if imagem.isNull():
                raise FileNotFoundError(
                    f"Não foi possível carregar {nome}"
                )

        # Padroniza as imagens
        self.normal = self.padronizar_imagem(self.normal)
        self.piscando = self.padronizar_imagem(self.piscando)
        self.falando = self.padronizar_imagem(self.falando)
        self.puxando = self.padronizar_imagem(
            self.puxando,
            escala=1.25
        )

        self.blink = Blink(self)

    def padronizar_imagem(self, imagem, escala=1.0):

        imagem_convertida = imagem.toImage().convertToFormat(
            QImage.Format.Format_ARGB32
        )

        largura = imagem_convertida.width()
        altura = imagem_convertida.height()

        esquerda = largura
        topo = altura
        direita = -1
        baixo = -1

        for y in range(altura):
            for x in range(largura):

                cor = imagem_convertida.pixelColor(x, y)

                if cor.alpha() > 0:
                    esquerda = min(esquerda, x)
                    topo = min(topo, y)
                    direita = max(direita, x)
                    baixo = max(baixo, y)

        if direita < esquerda or baixo < topo:
            return imagem

        recorte = imagem.copy(
            QRect(
                esquerda,
                topo,
                direita - esquerda + 1,
                baixo - topo + 1
            )
        )

        tamanho = self.personagem.size()

        # Aplica escala individual à imagem
        altura_final = int(tamanho.height() * escala)

        recorte = recorte.scaledToHeight(
            altura_final,
            Qt.TransformationMode.SmoothTransformation
        )

        # Limita a largura para não ultrapassar a janela
        if recorte.width() > tamanho.width():
            recorte = recorte.scaled(
                tamanho,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

        # Cria uma área fixa para todas as imagens
        resultado = QPixmap(tamanho)
        resultado.fill(Qt.GlobalColor.transparent)

        x = (tamanho.width() - recorte.width()) // 2
        y = tamanho.height() - recorte.height()

        painter = QPainter(resultado)
        painter.drawPixmap(x, y, recorte)
        painter.end()

        return resultado

    @property
    def ocupada(self):
        return self.falando_ativa or self.puxando_ativa

    def atualizar_imagem(self):

        if self.puxando_ativa:
            imagem = self.puxando

        elif self.falando_ativa:
            imagem = self.falando

        elif self.piscada_ativa:
            imagem = self.piscando

        else:
            imagem = self.normal

        self.personagem.setPixmap(imagem)

    def mostrar_normal(self):
        self.piscada_ativa = False
        self.atualizar_imagem()

    def mostrar_piscando(self):

        if self.ocupada:
            return

        self.piscada_ativa = True
        self.atualizar_imagem()

    def iniciar_piscada(self):
        self.mostrar_piscando()

    def finalizar_piscada(self):
        self.piscada_ativa = False
        self.atualizar_imagem()

    @Slot()
    def iniciar_fala(self):
        self.falando_ativa = True
        self.atualizar_imagem()

    @Slot()
    def finalizar_fala(self):
        self.falando_ativa = False
        self.atualizar_imagem()

    def iniciar_puxao(self):
        self.puxando_ativa = True
        self.atualizar_imagem()

    def finalizar_puxao(self):
        self.puxando_ativa = False
        self.atualizar_imagem()
