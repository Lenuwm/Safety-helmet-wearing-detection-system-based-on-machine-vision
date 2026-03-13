"""配置管理模块。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


class ConfigManager:
    """负责加载、更新、保存系统配置。"""

    def __init__(self, config_path: Path) -> None:
        self.config_path = config_path
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self._config: Dict[str, Any] = {}
        self._default = {
            "app_name": "基于深度学习的安全防护用品识别与检测系统",
            "version": "v1.0.0",
            "last_model_path": "",
            "last_classes_path": "",
            "output_dir": "output",
            "save_result": True,
            "confidence": 0.25,
            "iou": 0.45,
            "img_size": 640,
            "theme": "light",
        }

    def load(self) -> Dict[str, Any]:
        """加载配置文件，若不存在则自动生成默认配置。"""
        if not self.config_path.exists():
            self._config = self._default.copy()
            self.save()
            return self._config

        with self.config_path.open("r", encoding="utf-8") as f:
            self._config = json.load(f)

        for key, value in self._default.items():
            self._config.setdefault(key, value)
        return self._config

    def save(self) -> None:
        """保存配置到磁盘。"""
        with self.config_path.open("w", encoding="utf-8") as f:
            json.dump(self._config, f, ensure_ascii=False, indent=2)

    def get(self, key: str, default: Any = None) -> Any:
        """读取配置项。"""
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """设置配置项。"""
        self._config[key] = value
