import os, sys
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QLabel, QFileDialog, QComboBox,
                               QProgressBar, QCheckBox)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt
from core.color_engine import auto_correct
from core.scene_detect import detect_scene
from core.batch import process_batch

def resource_path(rel):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, rel)
    return os.path.join(os.path.abspath("."), rel)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Colour Pro Studio v3.0.0.1 — Ardhingini Photography & Co")
        self.resize(1100, 700)
        self._apply_theme()
        self._build_ui()

    def _apply_theme(self):
        qss_path = resource_path("ui/theme.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)

        left = QVBoxLayout()
        brand = QLabel("COLOUR PRO STUDIO")
        brand.setObjectName("brand")
        left.addWidget(brand)
        left.addWidget(QLabel("v3.0.0.1 · Ardhingini Photography & Co"))

        self.btn_open_single = QPushButton("একক ছবি খুলুন")
        self.btn_open_single.clicked.connect(self.open_single)
        left.addWidget(self.btn_open_single)

        self.btn_open_batch = QPushButton("ব্যাচ ফোল্ডার খুলুন")
        self.btn_open_batch.clicked.connect(self.open_batch)
        left.addWidget(self.btn_open_batch)

        left.addWidget(QLabel("মোড:"))
        self.mode = QComboBox()
        self.mode.addItems(["একক (Single)", "ব্যাচ অ্যাডভান্স (Batch)"])
        left.addWidget(self.mode)

        self.chk_harmony = QCheckBox("সব ছবি একই রকম রঙ")
        self.chk_harmony.setChecked(True)
        left.addWidget(self.chk_harmony)

        self.btn_correct = QPushButton("⚡ স্বয়ংক্রিয় রঙ সংশোধন")
        self.btn_correct.clicked.connect(self.run_correct)
        left.addWidget(self.btn_correct)

        self.progress = QProgressBar()
        left.addWidget(self.progress)
        left.addStretch()
        root.addLayout(left, 1)

        self.canvas = QLabel("ছবি এখানে দেখা যাবে")
        self.canvas.setAlignment(Qt.AlignCenter)
        self.canvas.setStyleSheet("background-color: #141414; border: 1px solid #3C3C3C;")
        root.addWidget(self.canvas, 4)

        self.current_image = None
        self.current_scene = None
        self.batch_folder = None

    def open_single(self):
        path, _ = QFileDialog.getOpenFileName(self, "ছবি নির্বাচন করুন", "",
                                              "Images (*.jpg *.jpeg *.png *.webp)")
        if not path:
            return
        self.current_image = path
        self.current_scene = detect_scene(path)
        pix = QPixmap(path).scaled(self.canvas.width(), self.canvas.height(),
                                   Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.canvas.setPixmap(pix)
        self.statusBar().showMessage(f"সনাক্তকরণ: {self.current_scene}")

    def open_batch(self):
        folder = QFileDialog.getExistingDirectory(self, "ফোল্ডার নির্বাচন করুন")
        if folder:
            self.batch_folder = folder
            self.statusBar().showMessage(f"ব্যাচ ফোল্ডার: {folder}")

    def run_correct(self):
        if self.mode.currentIndex() == 0 and self.current_image:
            out = auto_correct(self.current_image, self.current_scene)
            pix = QPixmap(out).scaled(self.canvas.width(), self.canvas.height(),
                                      Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.canvas.setPixmap(pix)
            self.statusBar().showMessage(f"✓ সম্পন্ন → {out}")
        elif self.mode.currentIndex() == 1 and self.batch_folder:
            process_batch(self.batch_folder, self.chk_harmony.isChecked(),
                          progress_cb=lambda v: self.progress.setValue(v))
            self.statusBar().showMessage("✓ ব্যাচ সম্পন্ন — output ফোল্ডার দেখুন")
        else:
            self.statusBar().showMessage("⚠️ আগে ছবি বা ফোল্ডার নির্বাচন করুন")