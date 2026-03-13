"""界面样式表。"""

LIGHT_QSS = """
QMainWindow { background: #f7f9fb; }
QGroupBox {
    border: 1px solid #d9dee5;
    border-radius: 6px;
    margin-top: 8px;
    padding-top: 8px;
    background: #ffffff;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
}
QPushButton {
    background: #2d8cf0;
    color: white;
    border-radius: 4px;
    padding: 6px 12px;
}
QPushButton:hover { background: #1f74d5; }
QLineEdit, QSpinBox, QDoubleSpinBox, QTableWidget, QPlainTextEdit {
    border: 1px solid #ccd3dc;
    border-radius: 4px;
    background: #fff;
}
"""
