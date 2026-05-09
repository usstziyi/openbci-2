"""Generate a structured OpenBCI Cyton learning plan and notebooks.

The generated notebooks are intentionally self-contained: hardware-specific
cells fall back to BrainFlow's synthetic board or simulated data so learners
can run the curriculum before connecting a Cyton board.
"""

from __future__ import annotations

import json
from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).resolve().parent
NOTEBOOK_DIR = ROOT / "notebooks"


def nb(markdown_or_code_cells):
    cells = []
    for kind, source in markdown_or_code_cells:
        source = dedent(source).strip("\n")
        cell = {
            "cell_type": kind,
            "metadata": {},
            "source": [line + "\n" for line in source.splitlines()],
        }
        if kind == "code":
            cell.update({"execution_count": None, "outputs": []})
        cells.append(cell)
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.11",
                "mimetype": "text/x-python",
                "codemirror_mode": {"name": "ipython", "version": 3},
                "pygments_lexer": "ipython3",
                "nbconvert_exporter": "python",
                "file_extension": ".py",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def write_notebook(name: str, cells):
    NOTEBOOK_DIR.mkdir(exist_ok=True)
    path = NOTEBOOK_DIR / name
    path.write_text(json.dumps(nb(cells), ensure_ascii=False, indent=2), encoding="utf-8")


