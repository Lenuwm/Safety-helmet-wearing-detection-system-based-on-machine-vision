"""对话框模块。"""

from PySide6.QtWidgets import QMessageBox


def show_info(parent, title: str, text: str) -> None:
    """显示信息提示。"""
    QMessageBox.information(parent, title, text)


def show_error(parent, title: str, text: str) -> None:
    """显示错误提示。"""
    QMessageBox.critical(parent, title, text)


def show_about(parent) -> None:
    """显示关于信息。"""
    text = (
        "软件名称：基于深度学习的安全防护用品识别与检测系统\n"
        "版本：v1.0.0\n"
        "作者：开发者（占位）\n\n"
        "功能简介：支持图片、视频、摄像头的 PPE 识别检测，"
        "可导出检测结果与简报。\n\n"
        "[软件著作权申请版文案占位]\n"
    )
    QMessageBox.about(parent, "关于软件", text)


def show_help(parent) -> None:
    """显示帮助信息。"""
    text = (
        "使用流程：\n"
        "1. 在“模型”菜单加载 .pt 权重。\n"
        "2. 可选加载类别文件 classes.yaml/json。\n"
        "3. 在左侧设置置信度、IoU、输入尺寸、输出目录。\n"
        "4. 通过“检测”菜单执行图片/文件夹/视频/摄像头检测。\n"
        "5. 在右侧查看结果图像、目标表格与统计，支持导出 CSV/简报。"
    )
    QMessageBox.information(parent, "帮助", text)
