"""通用工具函数。"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import yaml


def ensure_dir(path: Path) -> Path:
    """确保目录存在。"""
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_classes_file(classes_path: Path) -> Dict[int, str]:
    """加载类别文件，支持 yaml/json 两种格式。"""
    if not classes_path.exists():
        raise FileNotFoundError(f"类别文件不存在: {classes_path}")

    suffix = classes_path.suffix.lower()
    if suffix in {".yaml", ".yml"}:
        data = yaml.safe_load(classes_path.read_text(encoding="utf-8"))
    elif suffix == ".json":
        import json

        data = json.loads(classes_path.read_text(encoding="utf-8"))
    else:
        raise ValueError("类别文件格式仅支持 .yaml/.yml/.json")

    names = data.get("names", data)
    if isinstance(names, list):
        return {idx: name for idx, name in enumerate(names)}
    return {int(k): str(v) for k, v in names.items()}


def format_detection_table(detections: List[dict]) -> List[List[str]]:
    """格式化检测结果供表格展示。"""
    rows: List[List[str]] = []
    for item in detections:
        x1, y1, x2, y2 = item["bbox"]
        rows.append(
            [
                item["class_name"],
                f"{item['confidence']:.3f}",
                f"({x1:.1f}, {y1:.1f}, {x2:.1f}, {y2:.1f})",
            ]
        )
    return rows