README = r"""
# OpenBCI Cyton 开源脑机设备系统化学习计划

> 适用对象：具备基础 Python 编程能力、了解基本神经科学与信号处理概念，并希望把 OpenBCI Cyton 用于 EEG/EMG/ECG、实时采集、离线分析或入门级 BCI 原型的学习者。

## 1. 总体概述

OpenBCI Cyton 是 OpenBCI 的 8 通道开源生物电采集板，可采集 EEG、EMG、ECG 等 ExG 信号；Cyton + Daisy 可扩展到 16 通道。OpenBCI 官方 FAQ 说明，Cyton 通过 USB Dongle 与电脑无线通信，常规采样率为 250 Hz；Cyton + Daisy 因通道扩展与链路带宽限制，常见有效通道采样配置需要特别理解。OpenBCI 官方 GUI 支持实时显示、录制、回放、滤波和通过 UDP/OSC/LSL/Serial 输出数据。Python 侧推荐使用 BrainFlow，因为 OpenBCI 官方文档也提示 Cyton 原始数据解析已由 BrainFlow 妥善处理，并且 BrainFlow 提供 BoardShim、DataFilter、MLModel 三类核心 API。

### 应用场景

- 教学与实验入门：观察 alpha 波、肌电动作、心电节律和基础频谱特征。
- 研究原型：基于 10-20 系统布置少量 EEG 通道，进行刺激同步、事件标记、频带能量分析。
- 实时 BCI：用 Band Power、alpha ratio、EMG 包络或简单分类器驱动反馈。
- 开源硬件与协议学习：理解 ADS1299 24-bit 数据、Cyton 串口命令、RFDuino Dongle 通信与官方固件库结构。

### 学习路径图

```mermaid
flowchart LR
    U1["Unit 1\n设备、环境与数据模型"] --> U2["Unit 2\nCyton 连接与采集"]
    U2 --> U3["Unit 3\n数据格式、计数与缩放"]
    U3 --> U4["Unit 4\nEEG 布线与信号质量"]
    U4 --> U5["Unit 5\n滤波、频谱与特征"]
    U5 --> U6["Unit 6\n实时流、标记与小型 BCI"]
```

## 2. 官方依据

- OpenBCI Cyton Getting Started Guide: https://docs.openbci.com/GettingStarted/Boards/CytonGS/
- OpenBCI Setting up for EEG: https://docs.openbci.com/GettingStarted/Biosensing-Setups/EEGSetup/
- OpenBCI Cyton Data Format: https://docs.openbci.com/Cyton/CytonDataFormat/
- OpenBCI Cyton Board SDK: https://docs.openbci.com/Cyton/CytonSDK/
- OpenBCI GUI Docs: https://docs.openbci.com/Software/OpenBCISoftware/GUIDocs/
- OpenBCI GUI Widget Guide: https://docs.openbci.com/Software/OpenBCISoftware/GUIWidgets/
- OpenBCI LSL Guide: https://docs.openbci.com/Software/CompatibleThirdPartySoftware/LSL/
- OpenBCI official GitHub organization: https://github.com/OpenBCI
- OpenBCI_GUI official repository: https://github.com/OpenBCI/OpenBCI_GUI
- OpenBCI_Cyton_Library official repository: https://github.com/OpenBCI/OpenBCI_Cyton_Library
- BrainFlow documentation: https://brainflow.readthedocs.io/en/stable/
- BrainFlow Supported Boards: https://brainflow.readthedocs.io/en/stable/SupportedBoards.html
- BrainFlow User API: https://brainflow.readthedocs.io/en/stable/UserAPI.html
- BrainFlow examples: https://brainflow.readthedocs.io/en/stable/Examples.html

## 3. 推荐环境与依赖

建议使用 Python 3.11 或 3.12。BrainFlow 当前 PyPI 稳定版可用到 `5.21.0`，本课程锁定一组面向教学的可复现依赖：

```bash
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
jupyter lab
```

依赖清单见 [requirements.txt](requirements.txt)：

| 包 | 版本 | 用途 |
|---|---:|---|
| brainflow | 5.21.0 | Cyton/Synthetic board 采集、数据格式元信息、滤波 API |
| numpy | 2.4.4 | 数值计算与模拟信号 |
| scipy | 1.17.1 | Welch PSD、Butterworth 滤波、峰值检测 |
| pandas | 3.0.2 | 表格化数据与 CSV 读写 |
| matplotlib | 3.10.9 | 时域、频域与实时窗口可视化 |
| mne | 1.12.1 | EEG 数据结构、通道信息、事件与 epoch 概念 |
| pylsl | 1.18.2 | LSL 流输入/输出示例 |
| ipykernel | 7.2.0 | Jupyter kernel |
| notebook | 7.5.6 | Notebook 运行环境 |
| jupyterlab | 4.5.7 | 推荐交互环境 |

## 4. Cyton 连接要求与前置配置

1. 硬件：Cyton Board、OpenBCI USB Dongle、电池、电极与导线。OpenBCI 入门文档要求先插入 Dongle，再给 Cyton 上电。
2. Dongle：确认 Dongle 开关位于 `GPIO 6` 而非 `RESET`。
3. Cyton：电源拨到 `PC`，使用官方电池或符合板载输入电压范围的电池，避免反接和过压。
4. 驱动：按 OpenBCI GUI 安装说明安装 FTDI VCP driver。Windows 串口形如 `COM3`；Linux 常见 `/dev/ttyUSB0`；macOS 需使用 `/dev/cu.*` 而非 `/dev/tty.*`。
5. GUI 验证：先用 OpenBCI GUI 选择 `LIVE (from Cyton)`、`Serial (from Dongle)`、对应串口、8 channels，确认能 `Start Data Stream`。
6. Python 采集：BrainFlow 使用 `BoardIds.CYTON_BOARD`，并在 `BrainFlowInputParams.serial_port` 中填入串口。
7. 安全：OpenBCI 不是医疗诊断设备。人体实验需遵守本地伦理、安全与隐私规范，不要在充电或接市电风险不明的状态下接触人体。

## 5. 单元划分

### Unit 1：设备、环境与数据模型

- Notebook: [notebooks/unit_01_orientation_environment.ipynb](notebooks/unit_01_orientation_environment.ipynb)
- 学习目标：理解 Cyton、Dongle、GUI、BrainFlow 的角色；完成 Python 环境检查；掌握 BrainFlow 的 board id、sampling rate、channel row index 数据模型。
- 核心概念：8 通道 ExG、250 Hz 默认采样、BoardShim 统一采集接口、Synthetic board 用于无硬件练习。
- 关键技术点：依赖版本检查、BoardShim 静态元信息查询、构造多通道 DataFrame。
- 实践任务：读取 BrainFlow 元信息，生成一段模拟 EEG，并绘制通道时域图。

### Unit 2：Cyton 连接、会话生命周期与原始采集

- Notebook: [notebooks/unit_02_cyton_acquisition_brainflow.ipynb](notebooks/unit_02_cyton_acquisition_brainflow.ipynb)
- 学习目标：掌握 Cyton 串口连接、BrainFlow session 生命周期、实时缓冲读取和 CSV 记录。
- 核心概念：`prepare_session()`、`start_stream()`、`get_board_data()`、`release_session()`；真实 Cyton 与 synthetic fallback 的区别。
- 关键技术点：串口参数、异常清理、timestamp、marker、数据落盘。
- 实践任务：无硬件时运行 synthetic 采集；有硬件时修改 `SERIAL_PORT`，采集 10 秒真实 Cyton 数据并保存。

### Unit 3：Cyton 数据格式、24-bit 计数与物理量缩放

- Notebook: [notebooks/unit_03_data_format_scaling.ipynb](notebooks/unit_03_data_format_scaling.ipynb)
- 学习目标：理解官方 Cyton binary packet、24-bit two's complement、accelerometer 16-bit 数据和 EEG count-to-voltage 缩放。
- 核心概念：`0xA0` header、sample number、8 个 24-bit ADS1299 channel、6 byte aux、`0xCx` footer、默认 gain 24。
- 关键技术点：符号扩展、`4.5 / gain / (2^23 - 1)` 量程公式、BrainFlow 已对 Cyton 用户执行缩放。
- 实践任务：解析模拟 packet，验证正负计数转换，计算 microvolt 值，演示 Cyton+Daisy 交替包的教学模型。

### Unit 4：EEG 布线、参考、BIAS 与信号质量控制

- Notebook: [notebooks/unit_04_eeg_setup_signal_quality.ipynb](notebooks/unit_04_eeg_setup_signal_quality.ipynb)
- 学习目标：掌握官方 EEG setup 中 SRB2、BIAS、N1P-N8P 的作用，理解 alpha 波采集任务和常见噪声来源。
- 核心概念：10-20 系统、Fp/O 区域、共同参考、BIAS 噪声抵消、未使用通道关闭、原始数据极性说明。
- 关键技术点：通道质量指标、RMS、line noise ratio、alpha band power、眼动/肌电伪迹识别。
- 实践任务：模拟睁眼/闭眼 alpha 数据，计算每通道质量指标，绘制 PSD 并定位 8-12 Hz alpha 峰。

### Unit 5：滤波、频谱、频带能量与基础分析

- Notebook: [notebooks/unit_05_filtering_features.ipynb](notebooks/unit_05_filtering_features.ipynb)
- 学习目标：建立 EEG 预处理流水线，理解滤波参数对生理解释的影响，提取基础频带特征。
- 核心概念：DC offset、高通、低通、notch、Welch PSD、delta/theta/alpha/beta/gamma band power。
- 关键技术点：零相位滤波、滤波前后对比、窗口长度、alpha ratio、特征表。
- 实践任务：对模拟 Cyton 数据执行 1-45 Hz bandpass 与 50/60 Hz notch，输出频带能量和 alpha ratio。

### Unit 6：实时流、事件标记、LSL 与小型 BCI 原型

- Notebook: [notebooks/unit_06_realtime_markers_lsl_bci.ipynb](notebooks/unit_06_realtime_markers_lsl_bci.ipynb)
- 学习目标：理解 OpenBCI GUI Networking/LSL 与 BrainFlow marker 的用途，搭建最小实时特征反馈循环。
- 核心概念：rolling window、marker channel、event alignment、LSL stream、阈值分类器。
- 关键技术点：窗口缓存、实时 PSD、marker 插入、可选 pylsl 输出、延迟与实验同步注意事项。
- 实践任务：运行 60 秒以下的 rolling alpha feedback demo；可选创建 LSL stream 并发送特征。

## 6. 单元审查与打磨建议

| 单元 | 可能的模糊点或风险 | 打磨建议与优化方案 |
|---|---|---|
| Unit 1 | 初学者可能把 BrainFlow row index 误解为电极物理编号。 | 在教学时反复区分“数据矩阵行号”和“Cyton 通道编号”；建议加入一张本地通道映射图。 |
| Unit 2 | 无硬件 fallback 容易让学习者忽略真实串口权限和 GUI 验证流程。 | 要求每次真实采集前先完成 GUI smoke test；Linux/macOS 加入串口权限检查记录。 |
| Unit 3 | 官方文档中的 raw packet 与 BrainFlow 返回的已缩放数据容易混淆。 | 明确标注：packet parser 用于理解协议或 SD 原始数据，BrainFlow Cyton 通常已返回 microvolts。 |
| Unit 4 | SRB2、BIAS、AGND、参考电极的作用容易被混用。 | 教学时用“测量参考”和“噪声抵消/身体偏置”分开解释；EMG/ECG 单元扩展时再介绍 AGND。 |
| Unit 5 | 滤波参数可能被机械套用，导致诱发电位或低频任务失真。 | 每个实验先写明目标频段与可接受延迟；对 ERP/P300 任务另设更保守滤波模板。 |
| Unit 6 | 实时反馈 demo 的阈值分类器不等同于严谨 BCI 模型。 | 把它作为系统集成练习；后续应加入校准集、交叉验证、混淆矩阵与在线漂移监控。 |

### 知识衔接评估

整体顺序是从“设备与 API 抽象”到“真实采集”，再深入“底层数据格式”，随后进入“电极设置与信号质量”，最后做“分析与实时应用”。这一顺序避免一开始就陷入协议细节，也避免在不知道信号来源的情况下直接做滤波和分类。Unit 3 放在 Unit 2 后面，是因为学习者先看到 BrainFlow 的高层数据，再理解官方 raw packet，能更清楚地区分“采集接口”和“底层协议”。Unit 4 放在分析前，能把硬件布线、参考、噪声问题前置，降低后续频谱分析的误判。

建议后续扩展两个专题：一是 Cyton + Daisy 的 16 通道时序与 SD 原始记录专题；二是事件相关电位 P300/SSVEP 的实验设计专题，配合外部触发和 LSL/LabRecorder 使用。
"""


