# 基于深度学习的安全防护用品识别与检测系统

本项目是一个面向工业/施工场景的桌面软件，支持加载本地训练好的 YOLO 权重进行图片、文件夹、视频、摄像头检测，适合交付与软件著作权材料整理。

## 1. 功能概览
- PySide6 桌面 GUI，菜单 + 控制面板 + 结果展示区。
- 模型管理：加载 `.pt` 权重、类别配置文件（YAML/JSON）。
- 检测任务：单图、批量图片、视频、摄像头实时检测。
- 结果展示：目标框、类别、置信度、坐标表格、类别统计。
- 结果导出：CSV 与 TXT/Markdown 简报。
- 配置持久化：自动保存上次模型路径、输出目录、阈值参数。
- 日志记录：关键操作写入 `logs/app.log`。

## 2. 安装步骤
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

## 3. 运行方式
```bash
python app.py
```

## 4. 打包（PyInstaller 示例）
```bash
pip install pyinstaller
pyinstaller -F -w -n PPE_Detection_System \
  --add-data "assets;assets" \
  --add-data "config;config" \
  app.py
```
Windows 下可将 `;` 用于 `--add-data` 分隔符，Linux/macOS 请改为 `:`。

## 5. 使用注意事项
1. 软件启动不依赖模型，可先打开界面再加载模型。
2. 若未加载模型直接检测，会给出友好提示。
3. 建议使用本地 NVIDIA/CPU 环境运行，避免模型文件路径包含非法字符。
4. 若摄像头无法打开，请检查权限或设备占用。


## 6. 第三方依赖说明
- **PySide6**：GUI 框架。
- **Ultralytics**：YOLO 推理接口。
- **OpenCV**：图像与视频读写处理。
- **NumPy**：数组与图像数据处理。
- **PyYAML**：加载类别配置文件。
- **Pandas**：可选数据处理能力（便于后续扩展统计分析）。

> 说明：第三方库仅作为基础运行依赖，业务逻辑、配置管理、导出模块、界面组织均为本项目原创封装。

## 7. 资源目录说明
- `assets/` 目录用于放置图标资源，当前仓库不提供二进制文件。
- 请参考 `assets/README.md`，按需在本地补充图标，不要提交到版本库。

