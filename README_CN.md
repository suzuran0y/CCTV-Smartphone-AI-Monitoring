<a id="top"></a>

# Sentinel 实时监控系统

[![GitHub stars](https://img.shields.io/github/stars/suzuran0y/CCTV-Smartphone-AI-Monitoring?style=social)](#stars)
[![GitHub forks](https://img.shields.io/github/forks/suzuran0y/CCTV-Smartphone-AI-Monitoring?style=social)](#stars)
[![Version](https://img.shields.io/badge/version-v1.1.9-black)](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/issues/2)
[![Python](https://img.shields.io/badge/python-3.9%2B-yellow)](https://www.python.org/)
[![Windows 10/11](https://img.shields.io/badge/Windows-10%2F11-0078D4)](#windows-install)
[![Ubuntu 24.04](https://img.shields.io/badge/Ubuntu-24.04-E95420)](#linux-compose)
[![Android](https://img.shields.io/badge/Android-8.0%2B-green)](CamFlow_UserGuide_CN.md)
<br>
[🇺🇸 English](README.md) | [🇨🇳 中文](README_CN.md)

本项目已被 [科技爱好者周刊](#CR)、[科技补全](#CR)及 [Open Source](#CR)收录。感谢他们的认可与支持。

🚀 最新更新 · [v1.1.9 — 2027-01-01](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/issues/2)

Sentinel 是一个运行于局域网环境中的分布式实时视觉系统框架。

<p align="center">
  <img src="assets/desktop-hero.svg" alt="Sentinel 实际运行界面，展示实时摄像头画面和 AI 监控结果" width="92%">
</p>

<p align="center">
  <em>图 1 – Sentinel 运行展示</em>
</p>

♻️ 支持将闲置安卓设备转化为网络摄像头节点，实现：

- 局域网图像采集与上传；
- PC 端实时视频展示；
- AI 监控分析。

系统采用“移动端采集 + PC 端处理 + 浏览器控制”的分层架构设计，支持实时图像预览、本地视频录制与结构化事件分析，并可扩展接入多模态 AI 模型。

- 系统前端由 PC 端 Dashboard + CamFlow 安卓客户端组成。  

本项目既可作为轻量级本地监控系统使用，亦可作为视觉数据采集与智能分析的工程原型平台。

> 首次使用前强烈建议按顺序阅读章节，点击可跳转：  
> ① [项目概览](#sec1) → ② [项目部署](#sec3) → ③ [运行项目](#sec4) → ④ [Dashboard 指南](#sec43)

---

## 目录

- [1. 项目概览](#sec1)
  - [1.1. 核心能力](#sec11)
  - [1.2. 系统架构](#sec12)
  - [1.3. 现实应用](#sec13)

- [2. 实现功能](#sec2)
  - [2.1. 实时视频预览](#sec21)
  - [2.2. 系统参数自定义](#sec22)
  - [2.3. AI 触发式监控与可控认知输出](#sec23)
  - [2.4. 移动端摄像采集应用（CamFlow）](#sec24)

- [3. 项目部署](#sec3)
  - [3.1. 环境要求](#sec31)
  - [3.2. 获取项目源码](#sec32)
  - [3.3. PC 端部署](#sec33)
  - [3.4. Android 端部署](#sec34)

- [4. 运行项目](#sec4)
  - [4.1. 启动 PC 端](#sec41)
  - [4.2. 启动 CamFlow](#sec42)
  - [4.3. Dashboard 指南](#sec43)
  - [4.4. AI 监控功能](#sec44)
  - [4.5. Dashboard AI 模块指南](#sec45)
  - [4.6. 第三方模型调用](#sec46)

- [5. 版本信息与项目说明](#sec5)
  - [5.1. 系统版本信息](#sec51)
  - [5.2. 数据存放位置](#sec52)
  - [5.3. 版本进展](#sec53)
  - [5.4. 使用与授权说明](#sec54)

---

<a id="sec1"></a>

## 1. 项目概览 [⌃](#top)

Sentinel 是一个基于局域网运行的实时监控系统，亦可以作为一件数据采集、分析工具，由以下两部分组成：

- **CamFlow（Android 客户端）**：采集手机摄像头画面，并以 JPEG 单帧形式上传至服务器。
- **PC 端 Dashboard（Flask + Web UI）**：接收图像帧，提供实时预览、视频录制、截图保存、日志查看，以及可选的 AI 触发式监测功能。

系统支持本地局域网环境运行，不依赖云端服务。但为了运行多模态模型，推荐需要接入线上模型推理。

---

<a id="sec11"></a>

### 1.1. 核心能力 [⌃](#top)

Sentinel 的设计目标不是提供单一监控功能，而是构建一个可扩展的“移动端采集 + PC 端处理 + 浏览器控制”实时视觉系统框架。其核心能力包括：

<table>
<tr>
<td width="50%">

- **自研 Android 摄像客户端（CamFlow）**  
  可使用普通手机即可作为实时摄像终端，无需购买专用 IP Camera 或额外硬件设备。

- **浏览器实时 MJPEG 视频预览**  
  基于 HTTP 流式输出，无需插件即可在浏览器中实时查看画面。

- **标准化图像帧上传接口（HTTP POST）**  
  Android 客户端以 JPEG 单帧形式持续上传，接口清晰、可扩展。

- **分段式本地视频录制（MP4 / AVI）与实时截图**
  支持按时间分段写入视频、图像文件，适用于长期运行与存档管理。

  </td>
<td width="50%">

- **分层触发式视觉处理机制**  
  采用“传统 CV 算法 → 模型推理”的两阶段架构，升实时性并降低计算与推理成本。

- **结构化多模态视觉认知能力**  
  在触发条件后调用视觉模型进行语义分析，输出结构化结果，支持风险分级与事件管理。

- **扫码与手动配对**
  扫描 Dashboard 上的二维码，或手动输入 PC 地址和一次性配对码。[配对](#camera-pairing)前可点击 **Check connection** 确认手机能否连接电脑。

- **结构化日志与配置管理系统**  
  本地生成运行日志与 AI 事件记录，支持可追溯与数据分析。

</td>
</tr>
</table>

---

<a id="sec12"></a>

### 1.2. 系统架构 [⌃](#top)

系统由三层结构组成：

1. 数据采集层（Android App）
2. 服务处理层（PC Server）
3. 展示与控制层（Browser Dashboard）

---

```
┌────────────────────────────────────────────┐
│            Android 客户端 (CamFlow)         
│                                            
│  摄像头采集 → JPEG 单帧 → HTTP POST /upload 
└────────────────────────────────────────────┘
                      │
                      ▼
┌────────────────────────────────────────────┐
│              PC 端 Flask Server            
│                                            
│  ① FrameBuffer（最新帧缓存）              
│       ├── 提供 MJPEG 流 (/stream)          
│       ├── 提供 Snapshot                    
│       └── 提供 Recorder 读取               
│                                            
│  ② Recorder 录制模块                     
│       └── 按 FPS 写入分段视频文件           
│                                            
│  ③ AI Monitor（可开启模块）                
│       ├── Motion Trigger（传统 CV 算法检测） 
│       ├── Vision Model Interface（可插拔） 
│       └── 事件记录/实时反馈（本地/网页读取）        
│                                           
│  ④ Config & Log 管理                     
│       ├── config.json                      
│       └── server.log                       
└────────────────────────────────────────────┘
                      │
                      ▼
┌────────────────────────────────────────────┐
│            浏览器 Dashboard                
│                                            
│  实时预览 | 录制控制 | 参数配置 | 日志查看 
└────────────────────────────────────────────┘
```

---

- 架构设计

  - 所有图像数据仅在局域网内流动；
  - FrameBuffer 作为核心共享数据结构，避免重复解码；
  - 录制与 AI 分析均从 FrameBuffer 读取，互不影响；
  - AI 模块采用“接口式设计”，可灵活接入不同视觉模型；
  - Dashboard 仅作为控制与展示层，不参与图像处理。

---

<a id="sec13"></a>

### 1.3. 现实应用 [⌃](#top)

Sentinel 不仅是一个实时监控工具，更是一个可扩展的视觉数据采集与分析平台。其局域网本地化运行特性，使其在以下场景中具备实际价值：

<table>
<tr>
<td width="50%">

#### 本地隐私型监控方案

- 数据完全存储于局域网 PC 端  
- 不依赖云存储或第三方平台  
- 无需额外存储卡与订阅费用  
- 适用于家庭、实验室、工作室等私有环境  

#### AI 行为分析实验平台

- 支持多模态视觉模型接入  
- 可通过 Prompt 控制输出结构  
- 输出人数、行为、风险等级与置信度  
- 适用于行为识别与风险分析研究  

</td>

<td width="50%">

#### 数据采集与分析原型系统

- 自动生成结构化 JSON 事件记录  
- 本地视频与日志可追溯  
- 便于后续统计分析与模型优化  
- 可作为小型视觉数据采集原型  

#### 分布式视觉系统架构示例

- Android 端采集 + PC 端处理  
- 状态机驱动的触发式 AI 分析  
- FrameBuffer 解耦式设计  
- 可用于教学与系统架构演示  

</td>
</tr>
</table>

---

<a id="sec2"></a>

## 2. 实现功能 [⌃](#top)

<a id="sec21"></a>

### 2.1. 实时视频预览 [⌃](#top)


Sentinel 提供基于浏览器的实时视频预览能力。Android 设备采集的摄像头画面以 JPEG 单帧形式持续上传至服务器，服务器通过 MJPEG 流方式向浏览器推送实时画面。

该机制具备以下特点：

<table>
<tr>
<td width="55%">

- **基于 MJPEG 流实现** 浏览器无需插件即可实时解析并刷新画面。

- **无需额外客户端软件** 使用者仅需通过浏览器访问 Dashboard 地址，即可查看实时视频。

- **局域网低延迟传输** 在同一 WiFi 网络环境下，端到端延迟通常在毫秒级别。

- **解耦式架构设计** 实时预览从 FrameBuffer 读取最新帧，与录制或 AI 分析模块互不干扰。

- **支持动态参数调整** 可通过配置修改流帧率与 JPEG 压缩质量，以适配不同设备性能与网络环境。

- **完全本地化存储与数据掌控**  与依赖 SD 卡或云存储的传统监控方案不同，Sentinel 将视频数据直接保存在局域网内的 PC 端。本地落盘避免了云服务费用与第三方数据风险，同时也更便于后续进行数据分析、模型训练或二次处理。

</td>
<td width="45%" align="center">

<img src="assets/dashboard_ingest_on.png" width="100%">

<br>
<b>图 2 - Dashboard 实时预览界面（全屏模式）</b>

</td>
</tr>
</table>

---

<a id="sec22"></a>

### 2.2. 系统参数自定义 [⌃](#top)

Sentinel 并非固定行为的“黑盒监控工具”，而是一套高度可调的实时视觉系统。用户可通过 Dashboard 对视频流、录制策略以及 AI 行为进行精细化控制，以适配不同硬件环境与应用场景。

<table>
<tr>
<td width="55%">

系统参数主要分为三类：

#### ① 视频流参数

- Stream FPS（实时预览帧率、JPEG Quality（图像压缩质量）、Upload FPS（上传速率）......

使用者可以在画质与网络带宽之间进行平衡，适用于弱网或低性能设备环境。

---

#### ② 录制策略参数

- Record FPS（录制帧率）、Segment Seconds（分段时长）、Codec（视频编码方式）......

设定分段写入与编码视频文件，避免单文件过大，同时便于长期运行与存档管理。

---

#### ③ AI 行为参数

- OBSERVE Interval（检测间隔）、Motion Threshold（运动触发阈值）、Prompt Template / Scene Profile ......

这些参数允许设置页调整“AI 触发灵敏度”与“模型判断逻辑”，实现模型 token 量的优化与不同监控场景的个性化。

</td>
<td width="45%" align="center">

<img src="assets/dashboard_recording.png" width="100%">

<br>
<b>图 3 - Dashboard 参数控制界面（展开信息）</b>

</td>
</tr>
</table>

---

<a id="sec23"></a>

### 2.3. AI 触发式监控与可控认知输出 [⌃](#top)

在多模态视觉模型的支持下，Sentinel 不仅能够“看到画面”，更能够对场景进行结构化理解与风险判断。系统采用“运动触发 + 模型分析”的分层机制：

- 用“传统视觉算法 + 大模型推理”进行分层处理，减少 token 消耗与 API 成本；
- 当触发条件满足时，系统调用模型进入 OBSERVE 状态；
- 调用视觉模型进行语义分析并输出结构化 JSON 结果；
- 记录观测结果并实时展示于 Dashboard。

<table>
<tr>
<td width="55%">

AI 模块具备以下能力：

#### ① 结构化语义输出

当前设定下模型分析均输出统一结构：是否存在人员（has_person）、风险等级（risk_level）、置信度（confidence）、场景摘要（summary）......

结构化输出便于后续规则引擎处理或数据统计分析。

---

#### ② 事件级状态管理

系统可记录完整的设定事件周期：
SLEEP → OBSERVE 状态机、触发/持续时间统计、AI 调用健康监测......

这使系统在能够判断事件是否发生的基础上，还能便利管理判断的标准。

---

#### ③ 模型规则灵活可变

使用者通过修改多种提示参数：Prompt Template（角色设定）、Scene Profile（长期场景上下文）、Session Focus（短期任务关注）、Extra Rules（补充规范）使模型行为可编程、可引导。

</td>
<td width="45%" align="center">

<img src="assets\ai_monitoring_record.png" width="100%">

<br>
<b>图 4 - 启用 AI 状态</b>

</td>
</tr>
</table>

---

<a id="sec24"></a>

### 2.4. 移动端摄像采集应用（CamFlow） [⌃](#top)

Sentinel 并不依赖专用监控摄像头，而是配套提供自研 Android 客户端 **CamFlow**，用于完成图像采集与数据上传。

CamFlow 通过局域网直接连接 Sentinel。手机控制拍摄，PC 负责预览、录像、截图与 AI 分析。

<table>
<tr>
<td width="55%">

#### ① 配对手机

- 打开管理员面板，点击 **Add CamFlow**。
- 扫描二维码或填写 PC 地址和一次性配对码。确认地址和设备名，点击 **Pair with PC**。

#### ② 调整拍摄画面

- 在 PC 点击 **Enable Ingest**。手机点击 **Switch camera** 选择前置或后置摄像头，再点击 **Start camera** 开始采集。
- **Hide preview** 只隐藏手机上的预览，PC 继续接收画面。
- 选择[采集档位](CamFlow_UserGuide_CN.md#resolution-preference)，也可以分别调整三项图像参数。

#### ③ 在 PC 上查看状态

- 开启[后台运行](CamFlow_UserGuide_CN.md#background-mode)后可以切换应用或息屏，在通知栏或 CamFlow 内停止采集。
- 展开[管理员面板](#device-status)，查看手机电量、屏幕状态和最近收帧时间。

</td>

<td width="45%" align="center">

<img src="assets/camflow-live.png" width="65%" alt="CamFlow 采集页的镜头控制与后台运行开关">

<br>
<b>图 5 - CamFlow 应用界面</b>

</td>
</tr>
</table>

> 📘 详细功能说明与使用方法请参阅 **[CamFlow 使用说明](CamFlow_UserGuide_CN.md)**。

---

### 贡献 🤝

项目仍在持续完善中，欢迎提交 Issue 或 PR！

如果你有新的想法、改进建议或发现了问题，欢迎随时参与。  
哪怕是很小的改动也很有价值，欢迎一起完善这个项目。

---

<a id="sec3"></a>

## 3. 项目部署 [⌃](#top)

| 设备 | 下载 | 首次使用 |
|---|---|---|
| Windows x64 电脑 | [Sentinel v1.1.9 目录包](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Windows-x64.zip) | 完整解压，打开 `Sentinel.exe`，点击 [Start Sentinel](#desktop-start)。 |
| Linux 主机（可选） | [Sentinel v1.1.9 部署包](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Linux-x64.zip) | 解压后使用 [Docker Compose](#linux-compose) 构建，通过浏览器访问。 |
| Android 手机 | [CamFlow v1.2.0 安装包](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/camflow-v1.2.0/CamFlow-v1.2.0.apk) | [安装 CamFlow](#sec34) 并[与电脑配对](#camera-pairing)。 |

使用 Windows 目录包和 Android 安装包无需 Linux 或 Docker。仅在从源码运行时需要[获取项目源码](#sec32)。

### 项目结构 📂

```
Sentinel/
│
├── server.py                     # 程序入口（启动 Flask、初始化运行环境、启动各线程）
├── README.md                     # 项目说明文档
├── CamFlow_UserGuide.md          # 安卓端使用说明
├── requirements.txt              # 安装依赖
├── Dockerfile                    # Linux 服务镜像
├── compose.yaml                  # 端口、数据目录与停服策略
├── .env.example                  # 主机部署配置示例
├── deploy/                       # 容器依赖与管理员令牌命令
├── version.properties            # PC 端、Android 端和文档共用的版本信息
├── Sentinel.cmd                  # 首次配置与图形启动器生成
├── Sentinel.exe                  # 本机生成的图形启动器（Git 忽略）
├── sentinel_desktop.py           # 桌面窗口与服务启停
├── .gitignore                    # 忽略项
├── LICENSE                       # MIT License
│
├── app/                          # 主应用包
│   │
│   ├── __init__.py               # 包初始化
│   │
│   ├── ai/                       # AI 相关模块（可选启用）
│   │   ├── ai_ark.py             # 视觉模型接口实现（可替换）
│   │   ├── ai_monitor_worker.py  # AI 监测线程（SLEEP/OBSERVE 状态机）
│   │   ├── ai_store.py           # AI 事件写入与持久化
│   │   ├── motion_trigger.py     # 低成本运动检测模块
│   │   └── __init__.py
│   │
│   ├── config/                   # 配置管理模块
│   │   ├── config.json           # Dashboard 保存后自动生成
│   │   ├── config_store.py       # 配置校验与读写逻辑
│   │   └── __init__.py
│   │
│   ├── core/                     # 系统核心运行模块
│   │   ├── auth.py               # 管理会话与设备配对
│   │   ├── camflow.py            # 配对二维码、手机状态与帧序校验
│   │   ├── frame_buffer.py       # 最新帧缓存（系统数据共享中心）
│   │   ├── logger.py             # 日志初始化
│   │   ├── runtime.py            # 全局运行状态管理
│   │   ├── upload_stats.py       # 上传统计信息
│   │   └── __init__.py
│   │
│   ├── net/                      # 网络相关模块
│   │   ├── lan.py                # 桌面端、Dashboard 和配对二维码使用的局域网地址
│   │   ├── net_discovery.py      # 保留的局域网实验模块（默认流程不启用）
│   │   └── __init__.py
│   │
│   ├── recorder/                 # 视频录制模块
│   │   ├── storage.py            # 已登记录像保留与磁盘保护
│   │   ├── recorder.py           # 视频写入逻辑
│   │   ├── recorder_worker.py    # 录制线程控制
│   │   └── __init__.py
│   │
│   └── web/                      # Web 界面与接口层
│       ├── webapp.py             # Flask 路由与 API
│       ├── upload_diagnostics.py # 上传计时与请求关联
│       ├── __init__.py
│       │
│       ├── static/               # 前端静态资源
│       │   ├── access.js          # 登录、权限状态与摄像头配对
│       │   ├── dashboard.js
│       │   └── style.css
│       │
│       └── templates/            # HTML 模板
│           └── dashboard.html
│
├── PhoneCamSender/               # Android 客户端源码（Android Studio 项目）
│   ├── app/                      # Android 应用模块
│   ├── gradle/                   # Gradle 配置
│   ├── build.gradle.kts
│   ├── settings.gradle.kts
│   ├── ...
│   ├── CamFlow-v1.1.2.apk        # 上一版 Android 客户端
│   └── CamFlow-v1.2.0.apk        # 当前 Android 安装包
│
├── assets/                       # README 展示图片
│   ├── camflow-live.png          # 手机采集页
│   ├── camflow-pair.png
│   ├── camflow-settings.png
│   ├── camflow-dark.png
│   ├── app_main_page.jpg
│   ├── app_setting_page.jpg
│   └── app_failed_hint.jpg
│
├── log/                          # 运行日志目录（首次运行为空）
│   ├── server.log                # 系统运行日志
│   └── ai_events.jsonl           # AI 事件记录
│
└── recordings/                   # 视频与截图输出目录（首次运行为空）
    ├── snapshots/
    └── videos/
```

---

<a id="sec31"></a>

### 3.1. 环境要求 [⌃](#top)

| 组件 | 环境要求 |
|---|---|
| [Windows 桌面端](#windows-install) | Windows 10 或 11 x64，安装 Microsoft Edge WebView2 Runtime。目录包自带 Python，从源码启动需安装 Python 3.12。 |
| 命令行服务端 | Windows、macOS 或 Linux，安装 Python 3.9 及以上版本。 |
| [Linux 主机](#linux-compose)（可选） | Ubuntu 24.04 x86_64，Docker Engine 和 Compose 插件。主机无需另装 Python。 |
| CamFlow | Android 8.0 及以上版本，允许使用摄像头。手机与 PC 接入同一可信局域网。 |

---

<a id="sec32"></a>

### 3.2. 获取项目源码 [⌃](#top)

在终端中运行以下命令。

```bash
git clone https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring.git
cd CCTV-Smartphone-AI-Monitoring
```

---

<a id="sec33"></a>

### 3.3. PC 端部署 [⌃](#top)

Windows 桌面端见 [3.3.3](#windows-install)，可选的 Linux 主机部署见 [3.3.4](#linux-compose)。3.3.1 和 3.3.2 适用于命令行服务端。

#### 3.3.1. 创建虚拟环境（推荐）
> Windows 系统
```bash
python -m venv venv            # 创建环境
venv\Scripts\activate          # 激活环境
```
> macOS / Linux 系统
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3.3.2. 安装依赖

```bash
pip install -r requirements.txt
```

依赖库内容为：

```
flask>=2.2                     # Web 服务
numpy>=1.23                    # 图像数据处理
opencv-python>=4.8             # 图像解码与视频写入
volcengine-python-sdk[ark]     # AI 模块依赖
```

<a id="windows-install"></a>

#### 3.3.3. Windows 桌面端

**Windows x64 目录包**　将 [Sentinel v1.1.9](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Windows-x64.zip) 完整解压到新目录，保持 `Sentinel.exe` 和 `_internal` 在同一文件夹内。双击 EXE 即可[启动服务](#desktop-start)。升级前先关闭旧版，再按[数据目录说明](#sec52)保留设置与配对。

**从源码启动**　安装 Python 3.12 后双击项目根目录的 [Sentinel.cmd](Sentinel.cmd)。按首次提示准备 `.venv` 并安装桌面依赖。配置成功后会在根目录生成带摄像头图标的 **Sentinel.exe**，以后双击该 EXE 即可打开 Sentinel，无需命令行窗口。依赖缺失时，启动器会提示重新运行 Sentinel.cmd。

**桌面快捷方式**　右键 **Sentinel.exe**，选择 **发送到 → 桌面快捷方式**。Windows 11 必要时先点 **显示更多选项**。源码版启动器需与 `.venv` 和源码一同保留。移动目录后，请重新创建快捷方式。

若启动时提示缺少运行环境，安装 [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) 后重新打开 Sentinel。

<details>
<summary>从源码构建 Windows x64 目录包（可选）</summary>

在项目根目录使用独立的 Windows x64 Python 3.12 环境运行以下 PowerShell 命令。

```powershell
python -m venv .local-validation\desktop-build-env
$buildPython = ".\.local-validation\desktop-build-env\Scripts\python.exe"
& $buildPython -m pip install -r requirements-desktop-build.txt
.\build_desktop.ps1 -Python $buildPython
```

构建完成后，在新生成的 `.local-validation\desktop-build-*\dist\Sentinel\` 目录中打开 `Sentinel.exe`。移动程序时请保留整个文件夹。

</details>

---

<a id="linux-compose"></a>

#### 3.3.4. Linux 主机（Docker Compose，可选）

如需在电脑关机后继续接收手机画面，可在常开的 Linux 主机上部署 Sentinel，通过同一局域网内的浏览器管理。此方式适用于 Ubuntu 24.04 x86_64 单实例，需要 [Docker Engine 和 Compose 插件](https://docs.docker.com/engine/install/ubuntu/)。目前不涵盖 ARM、厂商 NAS 或公网部署。

完整解压 [Sentinel v1.1.9 部署包](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Linux-x64.zip)，保留隐藏文件，也可使用[项目源码](#sec32)。进入含 `compose.yaml` 的目录，以有 Docker 权限的普通账户执行以下首次配置。首次构建需要联网。

```bash
docker compose version
ip -4 addr
id -u
id -g
cp -n .env.example .env
mkdir -m 700 sentinel-data
```

编辑 `.env`，按实际网络和账户替换下表中的示例值。

| 配置项 | 示例 | 如何填写 |
| --- | --- | --- |
| `SENTINEL_LAN_IP` | `192.168.1.20` | 手机能访问的主机网卡 IPv4，必填。使用 10.x、172.16–31.x 或 192.168.x 私网地址，避开 Docker 网桥和 VPN。 |
| `SENTINEL_PORT` | `8888` | 主机上空闲的 TCP 端口，默认为 `8000`。容器内仍监听 `8000`。 |
| `SENTINEL_UID`、`SENTINEL_GID` | `1000`、`1000` | 分别填写 `id -u`、`id -g` 的结果，账户需能读写 `sentinel-data`。 |
| `TZ` | `Asia/Shanghai` | 用于日志时间和媒体文件名。媒体日期筛选按浏览器当地时间计算。 |

```bash
docker compose up -d --build
docker compose ps
docker compose exec sentinel python admin.py
```

镜像从当前源码构建。最后一条命令在运行中的容器内首次生成管理员令牌，仅在当前终端显示一次。请妥善保存，常规容器日志中没有该令牌。已有管理员时无需重复领取。遗失时在主机执行 `docker compose exec sentinel python admin.py --reset`，原令牌、管理员会话和未使用的配对码失效，已配对手机保留。

按示例打开 [Dashboard](#linux-start) 并配对。只在可信局域网内使用，限制主机和路由器的访问范围，不要把 HTTP 端口转发到公网。感谢 [@COCONUTwwater 在 PR #1 中提出的容器部署方案](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/pull/1)。

---

<a id="sec34"></a>

### 3.4. Android 端部署 [⌃](#top)

**兼容性**　[CamFlow v1.2.0](PhoneCamSender/CamFlow-v1.2.0.apk) 可搭配 Windows 和 Linux 上的 Sentinel v1.1.9 使用。已安装 v1.2.0 的手机无需更新。覆盖安装可保留原有配对和采集偏好。CamFlow v1.1.2 仍可上传图像，无法上报手机状态。更早的匿名上传版本无法接入。

Android 端应用 CamFlow 负责了项目的摄像功能与图像上传。应用源码位于项目库路径：

```
PhoneCamSender/
```

已编译 APK 文件路径：

```
PhoneCamSender/CamFlow-v1.2.0.apk
```

#### 3.4.1. 使用 APK 快速安装（推荐）

1. 在手机上下载 [CamFlow v1.2.0 APK](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/camflow-v1.2.0/CamFlow-v1.2.0.apk)，也可以从 `PhoneCamSender/` 传到手机。
2. 打开 APK，按系统提示允许从可信来源安装。已安装 CamFlow 时选择更新。
3. 启动 CamFlow，按[配对步骤](CamFlow_UserGuide_CN.md#camera-pairing)操作。如果手机显示 **Ready**，请先核对已保存的 PC 地址再开始采集。

#### 3.4.2. Android Studio 编译安装（可选）

对于想调试功能的开发者，可以从源码构建：

1. 使用 Android Studio；

2. 打开项目 Sentinel/PhoneCamSender；

3. 连接 Android 设备；

4. 等待 Gradle 同步完成后运行项目。

> 📘 Android 端详细功能说明与使用方法请参阅 **[CamFlow 使用说明](CamFlow_UserGuide_CN.md)**。

---

<a id="sec4"></a>

## 4. 运行项目 [⌃](#top)

> 先在 PC 端启动 Sentinel，配对 CamFlow，在 Dashboard 打开 **Ingest**，再点击手机上的 **Start camera**。每次启动时，接收和录像默认关闭。

---

<a id="sec41"></a>

### 4.1. 启动 PC 端（Server + Dashboard） [⌃](#top)

<a id="desktop-start"></a>

#### 4.1.1. Windows 桌面端

1. 打开解压目录中的 **Sentinel.exe** 或其桌面快捷方式。从源码运行时，首次使用请先[配置启动器](#windows-install)。点击 **Start Sentinel** 启动服务。
2. 首次使用时点击 **Show token**，保存令牌后在 Dashboard 顶部的权限面板中输入。点击 **I saved the token** 可收起令牌提示区。
3. 按[摄像头配对步骤](#camera-pairing)操作，打开 **Ingest**，再在手机上点击 **Start camera**。
4. 点击 **Stop Sentinel** 可结束当前录像并停止服务。最小化时服务继续运行。运行中关闭窗口时，程序会询问是否停止服务并退出。

#### 4.1.2. 命令行与浏览器

在项目根目录运行：

```bash
python server.py
```

在 PC 浏览器中打开终端显示的 **Dashboard** 地址。首次启动时，终端也会显示管理员令牌。同一局域网内的其他设备可用浏览器打开 **LAN Web** 地址，手机 CamFlow 应填写标为 **CamFlow** 的地址。

---

<a id="linux-start"></a>

#### 4.1.3. Linux 主机的访问与启停

1. 完成[首次配置](#linux-compose)后，用浏览器打开 `http://192.168.1.20:8888/`，替换为自己的主机 IP 和发布端口。在顶部权限面板登录，选择 **Add CamFlow**。
2. 扫码或手填页面顶部同一个地址 `192.168.1.20:8888` 和配对码。保持主机地址稳定。地址或端口改变后，用 `docker compose up -d` 重新应用配置，再在手机 **Settings → Pair with another PC** 中重新配对。
3. 每次启动服务后手动点击 **Enable Ingest**，在手机点击 **Start camera**。需要录像时另行开启录制。访客权限沿用[默认与隐私查看模式](#privacy-mode)。
4. 在 Dashboard 点击 **Shutdown** 或在主机执行 `docker compose stop`。等待服务写完最后一段录像并停止，再做[备份或升级](#linux-backup)。容器不会自动重启，停服或主机重启后用 `docker compose up -d` 启动。

**连接排查**　先在手机浏览器访问 `http://192.168.1.20:8888/ping`，正常返回 `OK`。超时请检查手机和主机是否同网、无线隔离、防火墙及端口占用。用 `docker compose config` 核对实际地址和端口，终端同名环境变量可能覆盖 `.env`。容器退出时查看 `docker compose logs --tail=50 sentinel`。挂载或权限报错时，核对目录、UID/GID 和可用空间，保留已有数据。

---

<a id="sec42"></a>

### 4.2. 启动 CamFlow（Android App） [⌃](#top)

#### 4.2.1. 连接 Sentinel

1. 将手机和 PC 接入同一可信局域网。启动 Sentinel，以管理员身份登录。
2. 点击 **Add CamFlow**。在手机上选择 **Scan QR code**，也可以手填 Dashboard 副标题旁的 **CamFlow** 地址（例如 `192.168.1.10:8000`）和 8 位配对码。
3. 核对地址与 **Device name**，点击 **Pair with PC**。配对成功后自动保存。已配对手机打开应用即进入 **Ready** 待机页。

**Check connection** 可检查地址是否可达。更换 PC 时，打开 **Settings → Pair with another PC**，详见[手机配对](CamFlow_UserGuide_CN.md#camera-pairing)。

#### 4.2.2. 开始与停止

1. 在 PC 点击 **Enable Ingest**，在手机点击 **Start camera** 并允许访问摄像头。Sentinel 接收首帧后，手机显示 **Streaming**。
2. 通过 **Live View** 确认拍摄角度。**Switch camera** 切换前后镜头。**Hide preview** 和 **Show preview** 仅控制手机上的预览。
3. 需要切换应用或锁屏后继续传输时，开启 **Background mode** 并允许通知。默认情况下，离开 CamFlow 会停止摄像，返回后需重新点击 **Start camera**。
4. 点击 **Stop camera** 或通知栏中的 **Stop** 停止采集。PC 的接收、录像和 AI 开关仍由管理员控制。

详见[后台运行](CamFlow_UserGuide_CN.md#background-mode)和[上传诊断](CamFlow_UserGuide_CN.md#upload-diagnostics)。

---

<a id="sec43"></a>

### 4.3. Dashboard 指南 [⌃](#top)

> Dashboard 由 `dashboard.html`、`access.js`、`dashboard.js` 和 `style.css` 组成，数据与权限检查来自后端 API。下述管理控件需登录后使用；访客只能按[查看模式](#privacy-mode)获得画面访问权限。
---

#### 4.3.1. 页面结构

Dashboard 的布局分为三部分：顶部栏 + 左侧监控区 + 右侧设置区

- **顶部栏**
  - 标题为 `Sentinel System Dashboard`，副标题为 `Vision Monitoring & Risk Detection System`。
  - **权限面板**在加载页面及登录成功后自动收起。展开后可登录、记住设备、退出及管理配对摄像头。
  - 局域网可用时，副标题旁的 **CamFlow** 显示要在手机端输入的服务地址。
  - 按钮：`Shutdown`（仅管理员）
- **左侧面板**
  - `Live View`：实时画面预览 + 快捷控制按钮
  - `Monitor Status`：系统状态汇总 + `Logs`：系统日志
- **右侧面板**
  - `Settings`：所有可调参数输入框
  - `AI Monitoring`：AI 模块开关与配置
  - `Apply / Save / Load`：配置应用与读写

> 中间的页面分隔条设计为可拖动，用于调整两侧面板显示占比；  
> 点击 `Collapse` 折叠设置区，扩大 Live View。点击 `Shutdown` 左侧的 `Expand Settings` 可重新展开。桌面窗口较窄时，设置区会移到监控区下方。

---

#### 4.3.2. 画面预览区（Live View）

  
手机端上传的最新帧会进入 PC 端 FrameBuffer，然后浏览器通过 `/stream` 以 MJPEG 方式持续刷新显示在 Live View 中。

① 画面显示逻辑

Live View 的画面显示取决于 CamFlow 是否上传摄像信息以及 PC 端 Ingest（允许 `/upload` 写入 FrameBuffer）是否开启。

- **Ingest 关闭时**：显示 `Ingest OFF - enable in dashboard`；
- **Ingest 已开启但尚未收到帧**：显示 `Waiting for frames...` 。

---

② 核心按钮区

Live View 下方有三个按钮，其在初始状态下默认未开启：`Enable Ingest`、`Start Recording`、`Snapshot`。

1. **Enable / Disable Ingest**
   - 功能：控制服务器是否接收 CamFlow 上传图像信息；
   - 特性：当点击 `Disable Ingest` 时，画面立即回到占位状态，便于观察有无数据流入；
   - 用法：点击按钮切换 `Ingest` ON/OFF 状态。

2. **Start / Stop Recording**
   - 功能：控制录制线程是否将 FrameBuffer 写入分段视频；
   - 特性：录制与预览功能互不干扰，视频录制的进行只需确保 `Ingest` 开启；
   - 输出路径结构：`recordings/videos/YYYYMMDD/<cam_name>_YYYYMMDD_HHMMSS.mp4`；若后备为 XVID/MJPG，扩展名为 `.avi`；
   - 用法：点击按钮切换 `Recording` ON/OFF 状态。


3. **Snapshot**
   - 功能：保存当前帧截图。
   - 输出路径结构：`recordings/snapshots/YYYYMMDD/snapshot_YYYYMMDD_HHMMSS.jpg`，可于设置栏修改； 
   - 用法：点击按钮即触发截图功能。

---

#### 4.3.3. 状态汇总区（Monitor Status）

`Monitor Status` 是集成系统运行信息的区域，随系统设置实时动态刷新。

下表对核心字段进行结构化说明：

| 字段 | 字段形式 | 意义 | 使用与异常判断 |
|------|----------|------|----------------|
| **Ingest** | 布尔值（ON / OFF） | 是否接收摄像端上传图像 | OFF 时 `/upload` 会被拒绝，若画面为空首先检查此项 |
| **Recording** | 布尔值（ON / OFF） | 是否正在录制视频文件 | ON 但未生成文件 → 检查设置栏 `Output Root`、编码器或录制线程状态 |
| **Last frame age** | 数字（秒） | 距离最后成功写入帧的时间 | 持续保持小数秒级为正常，若持续增大 → 上传中断或被拒绝 |
| **Upload FPS** | 数字（帧/秒） | 服务器估计的上传帧率 | 接近 0 → CamFlow 未上传或 Ingest 关闭 |
| **Stream FPS** | 数字（帧/秒） | 浏览器端 MJPEG 刷新频率 | 浏览器卡顿可适当降低，过高会增加 CPU 占用 |
| **JPEG Quality** | 数字（0–100） | 预览画面压缩质量 | 质量越高越清晰但占用越高，高质量+高 FPS 可能导致性能压力 |
| **Frame stale after (sec)** | 秒 | 无新帧达到阈值后显示过期提示 | 默认 5，范围 1–120。 |
| **Pause recording after no frames (sec)** | 秒 | 断流达到阈值后关闭当前录像段 | 默认 5，范围 1–300。 |
| **Resume recording after camera returns** | Automatic / Manual | 新画面到达后自动新建录像段，或保持停止等待手动启动 | 默认 Automatic。 |
| **Record FPS** | 数字（帧/秒） | 视频录制帧率 | 过高会增加写盘压力，过低会导致视频不流畅 |
| **Segment Seconds** | 数字（秒） | 视频分段时长 | 文件过大可降低该值，过小会生成大量文件 |
| **Recording file** | 字符串（文件路径） | 正在写入的视频路径 | 若 `Recording = ON` 但为该字段为空 → 录制线程未正常运行 |
| **Rec elapsed** | 时间字符串（HH:MM:SS） | 当前录制持续时间 | 不增长 → 录制未真正开始 |
| **Seg remaining** | 数字（秒） | 当前分段剩余时间 | 异常跳变 → 时间配置或分段逻辑出错 |
| **Upload counts** | 结构化计数字段 | 上传结果统计 | 随着 Ingest 开启而统计上传信息，本身包含多个子字段 |

---

#### Upload counts 字段拆解说明

| 子字段 | 含义 | 正常趋势 | 异常说明 |
|--------|------|----------|----------|
| **200_ok** | 成功上传并写入的次数 | 持续增长 | 若不增长说明无有效上传 |
| **400_missing_image** | 请求缺少 `image` 字段 | 应为 0 | 客户端字段名错误 |
| **400_decode_failed** | 收到数据但无法解码 | 应为 0 | 数据损坏或非 JPEG |
| **503_ingest_disabled** | Ingest 关闭时被拒绝次数 | `Ingest = OFF` 时增长 | Ingest 未开启 |

---

#### 4.3.4. 日志栏（Logs）

在 `Monitor Status` 下方有一个折叠的 Logs 区域，用于查看服务器实时运行日志。 

- 默认折叠，点击 `Logs` 该行可展开查看；
- 日志来源于读取 `log/server.log`（项目运行时生成）；
- 系统运行遇到问题时可打开 Log 栏检查运行信息。

> 注意：Logs 只展示最近 50 次记录。若想回溯更早日志，请直接打开 `log/server.log` 文件查看完整内容。

---

#### 4.3.5. 配置设置区（Settings）

右侧 Settings 面板包含系统参数输入框于配置按钮，修改系统配置时需要先调整设置参数，确认配置后应用到系统。

① 设置栏

下表对 Dashboard 中的设置配置项进行说明。  
> 建议在修改参数前理解“作用”和“推荐范围原因”，避免出现性能或稳定性问题。

| 配置名 | 字段形式 | 作用 | 推荐取值 |
|------|----------|------|--------------|
| **Viewing mode** | Default / Privacy | 控制访客访问 | 见[查看模式](#privacy-mode)；更改此项时，即使关闭 Autosave 也会保存当前配置。 |
| **Stream FPS** | 数字（帧/秒） | 控制浏览器端的 MJPEG 刷新频率 | 推荐 8–15。过高会增加 CPU 与带宽占用，低于 5 画面会明显卡顿。 |
| **JPEG Quality** | 数字 | 控制画面的 JPEG 质量压缩系数 | 推荐 60–80。过低画面模糊，过高在高 FPS 下会明显增加 CPU 负担。 |
| **Record FPS** | 数字（帧/秒） | 控制录制视频的写入帧率 | 推荐 10–15。过高会增加写盘压力与文件体积，低于 8 视频流畅度下降。 |
| **Segment Secs** | 数字（秒） | 控制单个视频文件分段时长 | 推荐 60–3600。过大会生成超大文件，过小会生成大量碎片文件。 |
| **Output Root** | 字符串（文件路径） | 视频与截图输出路径 | 推荐使用默认 `recordings`，避免使用系统盘根目录或无权限路径。 |
| **Cam Name** | 字符串（标识名） | 摄像头标识，会写入文件名 | 推荐使用简洁标识（如 `phone1`），避免空格与特殊字符。 |
| **Codec** | 字符串（FourCC 编码） | 视频编码格式，可选 `mp4v` / `XVID` / `MJPG` / `avc1` | Windows 默认推荐 `mp4v`；失败时录像器会自动尝试 XVID/MJPG。`avc1` 需要与 OpenCV 匹配的 H.264/OpenH264 库，不建议作为 Windows 默认值。 |
| **Autosave** | 布尔值（true / false） | 是否在 `Apply` 后自动写入 `config.json` | 推荐开发阶段开启，实验调参阶段可关闭，避免频繁覆盖配置。 |

---

> 注意：修改参数时，更新不会自动生效，必须通过下方按钮进行应用。建议先停止系统当前任务，以确保参数完全生效。

② AI 监控区（AI Monitoring）

在预设配置下，AI 模块处于关闭状态，若需要开启请点击 AI Monitoring 栏右侧的 `Enable` 按钮，此时 Dashboard 右侧将显示 AI 设置与状态区域。

详细信息请查看 [4.4. AI 监控功能](#sec44)。

③ 应用按钮

- Apply / Save / Load 的区别

  - **Apply**
    - 将当前输入框参数提交到后端 `/api/config` 并立即更新运行配置。
    - 若参数非法（超出范围/类型不对），后端会拒绝并返回错误提示。
  - **Save**
      - 将当前配置写入本地文件保存（`app/config/config.json`）。
  - **Load**
      - 从磁盘加载 `config.json`，并刷新页面表单。

> - 初次加载系统时会使用一套预填写好的配置参数；
> - 若需要自定义系统配置，请在页面设置区修改参数后，点击 `Apply` 按钮，此时系统将执行新配置方案并覆盖旧方案；
> - （在 `Autosave` 未开启时）点击 `Save` 按钮，则新配置方案将保存到本地；
> - 后续点击 `Load` 按钮时，可将本地方案覆盖至页面设置区而无需再次填写。

---

<a id="recording-storage"></a>

##### 4.3.5.1. 录像保留与磁盘保护

| 配置 | 默认值 | 行为 |
| --- | --- | --- |
| `record_cleanup_enabled` | false | 管理员确认开启后，允许永久删除已登记的完成录像 |
| `record_retention_days` | 7 | 优先删除超期录像 |
| `record_max_storage_gb` | 20 GiB | 超限时从最旧完成录像开始清理 |
| `record_min_free_gb` | 1 GiB | 空间不足时停止/拒绝录像，并在 Dashboard 显示原因 |

只清理当前 Output Root 下 `videos` 中由本版本登记的完成录像，不清理活动录像、截图、历史未登记文件或手动放入的文件；不跟随符号链接或 Windows 目录联接。清理是永久删除，不进入回收站。未登记文件仍会占用磁盘，因此应另行管理。配额由定期检查执行，不是硬磁盘配额，活动录像段可能暂时超限。保留策略仅作用于当前输出目录，切换目录后旧目录需自行管理。

管理员在 Settings 中调整这些参数并点击 **Apply**；开启自动清理需要确认永久删除。

---

#### 4.3.6. Shutdown（停止系统）

> ⚠️ 这是“结束服务”的按钮，顶部 `Shutdown` 按钮会触发系统关闭流程：停止录制、关闭 ingest、停止 Python 服务，并尝试关闭页面。

---

<a id="admin-access"></a>

#### 4.3.7. 管理员登录与令牌恢复

展开顶部权限面板，输入桌面端或命令行首次启动时显示的管理员令牌。Linux 容器用户请在主机上[领取或重置令牌](#linux-compose)。面板在加载页面及登录成功后自动收起。

管理员会话默认最多持续 8 小时。在可信设备上，可在登录后重新展开权限面板，点击 **Remember this device for 30 days**。以后打开同一浏览器或桌面端时可保持登录。点击 **Stop remembering this device** 可关闭记忆，点击 **Log out** 可立即退出。重置管理员令牌会结束所有管理员会话。

丢失令牌时，先停止 Sentinel，再在桌面窗口点击 **Reset administrator token**。命令行部署可在停止服务后使用同一数据目录运行 `python server.py --reset-admin-token`。请保存新令牌，已配对手机可以继续使用。

<a id="privacy-mode"></a>

#### 4.3.8. 默认与隐私查看模式

| 模式 / 身份 | 权限 |
| --- | --- |
| 默认模式访客 | 只查看实时画面与基础状态 |
| 隐私模式访客 | 只能打开登录页面；画面与状态需管理员登录 |
| 管理员 | 配置、录像、截图、日志、AI 事件、关闭服务和设备管理 |
| 已配对 CamFlow | 可上传图像并上报本机状态，无管理权限 |

在 **Viewing mode** 选择模式并点击 **Apply**。更改模式会保存当前配置，即使 Autosave 关闭也会保存。隐私模式会停止既有匿名流，但不能收回已经查看或保存的画面。

认证不等于传输加密。默认 HTTP 仅适用于可信局域网，不应直接暴露公网；不可信网络需配置 HTTPS。启用线上 AI 时，采样图像会发送给所选模型供应商。

<a id="camera-pairing"></a>

#### 4.3.9. 摄像头配对与撤销

1. 展开 **Administrator**，点击 **Add CamFlow**。二维码包含局域网地址和一次性配对码，倒计时为 5 分钟。生成新码后旧码立即失效。
2. 若出现 **QR address**，选择手机能访问的 PC 局域网地址，切换后使用新码。也可在手机手动填写地址和配对码。完成[手机配对](CamFlow_UserGuide_CN.md#camera-pairing)后，在设备列表核对名称。管理员令牌只在 PC 端使用。
3. 点击 **Revoke** 可撤销该手机的上传和状态上报权限。手机端的 **Forget this PC** 只清除本机凭据。恢复连接需重新配对。

手机使用 Android Keystore 加密保存绑定到服务器地址的凭据，凭据不随备份转移。PC 端仅保存设备令牌摘要。

> 手机显示 **Ready** 而管理员列表为空时，请核对当前 PC 使用的[数据目录](#sec52)。不同目录分别保存配对记录。切换到新目录后需要重新配对，服务每次启动后都需要重新开启 **Ingest**。详见[连接排查](CamFlow_UserGuide_CN.md#connection-check)。

<a id="device-status"></a>

##### 4.3.9.1. 在管理员面板查看手机状态

**Live View** 下方显示最近一帧的来源。展开 **Administrator** 可按设备查看镜头、屏幕、电量、充电状态、后台运行设置、App 版本、最近联系时间、最近收帧时间、实收帧率与尺寸。访客无法查看这些设备资料。

| 状态 | 含义与操作 |
|---|---|
| Paired · No active session | 已配对，尚无活动会话。请在手机开始采集。 |
| Live · Screen off | 手机报告已息屏，PC 持续收到新帧。 |
| Online · No new frames | 手机仍在上报状态。请检查摄像头和[画面过期阈值](#frame-freshness)。 |
| Ingest off | 点击 **Enable Ingest** 允许接收。 |
| Device details unavailable | 客户端版本较早，或状态报告已超过 35 秒。图像仍可能正常抵达。 |
| Last contact lost | 超过 35 秒未收到图像或状态报告，请检查手机与网络。 |
| Stopped | 手机已报告停止。请在手机端重新开始。 |

多台手机共用同一路预览、录像和 AI 输入。10 秒内有不同手机上传时，页面会提示多机共用。需要持续观看同一视角时，请停止其他手机的采集。

---

<a id="frame-freshness"></a>

#### 4.3.10. 画面新鲜度与录像断流恢复

Live View 下方显示实时、等待画面、Ingest 关闭或画面已过期。默认连续 5 秒没有新帧即标记过期，视频流本身也会在旧画面上显示 STALE 提示；收到新帧后自动恢复实时状态。状态查询失败时显示服务器不可达，避免把旧图当作实时画面。截图只接受当前有效画面。

Settings 中分别配置 **Frame stale after (sec)** 和 **Pause recording after no frames (sec)**，点击 Apply 生效。录像默认在连续 5 秒无新帧时关闭当前片段并等待；**Resume recording after camera returns** 为 Automatic 时，新画面到达后创建新片段继续录制，为 Manual 时则停止录像，需点击 Start Recording。Ingest 关闭或尚无画面时不会写入旧图；磁盘保护或手动停止后不会自动重启。

阈值以内仍按设定 Record FPS 写入最近帧，录像不会补写整个断流期间的静止画面；自动恢复后的片段与断流前的片段分别保存。

<a id="shared-stream"></a>

#### 4.3.11. 多人观看与编码复用

多个浏览器观看同一路画面时，服务端复用相同帧和 JPEG Quality 对应的编码结果；新帧、画面状态或质量设置变化时更新。Stream FPS 仍控制各连接的发送频率，每个观看连接仍占用相应带宽。上传与编码使用独立锁，观看端编码不会占用上传缓冲区的锁。

<a id="media-library"></a>

#### 4.3.12. 录像与截图浏览下载

管理员登录后，在左侧展开 **Recordings & Snapshots**，选择 Recordings 或 Snapshots，点击 Refresh 查看当前 Output Root 的文件，每页最多 25 项，可用 Previous／Next 翻页。列表展示文件名、修改时间、大小及 Download 链接，按修改时间倒序排列；不提供删除操作。

使用 **Start date** 和 **End date** 按列表中 **Modified** 对应的文件修改日期筛选，日期以查看端的本地时区为准。可以只填一端，起止日期均包含当天。修改日期或点击 **Clear filter** 后回到第一页，结果仍按修改时间倒序排列，并可直接下载。

仅展示当前输出目录下按系统命名规则保存的录像和截图，也可显示符合规则的历史文件。正在写入的录像段不展示且不能下载，片段关闭后刷新即可；下载受管理员权限保护，配对手机和访客均不可访问。不会跟随符号链接或 Windows 目录联接。

切换 Output Root 后只浏览新目录，旧目录保留在本地。自动清理可能移除列表中的文件，此时刷新列表即可；可浏览历史文件不代表它们已纳入自动清理登记。

---

<a id="desktop-appearance"></a>

#### 4.3.13. 桌面外观

通过桌面工具栏的 **Appearance** 切换 **Default · Light**、**Default · Dark** 和 **Windows XP · Luna Blue**。Sentinel 会记住所选主题，切换时保持画面和当前登录状态。[浅色效果见图 1](#top)。

<p align="center">
  <img src="assets/desktop-dark.png" alt="默认深色模式下的 Sentinel，展示实际摄像头画面与 AI 结果" width="88%">
</p>

<p align="center"><em>Default · Dark</em></p>

<p align="center">
  <img src="assets/desktop-luna.png" alt="Windows XP Luna Blue 模式下的 Sentinel，展示实际摄像头画面与 AI 结果" width="88%">
</p>

<p align="center"><em>Windows XP · Luna Blue</em></p>

---

<a id="sec44"></a>

### 4.4. AI 监控功能（可选功能） [⌃](#top)

> AI 模块为 **可选功能增强模块**：即使不配置任何 API Key，系统仍可完整运行 **视频上传 / 实时预览 / 录制 / 截图 / 日志** 等基础功能。 

Sentinel 的 AI 模块采用事件驱动的 **分层触发式视觉认知架构**。系统并非逐帧推理，而是通过轻量运动检测、双状态机控制与结构化事件管理，实现 **更低成本** 的长期智能监控。模块化设计支持模型可插拔、输出合同约束与系统解耦，使其具备良好的可扩展性、可解释性与可维护性。

- #### AI 模块主流程框架（从 Frame 到 Dashboard）

```
┌──────────────────────────────────────────────────────────────┐
│                          数据输入层                                                                                    
│  CamFlow → POST /upload → FrameBuffer (Latest Frame Cache)  
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                       轻量级运动触发层(降低成本)                                                                             
│  - 计算帧间差异比例
│  - 如果 motion_ratio > threshold                            
│  - 则触发频率受 Motion Min Interval 控制                     
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼ 若触发，STATE：SLEEP → OBSERVE
┌──────────────────────────────────────────────────────────────┐
│                        AI 状态机控制层                                                               
│    STATE ∈ { SLEEP, OBSERVE }                                                                             
│  SLEEP:                                                      
│    - 仅运行 motion trigger                                   
│    - 不调用模型                                                                               
│  OBSERVE:                                                    
│    - 每隔 AI Interval 调用模型                               
│    - 管理 dwell 计时                                        
│    - 计算 event_duration                                     
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                        视觉模型接口层                                                                     
│  - 构造 Prompt（Role + Scene + Session + Extra）            
│  - 压缩 JPEG（AI JPEG Quality）                              
│  - 调用第三方视觉模型 API                                    
│  - 接收 JSON 输出                                            
│  - 执行字段合同校验（Output Contract）                       
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                       事件生命周期管理层                                                           
│  - dwell ≥ threshold → confirmed                             
│  - 无目标 ≥ End Grace → 结束事件                             
│  - 写入 ai_events.jsonl                                      
│  - 更新 AI Runtime 状态                                      
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                         可视化与展示层                                                  
│  - /api/ai_status                                            
│  - 展示当前 AI Result
│  - 展示 Info: Times、Metrics                                              
│  - 展示 History List                                         
└──────────────────────────────────────────────────────────────┘
```

---

<a id="sec45"></a>

### 4.5. Dashboard AI 模块指南 [⌃](#top)

> Dashboard 页面在初次打开时默认未启用 AI 模块，因此 Settings 栏下方的 AI Monitoring 区域处于隐藏状态。  
> 点击右侧的 `Enable` 按钮，启用 AI 模块。

Dashboard 页面的 AI 模块由配置设置区与信息输出区构成：

- AI Setting（设置区）：决定是否启用 AI、调用频率、阈值等；
- AI Status（状态区）：展示状态机、健康状态、AI 监控历史等。

---

#### 4.5.1. 设置区字段（AI Settings）
 
建议在启用 AI 模块前阅读各参数用途，控制调用模型的灵敏度，以便在面对不同场景进行合理调优。

| 配置名 | 字段形式 | 作用 | 推荐取值 |
|--------|----------|------|----------|
| **Provider** | 下拉选项 | 选择当前视觉模型平台 | 可选 Ark、OpenAI、Gemini、DashScope、SiliconFlow 或 OpenAI-compatible / Local。 |
| **Model ID** | 字符串（模型 ID） | 指定通用视觉模型 ID | 使用支持视觉分析的模型 ID；Ark 可留空并回退到 Legacy Ark Model。 |
| **Provider Hint** | 自动提示 | 根据 Provider 显示默认 Base URL、Key 来源和模型填写建议 | 切换 Provider 后自动更新，用于减少配置错误。 |
| **Base URL** | 字符串（接口地址） | 自定义第三方 / 本地模型服务地址 | 内置 Provider 可留空；`openai_compatible` 通常需要填写。 |
| **Provider API Key** | 字符串（密钥） | 通用模型服务访问凭证 | 需要到模型提供方获取并填入，请查看 [4.6. 第三方模型调用](#sec46)。 |
| **Timeout (sec)** | 数字（秒） | 单次模型请求超时时间 | 允许 5–120 秒，默认 30 秒。 |
| **Legacy Ark Model** | 字符串（模型 ID） | 兼容旧版 Ark / 火山方舟模型字段 | Model ID 为空时使用此字段。旧配置可能仍保留已下线模型，请在 Model ID 中填写可用模型。 |
| **Legacy Ark API Key** | 字符串（密钥） | 兼容旧版 Ark / 火山方舟 API Key | 仅在通用 Provider API Key 为空时作为 Ark 回退使用。 |
| **OBSERVE Interval (sec)** | 数字（秒） | 控制 OBSERVE 状态下模型调用的最小间隔 | 推荐 2–3 秒，过小会增加 token 消耗。 |
| **Dwell Threshold (sec)** | 数字（秒） | 目标持续存在多久才确认事件 | 推荐 3–5 秒，适当调大可减少偶发误报。 |
| **End Grace (sec)** | 数字（秒） | 目标消失后延迟多久结束事件 | 推荐 2–3 秒，避免短暂遮挡导致事件中断。 |
| **AI JPEG Quality** | 数字（50–95） | 发送给模型的 JPEG 质量压缩系数 | 推荐 75–90，过高会增加带宽与编码开销。 |
| **Motion Threshold (ratio)** | 小数（比例） | 判定运动发生的画面变化比例阈值 | 推荐 0.1–0.3，数值越小越敏感，AI 频繁触发可调大。 |
| **Motion Min Interval (sec)** | 数字（秒） | 两次运动触发之间的最小时间间隔 | 推荐 1–3 秒，防止高频触发。 |
| **Prompt Template (Role)** | 长文本（角色设定） | 设定模型的角色与输出格式规范 | 建议明确要求“仅输出 JSON”。 |
| **Scene Profile (Long-term)** | 长文本（长期信息） | 提供固定环境背景描述 | 描述摄像头位置、场景类型等。 |
| **Session Focus (Short-term)** | 长文本（短期目标） | 临时监控目标说明 | 例如“重点关注是否有陌生人进入”。 |
| **Extra Prompt / Rules** | 长文本（额外规则） | 补充输出语言、格式、风险判断标准 | 可指定输出语言或限制字段。 |

> 注意，参数通常需要结合实际场景光照、镜头视角与目标类型进行调优。修改参数后，建议观察 1–2 个完整事件周期再评估效果。

---

① 文本型参数详细说明（建议阅读）

> 以下四项属于“Prompt 工程”相关参数，它们会直接影响模型的输出结构与语义理解能力。

- Prompt Template (Role)：定义模型角色与输出结构。

写法举例：

```
你是一名视频监控助手。你将接收到一张监控画面以及一些背景信息。仅输出一个 JSON 对象，其中需包含是否有人出现、人数、活动情况、风险等级以及简短总结。
```

- Scene Profile (Long-term)：提供摄像头长期固定背景，帮助模型理解“何为异常”。

写法举例：

```
家中：摄像头面向的是家中客厅。
办公场景：摄像头面向办公区域。正常时间段内有多人活动属于正常情况。
```

- Session Focus (Short-term)：进行临时任务设置，可随短期需求变更。

写法举例：

```
当前关注是否有小孩靠近阳台区域。
```

- Extra Prompt / Rules：补充输出规范与语言风格。

写法举例：

```
总结请使用中文。
若无法判断，请保持 has_person=false。
```

② 字段合同（Output Contract）与自动结构约束机制

为了保证 Dashboard 能稳定解析模型输出，系统在后端实现了一个**字段合同（Output Contract）机制**。

> 无论在 Prompt Template 中如何描述任务，模型的最终输出都必须符合系统预定义的 JSON 结构。

---

#### 4.5.2. 状态区字段（AI Status）

该区域对后端 AI 状态机的运行状态进行实时可视化。

① 状态头部

位于 AI Status 顶部，显示当前状态机运行状态：

```
┌────────────────────────┬──────────────────┬─────────────────┬──────────────────────┐
| STATE: SLEEP / OBSERVE | Event: evt_xxxxx | Dwell: Yes / No | Health: Fine / Error |
└────────────────────────┴──────────────────┴─────────────────┴──────────────────────┘
```

| 字段	| 形式 | 含义 |
|--------|----------|------|
| STATE	| SLEEP / OBSERVE	| 表示当前 AI 是否处于激活状态 |
| Event	| 字符串（evt_xxxxx）	| 指明当前活跃事件 ID |
| Dwell	| Yes / No	| 判断 dwell 机制是否已达到确认阈值 |
| Health	| Fine / Error	| 表示最近一次模型调用是否成功 |

- Model Info 会同步展示当前 Provider、客户端类型、模型 ID、Base URL、API Key 是否已配置、请求超时时间，并以 `Ready` / `Needs ...` 提示当前模型配置是否完整。

- 状态机

🔹 SLEEP：仅运行传统视觉算法，不调用视觉模型，低资源消耗；

🔹 OBSERVE：定期调用视觉模型，分析结构化字段，进行事件记录。

② 最近一次模型输出（Last AI Result）

> 为了稳定模型输出结构，系统使用字段合同机制，要求在模型输入阶段需要加入固定字段结构，要求模型输出一个 JSON 对象，并至少包含以下字段：

```
{
  "has_person": bool, # Yes / No
  "person_count": int,
  "activity": str,
  "risk_level": "info|warn|critical",
  "confidence": float,
  "summary": str
}
```

对模型输出进行结构化提取后在 dashboard 进行可读化处理：（示例）

```
Person: No | Count: 0 | Activity: unknown | Risk: info | Conf: 99%
Summary: This indoor CCTV scene contains no people...
```

| 字段	| 对应 JSON	| 形式	| 说明 |
|--------|----------|------|------|
| Person |	has_person |	布尔值（Yes / No） |	是否检测到人 |
| Count	| person_count	| 数字	| 人数 |
| Activity |	activity |	字符串 |	行为描述 |
| Risk	| risk_level	| info / warn / critical	| 风险等级（低/中/高） |
| Conf	| confidence	| 0–100% 百分比	| 模型置信度 |
| Summary	| summary	| 字符串	| 自然语言总结 |

系统存在字段合同保障设计，若模型返回内容不完整，会对返回信息进行处理，确保 Dashboard 始终可以获得输出。

③ 时间信息（Times）

计算事件监测模块的运行时间：（示例）

```
Last trigger: 2026-02-24 01:48:37 (2m ago)
Last AI call: 2026-02-24 01:51:05 (6s ago)
Event start:  2026-02-24 01:48:37 (2m ago)
```

| 字段	| 含义 |
|--------|----------|
| Last trigger	| 最近一次 motion trigger 触发时间 |
| Last AI call	| 最近一次模型调用时间 |
| Event start	| 当前事件开始时间 |

④ 事件统计指标（Metrics）：（示例）

```
Person present (acc): 115.0 s
Event duration: 153.9 s
```

| 指标	| 含义 |
|--------|----------|
| Person present （acc）| 事件中“有人存在”的累计时间 |
| Event duration	| 当前事件已持续总时间 |

注：dwell_confirmed 后，即确定观测到画面里有人驻留时，才会开始累计有效人员存在时间。

⑤ 原始模型输出信息（Raw JSON）

在 Metrics 下方有一个折叠的 Raw JSON 区域，用于查看模型最新输出事件结果的原始 JSON。 

- 默认折叠，点击 `Raw JSON` 该行可展开查看。

可用于调试 Prompt 并检查字段完整性。

⑥ 历史事件记录（History List）

首次运行系统时该项为空，当一个事件结束后，会写入 `log/ai_events.jsonl`，并在页面中以时间顺序依次排列展示：（示例）

```
┌────────────────────────────────────────────────────────────┐
│ 2026-02-24 01:51:03   AI   🔴 critical                    
│ Person: Yes | Count: 1 | Activity: lingering              
│ Risk Level: critical | Confidence: 99%                    
│ Summary: A single person is lying prone...                
└────────────────────────────────────────────────────────────┘
┌────────────────────────────────────────────────────────────┐
│ 2026-02-24 01:50:48   AI   🟢 info                        
│ Person: Yes | Count: 1 | Activity: passing                
│ Risk Level: info | Confidence: 98%                        
│ Summary: One person is walking through the indoor space…  
└────────────────────────────────────────────────────────────┘
                            ...
                            ...
                            ...
```

> 注意：History List 栏只展示最近 20 次记录。若想回溯更早记录，请直接打开 `log/ai_events.jsonl` 文件查看完整内容。

---

<a id="sec46"></a>

### 4.6. 第三方模型调用 [⌃](#top)

Sentinel 的 AI 模块为可切换的视觉模型 Provider 架构。可以通过配置切换到 OpenAI、Gemini、DashScope、SiliconFlow，或其他提供 OpenAI-compatible 接口的第三方 / 本地视觉模型服务。

> 模型切换可以通过 Dashboard 前端配置区、`app/config/config.json`、环境变量或代码默认配置完成。Dashboard 已支持编辑 Provider / Model / Base URL / API Key / Timeout，并显示当前生效模型信息。

---

#### 4.6.1. 模块结构

本次模型替换能力由以下文件协同实现：

| 文件 | 作用 |
|------|------|
| `app/ai/vision_client.py` | 统一视觉模型客户端入口，负责 Provider 解析、客户端创建与 OpenAI-compatible 请求 |
| `app/ai/ai_ark.py` | 原 Ark 视觉模型客户端，继续保留 |
| `app/ai/ai_monitor_worker.py` | AI 监控线程，通过 `create_vision_client()` 创建当前模型客户端 |
| `app/config/config_store.py` | 新增通用模型配置字段与校验逻辑 |
| `app/web/webapp.py` | `/api/ai/status` 返回脱敏后的 `model_info` |
| `app/web/templates/dashboard.html` | AI Settings 新增 Provider 配置字段，AI Status 区域新增 Model Info 显示块 |
| `app/web/static/dashboard.js` | 前端加载、提交 Provider 配置，并渲染当前模型信息与配置完整性状态 |

AI 模型调用链路如下：

```text
配置来源（Dashboard / config.json / env）→ ConfigStore → resolve_provider_settings() → create_vision_client()
                                                          ├─ ArkVisionClient
                                                          └─ OpenAICompatibleVisionClient
视觉帧 FrameBuffer → analyze_frame(frame) → JSON result → AI EventStore / Dashboard
```

AI worker 只依赖统一的 `analyze_frame()` 方法，因此后续继续增加新平台时，不需要大幅修改状态机逻辑。

---

#### 4.6.2. 当前支持的 Provider

当前内置 Provider 包括：

| Provider | 类型 | 默认 Base URL | 说明 |
|----------|------|---------------|------|
| `ark` | Ark 原生客户端 | `https://ark.cn-beijing.volces.com/api/v3` | 保留原有火山方舟调用方式 |
| `openai` | OpenAI-compatible | `https://api.openai.com/v1` | 用于 OpenAI Chat Completions 视觉模型 |
| `gemini` | OpenAI-compatible | `https://generativelanguage.googleapis.com/v1beta/openai` | 用于 Gemini OpenAI 兼容接口 |
| `dashscope` | OpenAI-compatible | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 用于阿里云百炼 / 通义千问兼容接口 |
| `siliconflow` | OpenAI-compatible | `https://api.siliconflow.cn/v1` | 用于 SiliconFlow 兼容接口 |
| `openai_compatible` | OpenAI-compatible | 无默认值 | 用于自定义兼容接口或本地模型网关 |

> 注意：不同平台是否支持图像输入，取决于所选模型本身。请确保 `ai_model` 指向的是具备视觉理解能力的模型。

---

#### 4.6.3. 配置字段说明

本次新增以下通用字段：

| 字段名 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `ai_provider` | 字符串 | `ark` | 当前使用的模型平台 |
| `ai_model` | 字符串 | 空 | 通用模型 ID。若 Provider 为 Ark 且该字段为空，会回退使用 `ark_model` |
| `ai_base_url` | 字符串 | 空 | 自定义模型服务地址。部分内置 Provider 有默认 Base URL |
| `ai_api_key` | 字符串 | 空 | 通用模型 API Key。若为空，会尝试读取环境变量 |
| `ai_request_timeout_sec` | 整数 | `30` | 模型请求超时时间，允许范围为 5 到 120 秒 |

为兼容旧版本配置，以下 Ark 字段仍然可用：

| 字段名 | 说明 |
|--------|------|
| `ark_model` | Ark / 火山方舟模型 ID |
| `ark_api_key` | Ark / 火山方舟 API Key |

当 `ai_provider = "ark"` 时，模型选择优先级为：

```text
AI_MODEL 环境变量
  > ai_model
  > ark_model
```

API Key 选择优先级为：

```text
AI_API_KEY 环境变量
  > ai_api_key
  > ARK_API_KEY 环境变量
  > ark_api_key
```

---

#### 4.6.4. 环境变量说明

系统支持通过环境变量临时覆盖配置文件，适合本地测试或部署环境使用。

通用环境变量：

| 环境变量 | 说明 |
|----------|------|
| `AI_PROVIDER` | 覆盖 `ai_provider` |
| `AI_MODEL` | 覆盖 `ai_model` |
| `AI_BASE_URL` | 覆盖 `ai_base_url` |
| `AI_API_KEY` | 覆盖 `ai_api_key` |

Provider 专用环境变量：

| Provider | 支持的环境变量 |
|----------|----------------|
| `ark` | `ARK_API_KEY` |
| `openai` | `OPENAI_API_KEY` |
| `gemini` | `GEMINI_API_KEY` / `GOOGLE_API_KEY` |
| `dashscope` | `DASHSCOPE_API_KEY` / `QWEN_API_KEY` |
| `siliconflow` | `SILICONFLOW_API_KEY` |

---

#### 4.6.5. 使用 Ark / 火山方舟模型

先在火山方舟控制台开通支持视觉理解的模型，再在 Dashboard 选择 **Ark / Volcengine**，填写以下内容：

```json
{
  "ai_provider": "ark",
  "ai_model": "doubao-seed-2-0-mini-260428",
  "ai_base_url": "https://ark.cn-beijing.volces.com/api/v3",
  "ai_api_key": "YOUR_ARK_API_KEY"
}
```

点击 **Apply**，再点击 **Save**。在 **AI Status → Model Info** 确认 Model 显示所选模型。AI 正常返回结果后，即可确认服务能够处理摄像头画面。

旧示例中的 `doubao-seed-2-0-mini-260215` 已于 2026 年 10 月 22 日停止服务，上述示例使用官方建议的替代模型。实际配置时，请以控制台中的可用模型为准。[官方模型下线公告](https://docs.volcengine.com/docs/ark/model-deprecation-notice?lang=zh)

也可以使用环境变量：

```powershell
$env:AI_PROVIDER = "ark"
$env:AI_MODEL = "doubao-seed-2-0-mini-260428"
$env:ARK_API_KEY = "YOUR_ARK_API_KEY"
```

`AI_MODEL` 的优先级高于 Dashboard 的 **Model ID**，后者又高于 **Legacy Ark Model**。如果 Model Info 仍显示旧模型，请依次检查这些字段。使用自定义推理接入点的账号，可在 Model ID 中填写可用的 `ep-…` 接入点 ID。

遇到 `InvalidEndpoint.ClosedEndpoint` 时，请在方舟控制台检查模型下线情况及接入点状态，开通替代模型并修改 Model ID，再点击 **Apply** 和 **Save**。

---

#### 4.6.6. 使用 OpenAI 视觉模型

配置示例：

```json
{
  "ai_provider": "openai",
  "ai_model": "gpt-4o-mini",
  "ai_api_key": "YOUR_OPENAI_API_KEY"
}
```

环境变量示例：

```powershell
$env:AI_PROVIDER = "openai"
$env:AI_MODEL = "gpt-4o-mini"
$env:OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"
```

系统会自动使用：

```text
https://api.openai.com/v1/chat/completions
```

---

#### 4.6.7. 使用 Gemini OpenAI-compatible 接口

配置示例：

```json
{
  "ai_provider": "gemini",
  "ai_model": "gemini-2.5-flash",
  "ai_api_key": "YOUR_GEMINI_API_KEY"
}
```

环境变量示例：

```powershell
$env:AI_PROVIDER = "gemini"
$env:AI_MODEL = "gemini-2.5-flash"
$env:GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

系统会自动使用：

```text
https://generativelanguage.googleapis.com/v1beta/openai/chat/completions
```

---

#### 4.6.8. 使用 DashScope / 通义千问兼容接口

配置示例：

```json
{
  "ai_provider": "dashscope",
  "ai_model": "qwen-vl-plus",
  "ai_api_key": "YOUR_DASHSCOPE_API_KEY"
}
```

环境变量示例：

```powershell
$env:AI_PROVIDER = "dashscope"
$env:AI_MODEL = "qwen-vl-plus"
$env:DASHSCOPE_API_KEY = "YOUR_DASHSCOPE_API_KEY"
```

系统会自动使用：

```text
https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
```

---

#### 4.6.9. 使用自定义 OpenAI-compatible 服务

若使用第三方中转服务、本地模型网关或自建兼容服务，可使用：

```json
{
  "ai_provider": "openai_compatible",
  "ai_model": "your-vision-model",
  "ai_base_url": "http://127.0.0.1:9000/v1",
  "ai_api_key": "YOUR_API_KEY"
}
```

系统最终请求地址会自动拼接为：

```text
http://127.0.0.1:9000/v1/chat/completions
```

如果 `ai_base_url` 已经写到完整接口：

```json
{
  "ai_base_url": "http://127.0.0.1:9000/v1/chat/completions"
}
```

系统会直接使用该地址，不会重复拼接。

---

#### 4.6.10. Dashboard 当前模型信息

Dashboard 的 AI Status 区域新增了 `Model Info` 显示块，用于展示当前后端实际生效的模型配置。

显示内容示例：

```text
Status:   Ready
Provider: openai
Client:   openai_compatible
Model:    gpt-4o-mini
Base URL: https://api.openai.com/v1
API Key:  configured
Timeout:  30s
```

字段说明：

| 显示项 | 说明 |
|--------|------|
| `Status` | 当前模型配置完整性状态，常见为 `Ready` 或 `Needs model / API key / base URL` |
| `Provider` | 当前选择的模型平台 |
| `Client` | 后端实际使用的客户端类型 |
| `Model` | 当前模型 ID |
| `Base URL` | 当前请求的基础地址 |
| `API Key` | 只显示是否已配置，不显示真实 Key |
| `Timeout` | 请求超时时间 |

若 API Key 缺失，Dashboard 会显示：

```text
Status: Needs API key
API Key: missing
```

此时 AI 模型调用不会正常进行，但基础的视频上传、预览、录制等功能不受影响。

---

#### 4.6.11. 模型输出格式要求

无论使用哪一个模型平台，模型返回内容都必须能解析为一个 JSON 对象。

当前系统要求模型输出以下字段：

```json
{
  "has_person": true,
  "person_count": 1,
  "activity": "standing",
  "risk_level": "info",
  "summary": "A person is standing in the monitored area.",
  "confidence": 0.87
}
```

字段说明：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `has_person` | boolean | 画面中是否有人 |
| `person_count` | number 或 null | 人数 |
| `activity` | string | 活动状态，如 `passing` / `standing` / `lingering` / `unknown` |
| `risk_level` | string | 风险等级，建议为 `info` / `warn` / `critical` |
| `summary` | string | 简短描述 |
| `confidence` | number | 置信度，范围 0 到 1 |

如果模型返回结果中缺少部分字段，系统会尝试补默认值；但为了获得稳定结果，建议在 Prompt 中明确要求模型：

```text
Only output one JSON object. Do not output markdown or extra explanations.
```

---

<a id="sec5"></a>

## 5. 版本信息与项目说明 [⌃](#top)

<a id="sec51"></a>

### 5.1. 系统版本信息 [⌃](#top)

Sentinel 系统由 **PC 端服务程序 + Web Dashboard + Android 端 CamFlow** 组成，当前版本信息如下：

- **Sentinel（PC + Dashboard）版本**：v1.1.9
- **CamFlow（Android）版本**：v1.2.0
- **本文档版本**：v1.1.9
- **最后更新日期**：2027-01-01

Dashboard 页脚显示当前 PC 版本。使用 **CamFlow v1.2.0** 可查看[手机状态](#device-status)并按序接收图像。

---

<a id="sec52"></a>

### 5.2. 数据存放位置 [⌃](#top)

| 启动方式 | 默认数据目录 |
| --- | --- |
| Windows 桌面端 | `%LOCALAPPDATA%\Sentinel` |
| `python server.py` | 项目根目录 |
| Docker Compose | 主机 `./sentinel-data` → 容器 `/data`，见[备份与恢复](#linux-backup) |

每个数据目录分别保存设置、管理员令牌、手机配对、日志和默认的 `recordings` 目录。两种桌面启动方式共用默认数据目录，升级目录包时无需复制这些数据。

从 `server.py` 切换到桌面端时，先停止旧服务。若要保留原来的配对，请将 `--data-dir` 指向含有 `app\config` 的原项目根目录。例如，在解压后的 `Sentinel` 目录中打开 PowerShell 并运行以下命令。

```powershell
.\Sentinel.exe --data-dir "C:\Projects\CCTV-Smartphone-AI-Monitoring"
```

也可在快捷方式的 **目标** 中将参数加在 EXE 路径后，含空格的路径需加引号。`Sentinel.cmd` 同样支持这些参数。相对的 **Output Root** 从数据目录起算，绝对路径保持不变。

如需更换端口，使用 `--port 8001` 并同步更新手机地址。`--host 127.0.0.1` 仅允许本机访问，此时手机无法通过局域网连接。

---

<a id="linux-backup"></a>

#### 5.2.1. Linux 主机的备份、升级与恢复

容器以 `--data-dir /data` 运行，整个目录映射到主机的 `./sentinel-data`。其中 `app/config` 保存设置、管理员凭据摘要和配对库，`log` 保存日志，默认的 `recordings` 保存录像、索引和截图。建议保留相对的 **Output Root**。升级前请单独核对旧绝对路径和外部媒体，它们可能在挂载范围外。

**停服备份**　先在 Dashboard 保存设置。在项目根目录运行以下命令，确认服务已停止后再打包。备份包含敏感配置和影像，请限制访问并妥善保存。

```bash
docker compose stop
docker compose ps -a
umask 077
tar -czf "../sentinel-$(date +%Y%m%d-%H%M%S).tar.gz" .env sentinel-data
```

**升级**　保留 `.env` 和 `sentinel-data`，更新部署包或项目源码后运行 `docker compose up -d --build`。用原令牌登录，检查配对列表和[录像与截图](#media-library)。保持原访问地址时，已配对手机可继续使用。

**恢复**　停止旧实例，在新解压的部署包或全新源码目录中确认尚无 `.env` 和 `sentinel-data`。运行 `tar -xzf ../sentinel-YYYYMMDD-HHMMSS.tar.gz`，将文件名换成自己的备份。确认目录所有者、访问权限、主机 IP 和端口后，再执行 `docker compose up -d --build`。恢复的是备份时的凭据和权限，请重新撤销备份后移除的设备。若管理员令牌曾更换，也请再次重置。

---

<a id="sec53"></a>

### 5.3. 版本进展 [⌃](#top)

Sentinel v1.1.9 新增可选的 [Linux 主机部署方式](#linux-compose)，优化了配对二维码显示，并修复了连续截图可能覆盖同名文件的问题。

历次更新详见 [更新日志 · Issue #2](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/issues/2)。

---

<a id="sec54"></a>

### 5.4 使用与授权说明 [⌃](#top)

Sentinel 项目基于 MIT License 开源发布。

© 2026 Suzuran0y

- 本项目用于 **学习、研究与技术验证** 目的，属于原型系统（prototype）。
- 若将当前版本的系统用于真实生产环境或商业场景，请自行完善：
  - 在现有认证基础上，按部署场景完善访问控制
  - 传输加密
  - 日志脱敏与隐私合规策略
  - 稳定性与资源限额机制

> 备注：CamFlow 作为摄像采集端，涉及图像数据采集与传输。请在使用前确保符合当地法律法规与场景授权要求。

---

<a id="CR"></a>

**社区认可 ⭐**

<p align="center">

<table align="center">
<tr>

<td align="center" width="33.33%">

<a href="https://github.com/ruanyf/weekly">
  <img src="https://github.com/ruanyf.png" width="115"/>
</a>

<br>

<b>ruanyf</b><br>
<sub><a href="https://github.com/ruanyf/weekly/blob/master/docs/issue-388.md">科技爱好者周刊 #388</a></sub>

</td>

<td align="center" width="33.33%">

<a href="https://space.bilibili.com/67079745">
  <img src="https://i0.hdslb.com/bfs/face/8a70069e1dc9ab89c1d688c2cefd3596864315ea.jpg" width="115"/>
</a>

<br>

<b>玄离199</b><br>
<sub><a href="https://www.bilibili.com/video/BV1srwxzMEdn/">科技补全 #93</a></sub>

</td>

<td align="center" width="33.33%">

<a href="https://t.me/open_source_friend">
  <img src="https://t.me/i/userpic/320/open_source_friend.jpg" width="115"/>
</a>

<br>

<b>Треугольник</b><br>
<sub><a href="https://t.me/open_source_friend/5845">Open Source #8/4</a></sub>

</td>

</tr>
</table>

</p>

---

<a id='stars'></a>

### Star History [⌃](#top)

[![Star History Chart](https://api.star-history.com/svg?repos=suzuran0y/CCTV-Smartphone-AI-Monitoring&type=Date)](https://star-history.com/#suzuran0y/CCTV-Smartphone-AI-Monitoring&Date)