REQUIREMENTS = """
brainflow==5.21.0
numpy==2.4.4
scipy==1.17.1
pandas==3.0.2
matplotlib==3.10.9
mne==1.12.1
pylsl==1.18.2
ipykernel==7.2.0
notebook==7.5.6
jupyterlab==4.5.7
"""


UNIT_01 = [
    ("markdown", """
    # Unit 1：设备、环境与 BrainFlow 数据模型

    本单元把 Cyton 学习拆成三个对象：硬件采集链路、OpenBCI GUI 验证链路、Python/BrainFlow 分析链路。先用 Synthetic board 练习，是为了在没有真实设备时仍能跑通数据结构、可视化和基础分析流程。
    """),
    ("markdown", """
    ## Cell 1 目标：导入依赖并检查版本

    如果这里失败，先回到总文档执行 `pip install -r requirements.txt`。版本检查让课程材料在多人教学时更容易复现。
    """),
    ("code", """
    import importlib.metadata as metadata
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt

    packages = ["brainflow", "numpy", "pandas", "matplotlib", "scipy"]
    for package in packages:
        print(f"{package:10s}", metadata.version(package))
    """),
    ("markdown", """
    ## Cell 2 目标：读取 BrainFlow 对 Cyton 和 Synthetic board 的元信息

    BrainFlow 返回二维矩阵：行是不同数据类型或通道，列是连续采样点。不要把行号直接等同于电极插孔编号，真实映射应通过 `get_eeg_channels()` 等 API 查询。
    """),
    ("code", """
    from brainflow.board_shim import BoardShim, BoardIds

    cyton_id = BoardIds.CYTON_BOARD.value
    synthetic_id = BoardIds.SYNTHETIC_BOARD.value

    for board_id, label in [(cyton_id, "Cyton"), (synthetic_id, "Synthetic")]:
        sampling_rate = BoardShim.get_sampling_rate(board_id)
        eeg_rows = BoardShim.get_eeg_channels(board_id)
        timestamp_row = BoardShim.get_timestamp_channel(board_id)
        print(f"{label}: sampling_rate={sampling_rate} Hz")
        print(f"{label}: eeg_rows={eeg_rows}")
        print(f"{label}: timestamp_row={timestamp_row}")
        print("-" * 60)
    """),
    ("markdown", """
    ## Cell 3 目标：构造一段可控的多通道 EEG 样例

    这里生成 8 个通道，每个通道包含 10 Hz alpha、低频漂移和随机噪声。单位使用 microvolts，便于与 BrainFlow 对 Cyton 返回的常见单位保持一致。
    """),
    ("code", """
    fs = 250
    duration_s = 4
    n_samples = fs * duration_s
    time_s = np.arange(n_samples) / fs
    rng = np.random.default_rng(42)

    simulated = []
    for ch in range(8):
        # alpha 幅度故意随通道变化，便于后续观察通道差异。
        alpha = (8 + ch) * np.sin(2 * np.pi * 10 * time_s)
        drift = 20 * np.sin(2 * np.pi * 0.2 * time_s + ch / 3)
        noise = rng.normal(0, 3, size=n_samples)
        simulated.append(alpha + drift + noise)

    eeg = np.vstack(simulated)
    columns = [f"ch_{idx + 1}" for idx in range(eeg.shape[0])]
    df = pd.DataFrame(eeg.T, columns=columns)
    df.insert(0, "time_s", time_s)
    df.head()
    """),
    ("markdown", """
    ## Cell 4 目标：绘制通道时域波形

    多通道 EEG 不适合直接重叠绘制。本例给每个通道添加垂直偏移，只用于可视化，不改变原始数据。
    """),
    ("code", """
    plt.figure(figsize=(12, 6))
    offset_uv = 80
    for idx, ch in enumerate(columns):
        # 垂直偏移只用于显示，真实分析仍使用 df[ch] 原值。
        plt.plot(df["time_s"], df[ch] + idx * offset_uv, lw=1, label=ch)

    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude + display offset (microvolts)")
    plt.title("Simulated 8-channel Cyton-like EEG")
    plt.yticks([i * offset_uv for i in range(8)], columns)
    plt.grid(alpha=0.25)
    plt.show()
    """),
    ("markdown", """
    ## Cell 5 目标：把 BrainFlow 元信息整理成课程用表

    这个小表是后续 notebook 的通用心智模型：先知道采样率和 EEG 行，再取数据、滤波和分析。
    """),
    ("code", """
    summary = pd.DataFrame(
        [
            {
                "board": "OpenBCI Cyton",
                "board_id": cyton_id,
                "sampling_rate_hz": BoardShim.get_sampling_rate(cyton_id),
                "eeg_rows": BoardShim.get_eeg_channels(cyton_id),
                "timestamp_row": BoardShim.get_timestamp_channel(cyton_id),
            },
            {
                "board": "BrainFlow Synthetic",
                "board_id": synthetic_id,
                "sampling_rate_hz": BoardShim.get_sampling_rate(synthetic_id),
                "eeg_rows": BoardShim.get_eeg_channels(synthetic_id),
                "timestamp_row": BoardShim.get_timestamp_channel(synthetic_id),
            },
        ]
    )
    summary
    """),
]


