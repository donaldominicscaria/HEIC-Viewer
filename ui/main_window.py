from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QFileDialog, QInputDialog, QVBoxLayout,
    QHBoxLayout, QMessageBox, QToolBar, QStatusBar, QSizePolicy
)
from PySide6.QtGui import QPixmap, QIcon, QKeySequence, QAction
from PySide6.QtCore import Qt, QSize

from PIL import Image
from core.image_loader import list_images, open_image, image_details
from core.image_converter import convert_image
from ui.image_viewer import ImageViewer

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HEIC Viewer")
        self.resize(1280, 850)
        self.images = []
        self.current_index = -1
        self.current_folder = None
        self.ui_visible = True

        self.viewer = ImageViewer()
        self.gallery = QListWidget()
        self.gallery.setViewMode(QListWidget.ViewMode.IconMode)
        self.gallery.setIconSize(QSize(112, 84))
        self.gallery.setGridSize(QSize(132, 112))
        self.gallery.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.gallery.setMovement(QListWidget.Movement.Static)
        self.gallery.setSpacing(5)
        self.gallery.setMaximumHeight(150)
        self.gallery.itemClicked.connect(self.thumbnail_clicked)
        self.gallery.setStyleSheet("""
            QListWidget { background:#171a21; border:0; padding:6px; }
            QListWidget::item { color:#d1d5db; padding:4px; }
            QListWidget::item:selected { background:#30394b; border-radius:6px; }
        """)

        self.info = QLabel("No folder selected")
        self.info.setStyleSheet("color:#aeb7c6; padding:6px;")
        self.info.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.open_btn = self.make_button("Open folder", self.open_folder)
        self.convert_btn = self.make_button("Convert folder", self.convert_folder)
        self.delete_btn = self.make_button("Delete", self.delete_current)
        self.rename_btn = self.make_button("Rename", self.rename_current)
        self.prev_btn = self.make_button("← Previous", self.previous_image)
        self.next_btn = self.make_button("Next →", self.next_image)
        self.zoom_out_btn = self.make_button("−", self.viewer.zoom_out)
        self.fit_btn = self.make_button("Fit", self.viewer.fit)
        self.zoom_in_btn = self.make_button("+", self.viewer.zoom_in)

        toolbar = QToolBar("Main toolbar")
        toolbar.setMovable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        self.addToolBar(toolbar)
        for button in (self.open_btn, self.convert_btn, self.rename_btn,
                       self.delete_btn):
            toolbar.addWidget(button)
        spacer = QWidget()
        spacer.setSizePolicy(
             QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer)
        for button in (self.zoom_out_btn, self.fit_btn, self.zoom_in_btn,
                       self.prev_btn, self.next_btn):
            toolbar.addWidget(button)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 8)
        layout.setSpacing(8)
        layout.addWidget(self.viewer, 1)
        layout.addWidget(self.gallery)
        layout.addWidget(self.info)
        self.setCentralWidget(central)
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready")

        self.setStyleSheet("""
            QMainWindow, QWidget { background:#1d212b; color:#edf0f6; }
            QToolBar { background:#242a36; border:0; spacing:6px; padding:8px; }
            QPushButton {
                background:#30394b; color:#f3f4f6; border:1px solid #414b5e;
                border-radius:7px; padding:8px 12px;
            }
            QPushButton:hover { background:#40506a; }
            QPushButton:disabled { color:#6b7280; background:#252a34; }
            QStatusBar { background:#171a21; color:#9ca3af; }
        """)

        self.prev_btn.setEnabled(False)
        self.next_btn.setEnabled(False)
        self.convert_btn.setEnabled(False)
        self.delete_btn.setEnabled(False)
        self.rename_btn.setEnabled(False)

        self.add_shortcut("F11", self.toggle_fullscreen)
        self.add_shortcut("Escape", self.exit_fullscreen)
        self.add_shortcut("Left", self.previous_image)
        self.add_shortcut("Right", self.next_image)
        self.add_shortcut("+", self.viewer.zoom_in)
        self.add_shortcut("=", self.viewer.zoom_in)
        self.add_shortcut("-", self.viewer.zoom_out)
        self.add_shortcut("0", self.viewer.fit)
        self.add_shortcut("Space", self.toggle_ui)

    def make_button(self, text, callback):
        button = QPushButton(text)
        button.clicked.connect(callback)
        return button

    def add_shortcut(self, sequence, callback):
        action = QAction(self)
        action.setShortcut(QKeySequence(sequence))
        action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        action.triggered.connect(callback)
        self.addAction(action)

    def open_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose photo folder")
        if not folder:
            return
        self.current_folder = Path(folder)
        self.images = list_images(folder)
        self.gallery.clear()
        if not self.images:
            self.current_index = -1
            self.viewer.setText("No supported images found")
            self.info.setText("Supported: HEIC, HEIF, JPG, PNG, WEBP, BMP, TIFF")
            self.update_controls()
            return

        # Generate compact thumbnails; the originals remain untouched.
        self.statusBar().showMessage(f"Loading {len(self.images)} thumbnails…")
        for path in self.images:
            try:
                with open_image(path) as image:
                    thumb = image.copy()
                    thumb.thumbnail((112, 84))
                    if thumb.mode not in ("RGB", "RGBA"):
                        thumb = thumb.convert("RGB")
                    if thumb.mode == "RGBA":
                        thumb = thumb.convert("RGB")
                    data = thumb.tobytes("raw", "RGB")
                    from PySide6.QtGui import QImage
                    qimage = QImage(data, thumb.width, thumb.height,
                                    thumb.width * 3, QImage.Format.Format_RGB888).copy()
                    item = QListWidgetItem(QIcon(QPixmap.fromImage(qimage)), path.name)
                    item.setToolTip(path.name)
                    self.gallery.addItem(item)
            except Exception:
                item = QListWidgetItem("⚠ " + path.name)
                item.setToolTip("Could not generate thumbnail")
                self.gallery.addItem(item)

        self.current_index = 0
        self.show_image()
        self.statusBar().showMessage(f"Loaded {len(self.images)} photos")

    def show_image(self):
        if not (0 <= self.current_index < len(self.images)):
            return
        path = self.images[self.current_index]
        try:
            with open_image(path) as image:
                image.load()
                details = image_details(path, image)
                image_rgb = image.convert("RGB")
                raw = image_rgb.tobytes("raw", "RGB")
                from PySide6.QtGui import QImage
                qimage = QImage(raw, image_rgb.width, image_rgb.height,
                                image_rgb.width * 3,
                                QImage.Format.Format_RGB888).copy()
                pixmap = QPixmap.fromImage(qimage)
            self.viewer.set_pixmap(pixmap)
            self.info.setText(f"{details}    |    {self.current_index + 1} / {len(self.images)}")
            self.gallery.setCurrentRow(self.current_index)
            self.update_controls()
        except Exception as exc:
            self.viewer.setText(f"Unable to open {path.name}\n{exc}")
            self.statusBar().showMessage(f"Could not open {path.name}")

    def update_controls(self):
        valid = self.current_index >= 0 and bool(self.images)
        self.prev_btn.setEnabled(valid and self.current_index > 0)
        self.next_btn.setEnabled(valid and self.current_index < len(self.images) - 1)
        self.convert_btn.setEnabled(bool(self.images))
        self.delete_btn.setEnabled(valid)
        self.rename_btn.setEnabled(valid)

    def thumbnail_clicked(self, item):
        self.current_index = self.gallery.row(item)
        self.show_image()

    def previous_image(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.show_image()

    def next_image(self):
        if self.current_index < len(self.images) - 1:
            self.current_index += 1
            self.show_image()

    def toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def exit_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()

    def toggle_ui(self):
        self.ui_visible = not self.ui_visible
        self.gallery.setVisible(self.ui_visible)
        self.info.setVisible(self.ui_visible)
        self.open_btn.setVisible(self.ui_visible)
        self.convert_btn.setVisible(self.ui_visible)
        self.delete_btn.setVisible(self.ui_visible)
        self.rename_btn.setVisible(self.ui_visible)
        self.prev_btn.setVisible(self.ui_visible)
        self.next_btn.setVisible(self.ui_visible)
        self.zoom_out_btn.setVisible(self.ui_visible)
        self.zoom_in_btn.setVisible(self.ui_visible)
        self.fit_btn.setVisible(self.ui_visible)

    def delete_current(self):
        if self.current_index < 0:
            return
        path = self.images[self.current_index]
        answer = QMessageBox.question(
            self, "Delete photo",
            f"Move this file to the Recycle Bin?\n\n{path.name}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            # Windows sends deleted files to Recycle Bin via send2trash when installed.
            try:
                from send2trash import send2trash
                send2trash(str(path))
            except ImportError:
                path.unlink()
            self.images.pop(self.current_index)
            self.gallery.takeItem(self.current_index)
            if not self.images:
                self.current_index = -1
                self.viewer.setText("No photos in this folder")
                self.info.setText("No image selected")
                self.update_controls()
            else:
                self.current_index = min(self.current_index, len(self.images) - 1)
                self.show_image()
        except Exception as exc:
            QMessageBox.critical(self, "Delete failed", str(exc))

    def rename_current(self):
        if self.current_index < 0:
            return
        old = self.images[self.current_index]
        new_name, ok = QInputDialog.getText(
            self, "Rename photo", "New filename (extension is kept):",
            text=old.stem
        )
        if not ok or not new_name.strip():
            return
        new_path = old.with_name(new_name.strip() + old.suffix)
        if new_path.exists():
            QMessageBox.warning(self, "Name already exists", "Choose a different filename.")
            return
        try:
            old.rename(new_path)
            self.images[self.current_index] = new_path
            self.gallery.currentItem().setText(new_path.name)
            self.gallery.currentItem().setToolTip(new_path.name)
            self.show_image()
        except Exception as exc:
            QMessageBox.critical(self, "Rename failed", str(exc))

    def convert_folder(self):
        if not self.images:
            return
        fmt, ok = QInputDialog.getItem(
            self, "Convert photos", "Output format:",
            ["JPG", "PNG"], 0, False
        )
        if not ok:
            return
        output = QFileDialog.getExistingDirectory(self, "Choose output folder")
        if not output:
            return
        output_dir = Path(output)
        converted, failed = 0, []
        for source in self.images:
            destination = output_dir / (source.stem + (".jpg" if fmt == "JPG" else ".png"))
            if destination.exists():
                failed.append(f"{source.name}: output already exists")
                continue
            try:
                convert_image(source, destination, fmt)
                converted += 1
            except Exception as exc:
                failed.append(f"{source.name}: {exc}")
        summary = f"Converted {converted} of {len(self.images)} photos to {fmt}."
        if failed:
            summary += "\n\nSome files were skipped:\n" + "\n".join(failed[:10])
        QMessageBox.information(self, "Conversion complete", summary)
