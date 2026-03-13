"""日志模块。"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


class AppLogger:
    """应用日志管理器，负责统一创建日志实例。"""

    def __init__(self, log_dir: Path, logger_name: str = "ppe_detection") -> None:
        """初始化日志器。

        Args:
            log_dir: 日志目录。
            logger_name: 日志器名称。
        """
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.logger_name = logger_name
        self._logger = self._create_logger()

    def _create_logger(self) -> logging.Logger:
        """创建并配置日志器。"""
        logger = logging.getLogger(self.logger_name)
        if logger.handlers:
            return logger

        logger.setLevel(logging.INFO)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        file_handler = RotatingFileHandler(
            self.log_dir / "app.log", maxBytes=2 * 1024 * 1024, backupCount=5, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        return logger

    @property
    def logger(self) -> logging.Logger:
        """返回可复用的日志器对象。"""
        return self._logger