UNIT_02 = [
    ("markdown", """
    # Unit 2：Cyton 连接、会话生命周期与原始采集

    本单元对应官方 Cyton Getting Started 中的 Dongle、串口、GUI smoke test，再进入 BrainFlow 采集。默认使用 Synthetic board，填入 `SERIAL_PORT` 后才连接真实 Cyton。
    """),
    ("markdown", """
    ## Cell 1 目标：配置采集模式

    Windows 串口通常是 `COM3` 这类名称。macOS 使用 `/dev/cu.*`，Linux 常见 `/dev/ttyUSB0`。没有硬件时保留 `SERIAL_PORT = None`。
    """),
    ("code", """
    import time
    from pathlib import Path

    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    from brainflow.board_shim import BoardShim, BrainFlowInputParams, BoardIds

    SERIAL_PORT = None  # 示例："COM3"、"/dev/cu.usbserial-DM00XXXX"、"/dev/ttyUSB0"
    RECORD_SECONDS = 8
    OUTPUT_DIR = Path("../data")
    OUTPUT_DIR.mkdir(exist_ok=True)

    use_real_cyton = SERIAL_PORT is not None
    board_id = BoardIds.CYTON_BOARD.value if use_real_cyton else BoardIds.SYNTHETIC_BOARD.value
    print("Using", "real Cyton" if use_real_cyton else "BrainFlow synthetic board")
    """),
    ("markdown", """
    ## Cell 2 目标：封装安全采集函数

    真实设备连接失败时，最常见原因是串口被 GUI 占用、Dongle 开关位置不对、FTDI 驱动缺失或串口权限不足。`finally` 中释放 session 可以减少串口锁死。
    """),
    ("code", """
    def acquire_board_data(board_id: int, serial_port: str | None, seconds: int) -> np.ndarray:
        params = BrainFlowInputParams()
        if serial_port:
            params.serial_port = serial_port

        board = BoardShim(board_id, params)
        try:
            board.prepare_session()
            board.start_stream()
            time.sleep(seconds)
            # get_board_data 会从内部 ring buffer 取出并清空已采样数据。
            data = board.get_board_data()
        finally:
            if board.is_prepared():
                board.stop_stream()
                board.release_session()
        return data


    raw = acquire_board_data(board_id, SERIAL_PORT, RECORD_SECONDS)
    print(raw.shape)
    """),
    ("markdown", """
    ## Cell 3 目标：提取 EEG、timestamp 和 marker 行

    BrainFlow 不同板子的矩阵行定义不同，所以必须用 API 查询行号，而不是硬编码。
    """),
    ("code", """
    eeg_rows = BoardShim.get_eeg_channels(board_id)
    timestamp_row = BoardShim.get_timestamp_channel(board_id)
    marker_row = BoardShim.get_marker_channel(board_id)
    fs = BoardShim.get_sampling_rate(board_id)

    eeg = raw[eeg_rows, :]
    timestamps = raw[timestamp_row, :]
    markers = raw[marker_row, :]

    print(f"fs={fs} Hz, eeg shape={eeg.shape}, duration≈{eeg.shape[1] / fs:.2f}s")
    print(f"timestamp range: {timestamps.min():.3f} - {timestamps.max():.3f}")
    """),
    ("markdown", """
    ## Cell 4 目标：保存为课程 CSV

    对于真实 Cyton，BrainFlow 通常已返回缩放后的 EEG microvolts。这里保存的是课程友好的宽表，便于后续 pandas/MNE 读取。
    """),
    ("code", """
    channel_names = [f"eeg_{idx + 1}" for idx in range(len(eeg_rows))]
    data_df = pd.DataFrame(eeg.T, columns=channel_names)
    data_df.insert(0, "timestamp", timestamps)
    data_df["marker"] = markers

    csv_path = OUTPUT_DIR / ("cyton_capture.csv" if use_real_cyton else "synthetic_capture.csv")
    data_df.to_csv(csv_path, index=False)
    print(f"Saved {csv_path.resolve()}")
    data_df.head()
    """),
    ("markdown", """
    ## Cell 5 目标：快速可视化采集片段

    这一步不是严谨质量控制，只是确认数据形态、采样长度和通道矩阵没有明显错误。
    """),
    ("code", """
    seconds_to_plot = min(5, RECORD_SECONDS)
    n_plot = seconds_to_plot * fs
    t = np.arange(min(n_plot, eeg.shape[1])) / fs

    plt.figure(figsize=(12, 6))
    for idx, name in enumerate(channel_names[:8]):
        # 每个通道加显示偏移，避免波形互相遮挡。
        plt.plot(t, data_df[name].iloc[: len(t)] + idx * 100, lw=0.8)
    plt.yticks([i * 100 for i in range(min(8, len(channel_names)))], channel_names[:8])
    plt.xlabel("Time (s)")
    plt.title("Acquired EEG preview")
    plt.grid(alpha=0.25)
    plt.show()
    """),
]


