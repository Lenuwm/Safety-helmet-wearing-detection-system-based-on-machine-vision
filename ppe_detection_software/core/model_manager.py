"""模型管理模块。"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from .utils import load_classes_file

try:
    from ultralytics import YOLO
except Exception:  # noqa: BLE001
    YOLO = None


class ModelManager:
    """负责模型与类别配置的加载与状态管理。"""

    def __init__(self) -> None:
        self.model_path: Optional[Path] = None
        self.model = None
        self.class_names: Dict[int, str] = {}

    def load_model(self, model_path: str) -> None:
        """加载 YOLO 模型权重。"""
        path = Path(model_path)
        if not path.exists():
            raise FileNotFoundError(f"模型文件不存在: {path}")
        if YOLO is None:
            raise ImportError("未安装 ultralytics，请先安装 requirements.txt 中的依赖")

        self.model = YOLO(str(path))
        self.model_path = path

    def load_classes(self, classes_path: str) -> Dict[int, str]:
        """加载类别名称映射。"""
        self.class_names = load_classes_file(Path(classes_path))
        return self.class_names

    @property
    def is_ready(self) -> bool:
        """模型是否已成功加载。"""
        return self.model is not None
