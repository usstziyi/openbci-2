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