UNIT_03 = [
    ("markdown", """
    # Unit 3：Cyton 数据格式、24-bit 计数与物理量缩放

    官方 Cyton Data Format 说明：PC 侧 binary packet 以 `0xA0` 开头，随后是 sample number、8 个 ADS1299 24-bit signed EEG 值、6 byte aux，最后是 `0xCx` footer。BrainFlow 已经帮 Cyton 用户处理常规缩放，但理解底层格式有助于调试 SD 原始数据、固件和协议。
    """),
    ("markdown", """
    ## Cell 1 目标：实现 24-bit 和 16-bit 符号扩展

    ADS1299 原生输出 24-bit two's complement。Python 没有固定 24-bit int 类型，所以要手动判断符号位。
    """),
    ("code", """
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt


    def int24_be_to_int32(raw3: bytes) -> int:
        # 将 3 字节大端二进制补码转换为 Python 整数。
        value = (raw3[0] << 16) | (raw3[1] << 8) | raw3[2]
        if value & 0x800000:
            value -= 1 << 24
        return value


    def int16_be_to_int32(raw2: bytes) -> int:
        # 将 2 字节大端二进制补码转换为 Python 整数。
        value = (raw2[0] << 8) | raw2[1]
        if value & 0x8000:
            value -= 1 << 16
        return value


    tests = [b"\\x00\\x00\\x01", b"\\x7f\\xff\\xff", b"\\x80\\x00\\x00", b"\\xff\\xff\\xff"]
    [int24_be_to_int32(x) for x in tests]
    """),
    ("markdown", """
    ## Cell 2 目标：解析一个模拟 Cyton packet

    为便于教学，这里构造 33 byte packet：1 byte header、1 byte sample number、24 byte EEG、6 byte accelerometer、1 byte footer。
    """),
    ("code", """
    def int_to_24be(value: int) -> bytes:
        if value < 0:
            value += 1 << 24
        return bytes([(value >> 16) & 0xFF, (value >> 8) & 0xFF, value & 0xFF])


    eeg_counts = [0, 1000, -1000, 25000, -25000, 500000, -500000, 123456]
    accel_counts = [100, -50, 25]

    packet = bytearray([0xA0, 42])
    for count in eeg_counts:
        packet.extend(int_to_24be(count))
    for count in accel_counts:
        packet.extend(count.to_bytes(2, byteorder="big", signed=True))
    packet.append(0xC0)

    print(len(packet), packet[:2], hex(packet[-1]))
    """),
    ("markdown", """
    ## Cell 3 目标：把 packet 转换为结构化记录

    Footer 的低 4 bit 表示 packet type。`0xC0` 是标准 accelerometer packet；`0xC3/0xC4` 等与 timestamp/accel interleaving 相关。
    """),
    ("code", """
    def parse_cyton_packet(packet: bytes) -> dict:
        if len(packet) != 33:
            raise ValueError("Cyton packet should be 33 bytes")
        if packet[0] != 0xA0:
            raise ValueError("Invalid Cyton packet header")
        if (packet[-1] & 0xF0) != 0xC0:
            raise ValueError("Invalid Cyton packet footer")

        eeg = []
        offset = 2
        for _ in range(8):
            eeg.append(int24_be_to_int32(packet[offset : offset + 3]))
            offset += 3

        aux = packet[26:32]
        accel = [int16_be_to_int32(aux[i : i + 2]) for i in (0, 2, 4)]

        return {
            "sample_number": packet[1],
            "packet_type": packet[-1] & 0x0F,
            "eeg_counts": eeg,
            "accel_counts": accel,
        }


    parsed = parse_cyton_packet(bytes(packet))
    parsed
    """),
    ("markdown", """
    ## Cell 4 目标：按官方公式把 count 转换为 microvolts

    官方文档给出的 EEG 缩放公式为 `4.5 Volts / gain / (2^23 - 1)`。默认 gain=24 时约为 0.02235 microvolts/count。
    """),
    ("code", """
    def eeg_counts_to_microvolts(counts, gain: int = 24) -> np.ndarray:
        scale_volts_per_count = 4.5 / gain / ((2**23) - 1)
        return np.asarray(counts, dtype=float) * scale_volts_per_count * 1_000_000


    eeg_uv = eeg_counts_to_microvolts(parsed["eeg_counts"], gain=24)
    pd.DataFrame({"channel": np.arange(1, 9), "counts": parsed["eeg_counts"], "microvolts": eeg_uv})
    """),
    ("markdown", """
    ## Cell 5 目标：演示 Cyton + Daisy 交替包的概念

    官方文档说明 16 通道系统会在 board 与 Daisy ADS1299 数据间交替发送，并涉及平均和上采样。下面只是概念模型，不替代官方固件或 BrainFlow 解析。
    """),
    ("code", """
    samples = pd.DataFrame(
        {
            "sample_number": np.arange(1, 11),
            "source": ["board" if n % 2 == 1 else "daisy" for n in range(1, 11)],
            "value_uv": np.linspace(5, 25, 10),
        }
    )
    samples["board_stream_uv"] = samples["value_uv"].where(samples["source"] == "board")
    samples["daisy_stream_uv"] = samples["value_uv"].where(samples["source"] == "daisy")
    samples[["board_stream_uv", "daisy_stream_uv"]] = samples[["board_stream_uv", "daisy_stream_uv"]].ffill()
    samples
    """),
]


