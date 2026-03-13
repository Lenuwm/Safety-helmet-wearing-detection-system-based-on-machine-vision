"""应用入口文件。"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from core.config_manager import ConfigManager
from core.logger import AppLogger
from gui.main_window import MainWindow


def main() -> None:
    """启动桌面应用程序。"""
    base_dir = Path(__file__).resolve().parent
    config = ConfigManager(base_dir / "config" / "config.json")
    config.load()

    app_logger = AppLogger(base_dir / "logs").logger
    app_logger.info("系统启动")

    app = QApplication(sys.argv)
    window = MainWindow(base_dir, config, app_logger)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
