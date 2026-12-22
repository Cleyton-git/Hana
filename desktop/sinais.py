from PySide6.QtCore import QObject, Signal

class SinaisDesktop(QObject):
    fala_iniciada = Signal()
    fala_finalizada = Signal()