UNIT_04 = [
    ("markdown", """
    # Unit 4：EEG 布线、参考、BIAS 与信号质量控制

    OpenBCI 官方 EEG setup 使用 SRB2 作为头部 EEG 共同参考，BIAS 作为噪声抵消/身体偏置连接，N1P-N8P 作为数据通道。官方示例把参考电极放在耳垂，把 occipital 通道用于观察闭眼 alpha。
    """),
    ("markdown", """
    ## Cell 1 目标：模拟睁眼/闭眼 alpha 任务

    闭眼时 occipital alpha 常在 7.5-12.5 Hz 增强。这里模拟两个通道：Fp2 容易受眼动影响，O1 闭眼 alpha 更强。
    """),
    ("code", """
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    from scipy.signal import welch

    fs = 250
    duration_s = 20
    t = np.arange(fs * duration_s) / fs
    rng = np.random.default_rng(7)

    eyes_closed = (t >= 10).astype(float)
    alpha_envelope = 4 + 18 * eyes_closed

    fp2 = 8 * np.sin(2 * np.pi * 1.2 * t) + rng.normal(0, 8, size=t.size)
    o1 = alpha_envelope * np.sin(2 * np.pi * 10 * t) + rng.normal(0, 5, size=t.size)
    line_noise = 4 * np.sin(2 * np.pi * 60 * t)

    data = pd.DataFrame({"time_s": t, "Fp2_uv": fp2 + line_noise, "O1_uv": o1 + line_noise})
    data.head()
    """),
    ("markdown", """
    ## Cell 2 目标：查看任务段落与时域信号

    时域图能帮助发现电极脱落、饱和、强眼动、强肌电等问题，但 alpha 判断应结合 PSD。
    """),
    ("code", """
    plt.figure(figsize=(12, 4))
    plt.plot(data["time_s"], data["Fp2_uv"], label="Fp2-like channel", lw=0.8)
    plt.plot(data["time_s"], data["O1_uv"] + 80, label="O1-like channel + offset", lw=0.8)
    plt.axvspan(10, 20, color="tab:green", alpha=0.12, label="eyes closed")
    plt.xlabel("Time (s)")
    plt.ylabel("microvolts")
    plt.title("Simulated eyes-open / eyes-closed task")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.show()
    """),
    ("markdown", """
    ## Cell 3 目标：计算基础信号质量指标

    RMS 过大可能提示运动或肌电污染；60 Hz 附近能量过高提示工频噪声；alpha band power 用于观察闭眼任务效果。
    """),
    ("code", """
    def band_power(x, fs, low, high):
        freqs, psd = welch(x, fs=fs, nperseg=fs * 2)
        mask = (freqs >= low) & (freqs <= high)
        return np.trapezoid(psd[mask], freqs[mask])


    rows = []
    for name in ["Fp2_uv", "O1_uv"]:
        x = data[name].to_numpy()
        rows.append(
            {
                "channel": name,
                "rms_uv": np.sqrt(np.mean(x**2)),
                "alpha_power_8_12": band_power(x, fs, 8, 12),
                "line_power_58_62": band_power(x, fs, 58, 62),
                "broad_power_1_45": band_power(x, fs, 1, 45),
            }
        )

    quality = pd.DataFrame(rows)
    quality["line_noise_ratio"] = quality["line_power_58_62"] / quality["broad_power_1_45"]
    quality
    """),
    ("markdown", """
    ## Cell 4 目标：比较睁眼与闭眼 PSD

    如果 O1 闭眼段在 8-12 Hz 有明显峰值，说明 alpha 任务设置和 occipital 通道更符合预期。
    """),
    ("code", """
    def plot_psd_segment(column, start_s, stop_s, label):
        segment = data.loc[(data["time_s"] >= start_s) & (data["time_s"] < stop_s), column]
        freqs, psd = welch(segment, fs=fs, nperseg=fs * 2)
        plt.semilogy(freqs, psd, label=label)

    plt.figure(figsize=(10, 5))
    plot_psd_segment("O1_uv", 0, 10, "O1 eyes open")
    plot_psd_segment("O1_uv", 10, 20, "O1 eyes closed")
    plt.axvspan(8, 12, color="tab:orange", alpha=0.15, label="alpha band")
    plt.xlim(1, 45)
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("PSD")
    plt.title("Alpha increase in the occipital-like channel")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.show()
    """),
    ("markdown", """
    ## Cell 5 目标：形成采集前检查清单

    这个 checklist 可直接用于真实 Cyton 实验前的记录。
    """),
    ("code", """
    checklist = pd.DataFrame(
        [
            ("Dongle", "GPIO 6, not RESET", False),
            ("Cyton power", "PC mode, battery powered", False),
            ("Reference", "SRB2 connected to ear reference", False),
            ("BIAS", "bottom BIAS connected to body/ear", False),
            ("Unused channels", "powered down in GUI or configured off", False),
            ("Smoke test", "OpenBCI GUI streams stable data before Python", False),
        ],
        columns=["item", "expected_state", "done"],
    )
    checklist
    """),
]


