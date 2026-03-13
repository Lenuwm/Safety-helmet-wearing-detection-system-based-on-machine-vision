"""视频/摄像头检测线程。"""

from __future__ import annotations

from pathlib import Path

import cv2
from PySide6.QtCore import QThread, Signal

from .detector import Detector


class VideoWorker(QThread):
    """在后台线程中执行视频流检测，避免阻塞 GUI。"""

    frame_ready = Signal(object, list, dict)
    status_changed = Signal(str)
    finished_signal = Signal()

    def __init__(
        self,
        detector: Detector,
        source: str | int,
        conf: float,
        iou: float,
        img_size: int,
        save_result: bool = False,
        output_path: str = "",
    ) -> None:
        super().__init__()
        self.detector = detector
        self.source = source
        self.conf = conf
        self.iou = iou
        self.img_size = img_size
        self.save_result = save_result
        self.output_path = output_path
        self._running = True

    def stop(self) -> None:
        """请求线程停止。"""
        self._running = False

    def run(self) -> None:
        """线程主逻辑。"""
        self.status_changed.emit("正在打开视频源...")
        cap = cv2.VideoCapture(self.source)
        if not cap.isOpened():
            self.status_changed.emit("视频源打开失败")
            self.finished_signal.emit()
            return

        writer = None
        if self.save_result and self.output_path:
            fps = cap.get(cv2.CAP_PROP_FPS) or 25
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            Path(self.output_path).parent.mkdir(parents=True, exist_ok=True)
            writer = cv2.VideoWriter(
                self.output_path,
                cv2.VideoWriter_fourcc(*"mp4v"),
                fps,
                (width, height),
            )

        self.status_changed.emit("检测中...")
        while self._running:
            ret, frame = cap.read()
            if not ret:
                break
            try:
                drawn, detections, stats = self.detector.detect_frame(
                    frame, self.conf, self.iou, self.img_size
                )
                if writer is not None:
                    writer.write(drawn)
                self.frame_ready.emit(drawn, detections, stats)
            except Exception as exc:  # noqa: BLE001
                self.status_changed.emit(f"检测异常: {exc}")
                break

        cap.release()
        if writer is not None:
            writer.release()
        self.status_changed.emit("视频检测已结束")
        self.finished_signal.emit()
