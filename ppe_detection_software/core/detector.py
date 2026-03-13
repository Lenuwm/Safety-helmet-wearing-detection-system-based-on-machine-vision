"""推理检测模块。"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np

from .model_manager import ModelManager


class Detector:
    """封装图片/视频帧的目标检测流程。"""

    def __init__(self, model_manager: ModelManager) -> None:
        self.model_manager = model_manager

    def detect_image(
        self,
        image_path: str,
        conf: float,
        iou: float,
        img_size: int,
    ) -> Tuple[np.ndarray, List[dict], Dict[str, int]]:
        """对单张图片执行检测并返回绘制结果。"""
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")
        return self.detect_frame(image, conf, iou, img_size)

    def detect_frame(self, frame: np.ndarray, conf: float, iou: float, img_size: int):
        """对单帧图像执行检测。"""
        if not self.model_manager.is_ready:
            raise RuntimeError("请先加载模型文件")

        results = self.model_manager.model.predict(
            source=frame,
            conf=conf,
            iou=iou,
            imgsz=img_size,
            verbose=False,
        )

        detections: List[dict] = []
        result = results[0]
        if result.boxes is not None:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                conf_score = float(box.conf[0])
                x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
                class_name = self.model_manager.class_names.get(
                    cls_id,
                    result.names.get(cls_id, str(cls_id)),
                )
                detections.append(
                    {
                        "class_id": cls_id,
                        "class_name": class_name,
                        "confidence": conf_score,
                        "bbox": [x1, y1, x2, y2],
                    }
                )

        drawn = result.plot()
        count_dict = dict(Counter([d["class_name"] for d in detections]))
        return drawn, detections, count_dict

    def save_image(self, image: np.ndarray, output_path: Path) -> None:
        """保存检测结果图片。"""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output_path), image)