UNIT_05 = [
    ("markdown", """
    # Unit 5：滤波、频谱、频带能量与基础分析

    EEG 分析必须先明确任务目标。Alpha 观察常用 1-45 Hz 预处理和 50/60 Hz notch；ERP/P300 等时域任务不能机械套用同一模板。
    """),
    ("markdown", """
    ## Cell 1 目标：生成含 DC 漂移和工频噪声的 EEG 样例
    """),
    ("code", """
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    from scipy.signal import butter, filtfilt, iirnotch, welch

    fs = 250
    duration_s = 30
    t = np.arange(fs * duration_s) / fs
    rng = np.random.default_rng(123)

    eeg_uv = (
        25 * np.sin(2 * np.pi * 0.25 * t)      # slow drift
        + 18 * np.sin(2 * np.pi * 10 * t)      # alpha
        + 8 * np.sin(2 * np.pi * 22 * t)       # beta
        + 7 * np.sin(2 * np.pi * 60 * t)       # line noise
        + rng.normal(0, 5, size=t.size)
    )
    """),
    ("markdown", """
    ## Cell 2 目标：定义可复用滤波函数

    `filtfilt` 执行零相位前后向滤波，适合离线分析。实时系统不能直接使用未来数据，需要改成因果滤波或短窗口策略。
    """),
    ("code", """
    def butter_bandpass_filter(x, fs, low=1.0, high=45.0, order=4):
        nyquist = fs / 2
        b, a = butter(order, [low / nyquist, high / nyquist], btype="bandpass")
        return filtfilt(b, a, x)


    def notch_filter(x, fs, freq=60.0, quality=30.0):
        b, a = iirnotch(w0=freq, Q=quality, fs=fs)
        return filtfilt(b, a, x)


    filtered = butter_bandpass_filter(eeg_uv, fs, low=1, high=45)
    filtered = notch_filter(filtered, fs, freq=60)
    """),
    ("markdown", """
    ## Cell 3 目标：比较滤波前后的时域信号
    """),
    ("code", """
    plt.figure(figsize=(12, 4))
    n = fs * 5
    plt.plot(t[:n], eeg_uv[:n], label="raw", alpha=0.65)
    plt.plot(t[:n], filtered[:n], label="filtered", lw=1.2)
    plt.xlabel("Time (s)")
    plt.ylabel("microvolts")
    plt.title("Raw vs filtered signal")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.show()
    """),
    ("markdown", """
    ## Cell 4 目标：计算 Welch PSD 和频带能量

    频带边界是教学默认值，实际研究应写入实验方案，并与文献或任务目标对齐。
    """),
    ("code", """
    bands = {
        "delta": (1, 4),
        "theta": (4, 8),
        "alpha": (8, 12),
        "beta": (13, 30),
        "gamma_low": (30, 45),
    }


    def compute_psd(x, fs):
        return welch(x, fs=fs, nperseg=fs * 2, noverlap=fs)


    def compute_bandpowers(x, fs, bands):
        freqs, psd = compute_psd(x, fs)
        result = {}
        for name, (low, high) in bands.items():
            mask = (freqs >= low) & (freqs <= high)
            result[name] = np.trapezoid(psd[mask], freqs[mask])
        return pd.Series(result)


    features = pd.DataFrame(
        {
            "raw": compute_bandpowers(eeg_uv, fs, bands),
            "filtered": compute_bandpowers(filtered, fs, bands),
        }
    )
    features.loc["alpha_ratio"] = features.loc["alpha"] / features.loc[["theta", "beta"]].sum()
    features
    """),
    ("markdown", """
    ## Cell 5 目标：绘制滤波前后 PSD
    """),
    ("code", """
    freqs_raw, psd_raw = compute_psd(eeg_uv, fs)
    freqs_filt, psd_filt = compute_psd(filtered, fs)

    plt.figure(figsize=(10, 5))
    plt.semilogy(freqs_raw, psd_raw, label="raw")
    plt.semilogy(freqs_filt, psd_filt, label="filtered")
    plt.axvspan(8, 12, color="tab:orange", alpha=0.15, label="alpha")
    plt.xlim(0.5, 80)
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("PSD")
    plt.title("Power spectral density")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.show()
    """),
]


