from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

class ImageViewer(QLabel):
    def __init__(self):
        super().__init__("Open a folder to view photos")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(300, 250)
        self.setStyleSheet("background:#111318; color:#9ca3af; border:0;")
        self.original = QPixmap()
        self.zoom = 1.0
        self.fit_mode = True

    def set_pixmap(self, pixmap):
        self.original = pixmap
        self.zoom = 1.0
        self.fit_mode = True
        self.refresh()

    def refresh(self):
        if self.original.isNull():
            return
        if self.fit_mode:
            result = self.original.scaled(
                self.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
        else:
            w = max(1, int(self.original.width() * self.zoom))
            h = max(1, int(self.original.height() * self.zoom))
            result = self.original.scaled(
                w, h, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
        super().setPixmap(result)

    def zoom_in(self):
        if not self.original.isNull():
            self.fit_mode = False
            self.zoom = min(5.0, self.zoom * 1.2)
            self.refresh()

    def zoom_out(self):
        if not self.original.isNull():
            self.fit_mode = False
            self.zoom = max(0.1, self.zoom / 1.2)
            self.refresh()

    def fit(self):
        self.fit_mode = True
        self.zoom = 1.0
        self.refresh()

    def wheelEvent(self, event):
        if event.angleDelta().y() > 0:
            self.zoom_in()
        else:
            self.zoom_out()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.fit_mode:
            self.refresh()
