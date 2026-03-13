"""自定义控件模块。"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class ControlPanel(QWidget):
    """左侧参数控制面板。"""

    def __init__(self) -> None:
        super().__init__()
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        logo = QLabel("LOGO 占位")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("font-size:16px;font-weight:bold;padding:8px;")
        layout.addWidget(logo)

        param_box = QGroupBox("检测参数")
        form = QFormLayout(param_box)

        self.conf_spin = QDoubleSpinBox()
        self.conf_spin.setRange(0.01, 1.0)
        self.conf_spin.setSingleStep(0.01)
        self.conf_spin.setValue(0.25)

        self.iou_spin = QDoubleSpinBox()
        self.iou_spin.setRange(0.01, 1.0)
        self.iou_spin.setSingleStep(0.01)
        self.iou_spin.setValue(0.45)

        self.size_spin = QSpinBox()
        self.size_spin.setRange(320, 1920)
        self.size_spin.setSingleStep(32)
        self.size_spin.setValue(640)

        self.save_check = QCheckBox("保存检测结果")
        self.save_check.setChecked(True)

        self.output_edit = QLineEdit("output")
        self.output_btn = QPushButton("选择输出目录")

        form.addRow("置信度阈值", self.conf_spin)
        form.addRow("IoU 阈值", self.iou_spin)
        form.addRow("输入尺寸", self.size_spin)
        form.addRow(self.save_check)
        form.addRow(self.output_edit)
        form.addRow(self.output_btn)

        layout.addWidget(param_box)
        layout.addStretch(1)


class ResultView(QWidget):
    """右侧结果展示区域。"""

    def __init__(self) -> None:
        super().__init__()
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        self.image_label = QLabel("检测结果显示区")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumHeight(360)
        self.image_label.setStyleSheet("background:#ffffff;border:1px solid #d9dee5;")
        layout.addWidget(self.image_label)

        lower = QHBoxLayout()
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["类别", "置信度", "坐标"])
        self.table.horizontalHeader().setStretchLastSection(True)

        self.stats_label = QLabel("统计：暂无")
        self.stats_label.setWordWrap(True)

        lower.addWidget(self.table, 3)
        lower.addWidget(self.stats_label, 1)
        layout.addLayout(lower)

    def update_image(self, frame_bgr) -> None:
        """刷新图像显示。"""
        h, w, c = frame_bgr.shape
        img = QImage(frame_bgr.data, w, h, c * w, QImage.Format_BGR888)
        pix = QPixmap.fromImage(img).scaled(
            self.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.image_label.setPixmap(pix)

    def update_table(self, rows: list[list[str]]) -> None:
        """刷新检测明细表格。"""
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                self.table.setItem(r, c, QTableWidgetItem(cell))

    def update_stats(self, stats: dict) -> None:
        """刷新统计文本。"""
        if not stats:
            self.stats_label.setText("统计：暂无检测目标")
            return
        text = "统计：\n" + "\n".join([f"- {k}: {v}" for k, v in stats.items()])
        self.stats_label.setText(text)