UNIT_06 = [
    ("markdown", """
    # Unit 6：实时流、事件标记、LSL 与小型 BCI 原型

    OpenBCI GUI Networking widget 可把 Time Series、FFT、Band Power 等通过 Serial、UDP、OSC、LSL 输出。BrainFlow 也支持 marker channel。本单元用 rolling window 实现一个最小 alpha feedback 原型。
    """),
    ("markdown", """
    ## Cell 1 目标：建立滚动窗口和在线特征函数
    """),
    ("code", """
    import time
    from collections import deque

    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    from scipy.signal import welch

    fs = 250
    window_s = 2
    window = deque(maxlen=fs * window_s)


    def alpha_ratio(x, fs):
        freqs, psd = welch(np.asarray(x), fs=fs, nperseg=min(len(x), fs * 2))
        alpha = np.trapezoid(psd[(freqs >= 8) & (freqs <= 12)], freqs[(freqs >= 8) & (freqs <= 12)])
        theta_beta = np.trapezoid(psd[(freqs >= 4) & (freqs <= 30)], freqs[(freqs >= 4) & (freqs <= 30)])
        return float(alpha / theta_beta) if theta_beta > 0 else 0.0
    """),
    ("markdown", """
    ## Cell 2 目标：模拟实时数据并执行阈值反馈

    前 10 秒模拟睁眼，后 10 秒模拟闭眼 alpha 增强。阈值分类器只用于系统集成教学，不代表严谨模型。
    """),
    ("code", """
    rng = np.random.default_rng(2026)
    duration_s = 20
    threshold = 0.45
    records = []

    for sample_idx in range(fs * duration_s):
        now_s = sample_idx / fs
        alpha_amp = 5 if now_s < 10 else 22
        sample = alpha_amp * np.sin(2 * np.pi * 10 * now_s) + rng.normal(0, 6)
        window.append(sample)

        if len(window) == window.maxlen and sample_idx % fs == 0:
            ratio = alpha_ratio(window, fs)
            state = "alpha_high" if ratio >= threshold else "alpha_low"
            records.append({"time_s": now_s, "alpha_ratio": ratio, "state": state})

    feedback = pd.DataFrame(records)
    feedback.head(), feedback.tail()
    """),
    ("markdown", """
    ## Cell 3 目标：可视化实时特征轨迹
    """),
    ("code", """
    plt.figure(figsize=(10, 4))
    plt.plot(feedback["time_s"], feedback["alpha_ratio"], marker="o")
    plt.axhline(threshold, color="tab:red", ls="--", label="threshold")
    plt.axvspan(10, 20, color="tab:green", alpha=0.12, label="simulated eyes closed")
    plt.xlabel("Time (s)")
    plt.ylabel("Alpha ratio")
    plt.title("Rolling alpha feedback feature")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.show()
    """),
    ("markdown", """
    ## Cell 4 目标：演示 BrainFlow marker 的数据结构意义

    真实采集中 marker 可用于记录刺激开始、按键、任务状态切换等事件。事件分析时，要把 marker 与 timestamp 对齐。
    """),
    ("code", """
    markers = pd.DataFrame(
        [
            {"timestamp_s": 0.0, "marker": 1, "meaning": "eyes open starts"},
            {"timestamp_s": 10.0, "marker": 2, "meaning": "eyes closed starts"},
            {"timestamp_s": 20.0, "marker": 99, "meaning": "run ends"},
        ]
    )
    markers
    """),
    ("markdown", """
    ## Cell 5 目标：可选创建 LSL 特征流

    如果 `pylsl` 在你的系统上缺少底层 LSL shared library，本 cell 会给出提示并跳过。真实实验中建议用 LabRecorder 或接收端程序验证流名和时间戳。
    """),
    ("code", """
    ENABLE_LSL = False

    if ENABLE_LSL:
        try:
            from pylsl import StreamInfo, StreamOutlet

            info = StreamInfo("OpenBCI_Cyton_AlphaRatio_Demo", "Markers", 1, 1, "float32", "cyton-alpha-demo")
            outlet = StreamOutlet(info)
            for _, row in feedback.iterrows():
                # push_sample 的时间戳可显式传入；此处用 pylsl 默认本地时钟。
                outlet.push_sample([row["alpha_ratio"]])
            print("LSL stream pushed.")
        except Exception as exc:
            print("LSL demo skipped:", exc)
    else:
        print("Set ENABLE_LSL = True to publish alpha_ratio as an LSL stream.")
    """),
]


def main():
    (ROOT / "OPENBCI_CYTON_LEARNING_PLAN.md").write_text(dedent(README).strip() + "\n", encoding="utf-8")
    (ROOT / "requirements.txt").write_text(REQUIREMENTS.lstrip(), encoding="utf-8")
    write_notebook("unit_01_orientation_environment.ipynb", UNIT_01)
    write_notebook("unit_02_cyton_acquisition_brainflow.ipynb", UNIT_02)
    write_notebook("unit_03_data_format_scaling.ipynb", UNIT_03)
    write_notebook("unit_04_eeg_setup_signal_quality.ipynb", UNIT_04)
    write_notebook("unit_05_filtering_features.ipynb", UNIT_05)
    write_notebook("unit_06_realtime_markers_lsl_bci.ipynb", UNIT_06)
    print("Generated OpenBCI Cyton learning plan and notebooks.")


if __name__ == "__main__":
    main()
