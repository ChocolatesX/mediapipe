# 手势识别本机全流程指南（采集 / 训练 / 推理）

本文档说明如何在 **Windows 11 + Python 3（无 GPU）** 上，使用 MediaPipe Model Maker 完成自定义手势的**本机采集、训练与推理**。

> 适用场景：识别自定义手势（如 `rock`、`peace`），不依赖云服务器。

---

## 目录

1. [整体流程](#整体流程)
2. [环境要求](#环境要求)
3. [项目目录结构](#项目目录结构)
4. [环境安装（Windows）](#环境安装windows)
5. [第一步：采集训练数据](#第一步采集训练数据)
6. [第二步：训练模型](#第二步训练模型)
7. [第三步：本机推理](#第三步本机推理)
8. [可调参数说明](#可调参数说明)
9. [常见问题](#常见问题)
10. [参考链接](#参考链接)

---

## 整体流程

```
摄像头采集图片 → 按手势分文件夹存放 → Model Maker 训练 → 导出 .task → 本机实时识别
```

MediaPipe 手势自定义训练**不会**从头训练大模型，而是在预训练的手部检测 / 关键点 / 嵌入模型之上，只训练一个很小的分类层。因此 **CPU 即可训练**，无需 GPU。

---

## 环境要求

| 项目 | 建议 |
|------|------|
| 操作系统 | Windows 10 / 11 |
| Python | 3.9 或 3.10（推荐 3.10） |
| GPU | 不需要 |
| 摄像头 | 用于采集与实时推理 |

---

## 项目目录结构

在任意目录（例如 `D:\gesture_project`）创建如下结构：

```
gesture_project/
├── data/                          # 训练数据
│   ├── none/                      # 必须：负样本（非目标手势）
│   ├── rock/                      # 自定义手势 1
│   └── peace/                     # 自定义手势 2
├── models/                        # 训练输出
│   └── gesture_recognizer.task
├── scripts/
│   ├── collect_images.py          # 采集脚本
│   ├── train_gesture.py           # 训练脚本
│   └── recognize_gesture.py       # 推理脚本
└── requirements.txt
```

仓库中提供了可直接使用的示例脚本：

```
mediapipe/examples/desktop/gesture_recognizer_custom/
├── collect_images.py
├── train_gesture.py
├── recognize_gesture.py
└── requirements.txt
```

可将该目录复制到本机项目中使用。

---

## 环境安装（Windows）

### 1. 创建虚拟环境

在 **PowerShell** 或 **CMD** 中执行：

```powershell
cd D:\gesture_project
python -m venv .venv
.venv\Scripts\activate
python -m pip install -U pip wheel
pip install "setuptools==69.5.1"
```

> 固定 `setuptools` 版本可避免安装 `mediapipe-model-maker` 时 `seqeval` 构建失败。

### 2. 安装依赖

Windows 上 `mediapipe-model-maker` 直接 `pip install` 常因 `tensorflow-text` 等依赖失败。手势训练只需 Model Maker 的手势模块，推荐分步安装：

```powershell
pip install "keras<3.0.0" ^
            "tensorflow==2.15.1" ^
            "numpy<2" ^
            "opencv-python" ^
            "mediapipe" ^
            "absl-py" ^
            "pillow" ^
            "pyyaml>6.0.0"

pip install "mediapipe-model-maker==0.2.1.4" --no-deps
```

或使用项目自带的 `requirements.txt`：

```powershell
pip install -r requirements.txt
pip install "mediapipe-model-maker==0.2.1.4" --no-deps
```

### 3. 验证安装

```powershell
python -c "from mediapipe_model_maker import gesture_recognizer; print('Model Maker OK')"
python -c "from mediapipe.tasks.python import vision; print('MediaPipe Tasks OK')"
```

两条命令均输出 `OK` 即表示环境就绪。

---

## 第一步：采集训练数据

### 数据格式要求

- 目录结构：`<data_root>/<手势名>/*.jpg`
- **必须**包含 `none` 文件夹，存放不属于任何目标手势的手部图片（负样本）
- 每个自定义手势单独一个文件夹，文件夹名即为训练后的标签名
- 建议每类 **50～100 张** 图片，光线和背景尽量多样

示例：

```
data/
├── none/
│   ├── none_0000.jpg
│   └── ...
├── rock/
│   ├── rock_0000.jpg
│   └── ...
└── peace/
    ├── peace_0000.jpg
    └── ...
```

### 运行采集脚本

```powershell
cd D:\gesture_project
.venv\Scripts\activate
python scripts\collect_images.py --gesture rock --output data\rock
```

**操作说明：**

| 按键 | 功能 |
|------|------|
| 空格 | 保存当前帧 |
| `q` | 退出 |

对每个手势重复执行，**不要忘记采集 `none`**：

```powershell
python scripts\collect_images.py --gesture none --output data\none
python scripts\collect_images.py --gesture rock --output data\rock
python scripts\collect_images.py --gesture peace --output data\peace
```

---

## 第二步：训练模型

### 运行训练

```powershell
cd D:\gesture_project
.venv\Scripts\activate
python scripts\train_gesture.py --data data --export models
```

训练完成后会生成：

| 文件 | 说明 |
|------|------|
| `models/gesture_recognizer.task` | **推理所需**，复制到项目中即可 |
| `models/metadata.json` | 模型结构说明，推理不需要 |

### 训练耗时参考（CPU）

| 数据量 | 大约耗时 |
|--------|----------|
| 每类 50 张，3 类 | 5～15 分钟 |
| 每类 100 张，5 类 | 15～40 分钟 |

首次训练会下载预训练子模型，需要联网。

---

## 第三步：本机推理

### 运行实时识别

```powershell
cd D:\gesture_project
.venv\Scripts\activate
python scripts\recognize_gesture.py --model models\gesture_recognizer.task
```

摄像头画面左上角会显示识别到的手势名称和置信度。按 `q` 退出。

### 在自有代码中调用

```python
import cv2
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

options = vision.GestureRecognizerOptions(
    base_options=python.BaseOptions(
        model_asset_path="models/gesture_recognizer.task"
    ),
    num_hands=1,
    min_hand_detection_confidence=0.5,
)

recognizer = vision.GestureRecognizer.create_from_options(options)

cap = cv2.VideoCapture(0)
while cap.isOpened():
    ok, frame = cap.read()
    if not ok:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = vision.Image(image_format=vision.ImageFormat.SRGB, data=rgb)
    result = recognizer.recognize(mp_image)

    if result.gestures:
        for gestures in result.gestures:
            if gestures:
                print(gestures[0].category_name, gestures[0].score)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
```

---

## 可调参数说明

### 训练参数（`train_gesture.py`）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--epochs` | 15 | 训练轮数 |
| `--batch-size` | 4 | 批大小，CPU 可试 4～8 |
| `--learning-rate` | 0.001 | 学习率 |
| `--export` | `models` | 模型输出目录 |

### 推理参数（`recognize_gesture.py`）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--model` | `models/gesture_recognizer.task` | 模型路径 |
| `--num-hands` | 1 | 最大检测手数 |
| `--camera` | 0 | 摄像头索引 |

### 内置手势类别（预置分类器）

若使用官方预置模型，内置手势包括：

`None`, `Closed_Fist`, `Open_Palm`, `Pointing_Up`, `Thumb_Down`, `Thumb_Up`, `Victory`, `ILoveYou`

自定义训练的 `.task` 文件中，**自定义手势标签**与训练时文件夹名一致（如 `rock`、`peace`），同时仍包含内置分类器。

---

## 常见问题

### 1. `pip install mediapipe-model-maker` 报 `seqeval` 错误

**原因：** `setuptools` 版本过新，与旧版 `seqeval` 不兼容。

**解决：** 使用虚拟环境，固定 `setuptools==69.5.1`，并用 `--no-deps` 安装（见[环境安装](#环境安装windows)）。

### 2. `ModuleNotFoundError: No module named 'keras.src.engine'`

**原因：** 安装了 Keras 3.x。

**解决：**

```powershell
pip install "keras<3.0.0" "tensorflow==2.15.1"
```

### 3. 训练报 `Label set does not contain label "None"`

**原因：** 缺少 `none` 负样本文件夹。

**解决：** 在 `data/` 下创建 `none` 文件夹并采集图片。

### 4. 训练报 `No valid hand is detected`

**原因：** 图片中手部不清晰或未入镜。

**解决：** 重新采集，确保手掌完整、光线充足、背景简洁。

### 5. 推理时识别不准

可尝试：

- 增加每类训练图片数量（100+）
- 提高 `none` 负样本多样性
- 调高训练 `--epochs`（如 20～30）
- 推理时调整 `min_hand_detection_confidence`（默认 0.5）

### 6. 摄像头打不开

- 检查是否被其他程序占用
- 尝试 `--camera 1` 切换摄像头索引
- 笔记本确认已授权摄像头权限

---

## 参考链接

- [MediaPipe Gesture Recognizer 官方文档](https://developers.google.com/edge/mediapipe/solutions/vision/gesture_recognizer)
- [手势模型自定义指南](https://developers.google.com/edge/mediapipe/solutions/customization/gesture_recognizer)
- 本仓库 Model Maker 实现：`mediapipe/model_maker/python/vision/gesture_recognizer/`
- 本仓库 Tasks API：`mediapipe/tasks/python/vision/gesture_recognizer.py`

---

## 快速命令备忘

```powershell
# 环境
python -m venv .venv
.venv\Scripts\activate
pip install -U pip wheel
pip install "setuptools==69.5.1"
pip install -r requirements.txt
pip install "mediapipe-model-maker==0.2.1.4" --no-deps

# 采集
python scripts\collect_images.py --gesture none --output data\none
python scripts\collect_images.py --gesture rock --output data\rock

# 训练
python scripts\train_gesture.py --data data --export models

# 推理
python scripts\recognize_gesture.py --model models\gesture_recognizer.task
```
