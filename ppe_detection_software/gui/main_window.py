"""主界面模块。"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QFileDialog, QMainWindow, QSplitter, QStatusBar

from core.config_manager import ConfigManager
from core.detector import Detector
from core.model_manager import ModelManager
from core.result_exporter import ResultExporter
from core.utils import ensure_dir, format_detection_table
from core.video_worker import VideoWorker
from gui import dialogs
from gui.styles import LIGHT_QSS
from gui.widgets import ControlPanel, ResultView


class MainWindow(QMainWindow):
    """系统主窗口。"""

    def __init__(self, base_dir: Path, config: ConfigManager, app_logger) -> None:
        super().__init__()
        self.base_dir = base_dir
        self.config = config
        self.logger = app_logger
        self.model_manager = ModelManager()
        self.detector = Detector(self.model_manager)
        self.video_worker: VideoWorker | None = None

        self.current_source = ""
        self.current_detections: list[dict] = []
        self.current_stats: dict = {}

        self._build_ui()
        self._load_last_state()

    def _build_ui(self) -> None:
        """创建界面。"""
        self.setWindowTitle(self.config.get("app_name"))
        self.resize(1280, 800)
        icon_path = self.base_dir / "assets" / "icon.png"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.setStyleSheet(LIGHT_QSS)

        self.control_panel = ControlPanel()
        self.result_view = ResultView()

        splitter = QSplitter()
        splitter.addWidget(self.control_panel)
        splitter.addWidget(self.result_view)
        splitter.setStretchFactor(1, 1)
        self.setCentralWidget(splitter)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self._set_status("就绪")

        self._create_menu()
        self._bind_events()

    def _create_menu(self) -> None:
        """创建菜单栏。"""
        menu_file = self.menuBar().addMenu("文件")
        menu_model = self.menuBar().addMenu("模型")
        menu_detect = self.menuBar().addMenu("检测")
        menu_help = self.menuBar().addMenu("帮助")

        self.act_exit = QAction("退出", self)
        menu_file.addAction(self.act_exit)

        self.act_load_model = QAction("加载模型", self)
        self.act_load_classes = QAction("加载类别文件", self)
        menu_model.addAction(self.act_load_model)
        menu_model.addAction(self.act_load_classes)

        self.act_img = QAction("单张图片检测", self)
        self.act_folder = QAction("文件夹批量检测", self)
        self.act_video = QAction("本地视频检测", self)
        self.act_camera = QAction("摄像头实时检测", self)
        self.act_stop = QAction("停止视频检测", self)
        self.act_export_csv = QAction("导出 CSV", self)
        self.act_export_md = QAction("导出简报(MD)", self)
        self.act_export_txt = QAction("导出简报(TXT)", self)

        for act in [
            self.act_img,
            self.act_folder,
            self.act_video,
            self.act_camera,
            self.act_stop,
            self.act_export_csv,
            self.act_export_md,
            self.act_export_txt,
        ]:
            menu_detect.addAction(act)

        self.act_help = QAction("使用帮助", self)
        self.act_about = QAction("关于", self)
        menu_help.addAction(self.act_help)
        menu_help.addAction(self.act_about)

    def _bind_events(self) -> None:
        """绑定信号事件。"""
        self.act_exit.triggered.connect(self.close)
        self.act_load_model.triggered.connect(self.load_model)
        self.act_load_classes.triggered.connect(self.load_classes)
        self.act_img.triggered.connect(self.detect_single_image)
        self.act_folder.triggered.connect(self.detect_folder)
        self.act_video.triggered.connect(self.detect_video)
        self.act_camera.triggered.connect(self.detect_camera)
        self.act_stop.triggered.connect(self.stop_video_worker)
        self.act_export_csv.triggered.connect(self.export_csv)
        self.act_export_md.triggered.connect(lambda: self.export_report(markdown=True))
        self.act_export_txt.triggered.connect(lambda: self.export_report(markdown=False))
        self.act_about.triggered.connect(lambda: dialogs.show_about(self))
        self.act_help.triggered.connect(lambda: dialogs.show_help(self))
        self.control_panel.output_btn.clicked.connect(self.choose_output_dir)

    def _load_last_state(self) -> None:
        """恢复上次配置。"""
        self.control_panel.conf_spin.setValue(float(self.config.get("confidence", 0.25)))
        self.control_panel.iou_spin.setValue(float(self.config.get("iou", 0.45)))
        self.control_panel.size_spin.setValue(int(self.config.get("img_size", 640)))
        self.control_panel.save_check.setChecked(bool(self.config.get("save_result", True)))
        self.control_panel.output_edit.setText(self.config.get("output_dir", "output"))

        last_model = self.config.get("last_model_path", "")
        if last_model and Path(last_model).exists():
            try:
                self.model_manager.load_model(last_model)
                self._set_status(f"已恢复模型: {last_model}")
            except Exception as exc:  # noqa: BLE001
                self.logger.warning("恢复模型失败: %s", exc)

        last_classes = self.config.get("last_classes_path", "")
        if last_classes and Path(last_classes).exists():
            try:
                self.model_manager.load_classes(last_classes)
            except Exception as exc:  # noqa: BLE001
                self.logger.warning("恢复类别失败: %s", exc)

    def _params(self) -> tuple[float, float, int]:
        """获取当前检测参数。"""
        return (
            self.control_panel.conf_spin.value(),
            self.control_panel.iou_spin.value(),
            self.control_panel.size_spin.value(),
        )

    def _set_status(self, text: str) -> None:
        """更新状态栏并记录日志。"""
        model_path = self.model_manager.model_path or "未加载模型"
        self.status_bar.showMessage(f"模型: {model_path} | 状态: {text}")
        self.logger.info(text)

    def choose_output_dir(self) -> None:
        """选择输出目录。"""
        path = QFileDialog.getExistingDirectory(self, "选择输出目录", str(self.base_dir))
        if path:
            self.control_panel.output_edit.setText(path)

    def load_model(self) -> None:
        """加载模型文件。"""
        file_path, _ = QFileDialog.getOpenFileName(self, "选择模型", str(self.base_dir), "Model (*.pt)")
        if not file_path:
            return
        try:
            self.model_manager.load_model(file_path)
            self.config.set("last_model_path", file_path)
            self.config.save()
            self._set_status(f"模型加载成功: {Path(file_path).name}")
        except Exception as exc:  # noqa: BLE001
            dialogs.show_error(self, "模型加载失败", str(exc))
            self._set_status("模型加载失败")

    def load_classes(self) -> None:
        """加载类别配置文件。"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择类别文件",
            str(self.base_dir),
            "Classes (*.yaml *.yml *.json)",
        )
        if not file_path:
            return
        try:
            self.model_manager.load_classes(file_path)
            self.config.set("last_classes_path", file_path)
            self.config.save()
            self._set_status(f"类别文件加载成功: {Path(file_path).name}")
        except Exception as exc:  # noqa: BLE001
            dialogs.show_error(self, "类别文件加载失败", str(exc))

    def _render_result(self, image, detections, stats) -> None:
        """统一刷新界面结果。"""
        self.result_view.update_image(image)
        self.result_view.update_table(format_detection_table(detections))
        self.result_view.update_stats(stats)
        self.current_detections = detections
        self.current_stats = stats

    def detect_single_image(self) -> None:
        """执行单图检测。"""
        path, _ = QFileDialog.getOpenFileName(self, "选择图片", str(self.base_dir), "Image (*.jpg *.png *.bmp)")
        if not path:
            return
        conf, iou, size = self._params()
        try:
            image, detections, stats = self.detector.detect_image(path, conf, iou, size)
            self.current_source = path
            self._render_result(image, detections, stats)
            if self.control_panel.save_check.isChecked():
                out_dir = ensure_dir(Path(self.control_panel.output_edit.text()))
                self.detector.save_image(image, out_dir / f"det_{Path(path).name}")
            self._set_status("单图检测完成")
        except Exception as exc:  # noqa: BLE001
            dialogs.show_error(self, "检测失败", str(exc))

    def detect_folder(self) -> None:
        """执行文件夹批量图片检测。"""
        folder = QFileDialog.getExistingDirectory(self, "选择图片目录", str(self.base_dir))
        if not folder:
            return
        conf, iou, size = self._params()
        out_dir = ensure_dir(Path(self.control_panel.output_edit.text()))
        exts = {".jpg", ".jpeg", ".png", ".bmp"}
        count = 0
        for p in Path(folder).iterdir():
            if p.suffix.lower() not in exts:
                continue
            try:
                image, detections, stats = self.detector.detect_image(str(p), conf, iou, size)
                if self.control_panel.save_check.isChecked():
                    self.detector.save_image(image, out_dir / f"det_{p.name}")
                self._render_result(image, detections, stats)
                count += 1
            except Exception as exc:  # noqa: BLE001
                self.logger.error("批量检测失败 %s: %s", p, exc)
        self.current_source = folder
        self._set_status(f"批量检测完成，共处理 {count} 张")

    def _start_video_worker(self, source: str | int, save_name: str) -> None:
        """启动视频线程检测。"""
        conf, iou, size = self._params()
        save_flag = self.control_panel.save_check.isChecked()
        out_dir = ensure_dir(Path(self.control_panel.output_edit.text()))
        out_video = str(out_dir / save_name)

        self.stop_video_worker()
        self.video_worker = VideoWorker(
            detector=self.detector,
            source=source,
            conf=conf,
            iou=iou,
            img_size=size,
            save_result=save_flag,
            output_path=out_video,
        )
        self.video_worker.frame_ready.connect(self._render_result)
        self.video_worker.status_changed.connect(self._set_status)
        self.video_worker.finished_signal.connect(lambda: self._set_status("线程已结束"))
        self.video_worker.start()

    def detect_video(self) -> None:
        """选择本地视频并检测。"""
        path, _ = QFileDialog.getOpenFileName(self, "选择视频", str(self.base_dir), "Video (*.mp4 *.avi *.mov)")
        if not path:
            return
        self.current_source = path
        self._start_video_worker(path, f"det_{Path(path).stem}.mp4")

    def detect_camera(self) -> None:
        """使用摄像头实时检测。"""
        self.current_source = "camera:0"
        self._start_video_worker(0, "camera_det.mp4")

    def stop_video_worker(self) -> None:
        """停止视频线程。"""
        if self.video_worker and self.video_worker.isRunning():
            self.video_worker.stop()
            self.video_worker.wait(1000)
            self._set_status("已停止视频检测")

    def export_csv(self) -> None:
        """导出 CSV。"""
        if not self.current_detections:
            dialogs.show_info(self, "提示", "当前无可导出的检测结果")
            return
        path, _ = QFileDialog.getSaveFileName(self, "保存 CSV", str(self.base_dir / "output"), "CSV (*.csv)")
        if not path:
            return
        ResultExporter.export_csv(self.current_detections, Path(path))
        self._set_status(f"已导出 CSV: {path}")

    def export_report(self, markdown: bool = True) -> None:
        """导出检测简报。"""
        if not self.current_detections:
            dialogs.show_info(self, "提示", "当前无可导出的检测结果")
            return
        suffix = "md" if markdown else "txt"
        filt = "Markdown (*.md)" if markdown else "Text (*.txt)"
        path, _ = QFileDialog.getSaveFileName(
            self,
            "保存检测简报",
            str(self.base_dir / "output" / f"report.{suffix}"),
            filt,
        )
        if not path:
            return
        ResultExporter.export_report(
            source=self.current_source,
            detections=self.current_detections,
            stats=self.current_stats,
            output_path=Path(path),
            markdown=markdown,
        )
        self._set_status(f"已导出简报: {path}")

    def closeEvent(self, event):  # noqa: N802
        """窗口关闭时保存当前参数。"""
        self.stop_video_worker()
        self.config.set("confidence", self.control_panel.conf_spin.value())
        self.config.set("iou", self.control_panel.iou_spin.value())
        self.config.set("img_size", self.control_panel.size_spin.value())
        self.config.set("save_result", self.control_panel.save_check.isChecked())
        self.config.set("output_dir", self.control_panel.output_edit.text())
        self.config.save()
        event.accept()
