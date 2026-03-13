"""检测结果导出模块。"""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List


class ResultExporter:
    """负责将检测结果导出为 CSV/TXT/Markdown。"""

    @staticmethod
    def export_csv(detections: List[dict], output_path: Path) -> None:
        """导出目标列表为 CSV 文件。"""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["类别", "置信度", "x1", "y1", "x2", "y2"])
            for item in detections:
                x1, y1, x2, y2 = item["bbox"]
                writer.writerow([item["class_name"], item["confidence"], x1, y1, x2, y2])

    @staticmethod
    def export_report(
        source: str,
        detections: List[dict],
        stats: Dict[str, int],
        output_path: Path,
        markdown: bool = True,
    ) -> None:
        """导出检测简报为 TXT 或 Markdown。"""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if markdown:
            lines = [
                "# 检测简报",
                f"- 检测时间：{now}",
                f"- 数据源：{source}",
                "## 类别统计",
            ]
            for k, v in stats.items():
                lines.append(f"- {k}: {v}")
            lines.append("## 明细")
            lines.append("| 类别 | 置信度 | 坐标 |")
            lines.append("|---|---:|---|")
            for item in detections:
                lines.append(
                    f"| {item['class_name']} | {item['confidence']:.3f} | {item['bbox']} |"
                )
        else:
            lines = [f"检测简报\n时间: {now}\n来源: {source}\n", "类别统计:"]
            for k, v in stats.items():
                lines.append(f"- {k}: {v}")
            lines.append("\n明细:")
            for item in detections:
                lines.append(
                    f"{item['class_name']} | {item['confidence']:.3f} | {item['bbox']}"
                )

        output_path.write_text("\n".join(lines), encoding="utf-8")
