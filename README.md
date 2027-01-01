<a id="top"></a>

# Sentinel Real-Time Monitoring System

[![GitHub stars](https://img.shields.io/github/stars/suzuran0y/CCTV-Smartphone-AI-Monitoring?style=social)](#stars)
[![GitHub forks](https://img.shields.io/github/forks/suzuran0y/CCTV-Smartphone-AI-Monitoring?style=social)](#stars)
[![Version](https://img.shields.io/badge/version-v1.1.9-black)](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/issues/2)
[![Python](https://img.shields.io/badge/python-3.9%2B-yellow)](https://www.python.org/)
[![Windows 10/11](https://img.shields.io/badge/Windows-10%2F11-0078D4)](#windows-install)
[![Ubuntu 24.04](https://img.shields.io/badge/Ubuntu-24.04-E95420)](#linux-compose)
[![Android](https://img.shields.io/badge/Android-8.0%2B-green)](CamFlow_UserGuide.md)
<br>
[🇺🇸 English](README.md) | [🇨🇳 中文](README_CN.md)

This project has been featured by ruanyf's [weekly](#CR), xuanli199's [Tech Review](#CR), and Треугольник's [Open Source](#CR). We sincerely appreciate their recognition and support.

🚀 Latest update · [v1.1.9 — 2027-01-01](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/issues/2)

Sentinel is a distributed real-time vision system framework for local area networks (LAN).

<p align="center">
  <img src="assets/desktop-hero.svg" alt="Sentinel running with a live camera feed and AI monitoring results" width="92%">
</p>

<p align="center">
  <em>Figure 1 – Sentinel in operation</em>
</p>

♻️ It repurposes unused Android devices as network camera nodes, enabling:

- Distributed image acquisition
- Real-time PC-side video streaming
- AI-driven monitoring and analysis

It adopts a layered architecture of **“mobile capture + PC processing + browser control”**, supporting real-time image preview, local video recording, and structured event analysis, and can be extended to integrate multimodal AI models.

- The system consists of a PC Dashboard and an Android client CamFlow.

This project can be used both as a lightweight local monitoring system and as an engineering prototype platform for visual data acquisition and intelligent analysis.

> Before first use, it is strongly recommended to read the chapters in order. Click to jump:  
> ① [Project Overview](#sec1) → ② [Project Deployment](#sec3) → ③ [Run the Project](#sec4) → ④ [Dashboard Guide](#sec43)

---

## Table of Contents

- [1. Project Overview](#sec1)
  - [1.1. Core Capabilities](#sec11)
  - [1.2. System Architecture](#sec12)
  - [1.3. Practical Applications](#sec13)

- [2. Implemented Features](#sec2)
  - [2.1. Real-time Video Preview](#sec21)
  - [2.2. System Parameter Customization](#sec22)
  - [2.3. AI Triggered Monitoring & Controllable Cognitive Output](#sec23)
  - [2.4. Mobile Camera Capture App (CamFlow)](#sec24)

- [3. Project Deployment](#sec3)
  - [3.1. Environment Requirements](#sec31)
  - [3.2. Get the Source Code](#sec32)
  - [3.3. PC-side Deployment](#sec33)
  - [3.4. Android-side Deployment](#sec34)

- [4. Run the Project](#sec4)
  - [4.1. Start the PC Side](#sec41)
  - [4.2. Start CamFlow](#sec42)
  - [4.3. Dashboard Guide](#sec43)
  - [4.4. AI Monitoring Features](#sec44)
  - [4.5. Dashboard AI Module Guide](#sec45)
  - [4.6. Third-party Model Integration](#sec46)

- [5. Version Information & Notes](#sec5)
  - [5.1. System Version](#sec51)
  - [5.2. Data Locations](#sec52)
  - [5.3. Version Updates](#sec53)
  - [5.4. Usage & License](#sec54)

---

<a id="sec1"></a>

## 1. Project Overview [⌃](#top)

Sentinel is a real-time monitoring system that runs on a LAN, and it can also serve as a tool for data acquisition and analysis. It consists of the following two parts:

- **CamFlow (Android client)**: captures the phone camera feed and uploads it to the server as single-frame JPEG images.
- **PC Dashboard (Flask + Web UI)**: receives image frames and provides live preview, video recording, screenshot saving, log viewing, and optional AI triggered monitoring.

The system supports running in a local LAN environment without relying on cloud services. However, to run multimodal models, it is recommended to use an online model inference service.

---

<a id="sec11"></a>

### 1.1. Core Capabilities [⌃](#top)

Sentinel is not designed as a single-purpose monitoring tool. Instead, it aims to build an extensible real-time vision system framework of **“mobile capture + PC processing + browser control”**. Its core capabilities include:

<table>
<tr>
<td width="50%">

- **Self-developed Android camera client (CamFlow)**  
  A regular smartphone can be used as a real-time camera endpoint, without purchasing dedicated IP cameras or extra hardware.

- **Real-time MJPEG video preview in the browser**  
  Based on HTTP streaming output; can be viewed directly in a browser without plugins.

- **Standardized image frame upload interface (HTTP POST)**  
  The Android client continuously uploads single-frame JPEG images; the interface is clear and extensible.

- **Segmented local video recording (MP4 / AVI) and real-time screenshots**
  Supports time-based segmentation for writing video/image files, suitable for long-term operation and archival management.

</td>
<td width="50%">

- **Layered, trigger-based visual processing mechanism**  
  A two-stage architecture of “traditional CV algorithms → model inference” to improve real-time performance and reduce compute/inference costs.

- **Structured multimodal visual cognition**  
  After trigger conditions are met, a vision model is called for semantic analysis and structured outputs, supporting risk grading and event management.

- **QR and manual pairing**
  Scan the QR code on Dashboard or enter the PC address and one-use code. Use **Check connection** to confirm the phone can reach the PC before [pairing](#camera-pairing).

- **Structured logging and configuration management**  
  Generates local runtime logs and AI event records to support traceability and data analysis.

</td>
</tr>
</table>

---

<a id="sec12"></a>

### 1.2. System Architecture [⌃](#top)

The system consists of three structural layers:

1. Data Acquisition Layer (Android App)
2. Service Processing Layer (PC Server)
3. Presentation & Control Layer (Browser Dashboard)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         Android Client (CamFlow)
│
│          Camera Capture → Single JPEG Frame → HTTP POST /upload
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           PC-side Flask Server
│
│   ① FrameBuffer (Latest Frame Cache)
│         ├── Provides MJPEG Stream (/stream)
│         ├── Provides Snapshot
│         └── Provides Recorder Access
│
│   ② Recorder Module
│         └── Writes Segmented Video Files by FPS
│
│   ③ AI Monitor (Optional Module)
│         ├── Motion Trigger (Traditional CV Detection)
│         ├── Vision Model Interface (Pluggable)
│         └── Event Logging / Real-time Feedback (Local / Web Access)
│
│   ④ Config & Log Management
│         ├── config.json
│         └── server.log
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            Browser Dashboard
│
│ Live Preview | Recording Control | Parameter Configuration | Log Viewer
└─────────────────────────────────────────────────────────────────────────┘
```

- Architecture Design

  - All image data flows only within the local area network (LAN);
  - FrameBuffer serves as the core shared data structure to avoid repeated decoding;
  - Recording and AI analysis both read from FrameBuffer without interfering with each other;
  - The AI module adopts an interface-based design, allowing flexible integration of different vision models;
  - The Dashboard functions purely as the control and presentation layer, and does not participate in image processing.

---

<a id="sec13"></a>

### 1.3. Practical Applications [⌃](#top)

Sentinel is not only a real-time monitoring tool, but also an extensible platform for visual data acquisition and analysis.
Its LAN-based localized operation gives it practical value in the following scenarios:

<table> <tr> <td width="50%">
Local Privacy-Oriented Monitoring Solution

- All data is fully stored on the local LAN PC

- No reliance on cloud storage or third-party platforms

- No need for additional storage cards or subscription fees

- Suitable for private environments such as homes, laboratories, and studios

AI Behavior Analysis Experimental Platform

- Supports integration of multimodal vision models

- Output structure can be controlled through Prompt engineering

- Outputs person count, activity, risk level, and confidence

- Suitable for behavior recognition and risk analysis research

</td> <td width="50%">
Data Acquisition & Analysis Prototype System

- Automatically generates structured JSON event records

- Local video and logs are traceable

- Convenient for subsequent statistical analysis and model optimization

- Can serve as a small-scale visual data collection prototype

Distributed Vision System Architecture Example

- Android-side acquisition + PC-side processing

- State machine–driven trigger-based AI analysis

- FrameBuffer decoupled architecture design

- Suitable for teaching and system architecture demonstrations

</td> </tr> </table>

---

<a id="sec2"></a>

## 2. Implemented Features [⌃](#top)

<a id="sec21"></a>

### 2.1. Real-time Video Preview [⌃](#top)

Sentinel provides browser-based real-time video preview capability.
The camera feed captured by the Android device is continuously uploaded to the server as single JPEG frames, and the server pushes real-time images to the browser via an MJPEG stream.

This mechanism has the following characteristics:

<table> <tr> <td width="55%">

- **Implemented based on MJPEG streaming** — the browser can parse and refresh frames in real time without any plugins.

- **No additional client software required** — users only need to access the Dashboard address through a browser to view the live video.

- **Low-latency transmission within LAN** — under the same Wi-Fi network, end-to-end latency is typically at the millisecond level.

- **Decoupled architectural design** — real-time preview reads the latest frame from FrameBuffer and does not interfere with recording or AI analysis modules.

- **Supports dynamic parameter adjustment** — stream FPS and JPEG compression quality can be modified via configuration to adapt to different device performance and network conditions.

- **Fully localized storage and data control** — unlike traditional monitoring solutions that rely on SD cards or cloud storage, Sentinel saves video data directly on the LAN PC. Local disk storage avoids cloud service fees and third-party data risks, and also facilitates subsequent data analysis, model training, or secondary processing.

</td> <td width="45%" align="center"> <img src="assets/dashboard_ingest_on.png" width="100%"> <br> <b>Figure 2 - Dashboard Live Preview Interface (Full-screen Mode)</b> </td> </tr> </table>

---

<a id="sec22"></a>

## 2.2. System Parameter Customization [⌃](#top)

Sentinel is not a fixed-behavior “black-box monitoring tool”, but a highly configurable real-time vision system.
Users can finely control video streaming, recording strategies, and AI behavior through the Dashboard to adapt to different hardware environments and application scenarios.

<table> <tr> <td width="55%">

System parameters are mainly divided into three categories:

#### ① Video Stream Parameters

- Stream FPS (real-time preview frame rate), JPEG Quality (image compression quality), Upload FPS (upload rate)......

Users can balance image quality and network bandwidth, making it suitable for weak network conditions or low-performance device environments.

#### ② Recording Strategy Parameters

- Record FPS (recording frame rate), Segment Seconds (segment duration), Codec (video encoding format)......

Configures segmented writing and video encoding to avoid oversized single files and facilitate long-term operation and archival management.

#### ③ AI Behavior Parameters

- OBSERVE Interval (detection interval), Motion Threshold (motion trigger threshold), Prompt Template / Scene Profile ......

These parameters allow adjustments to “AI trigger sensitivity” and “model decision logic” via the Settings page, optimizing token usage and enabling personalized monitoring scenarios.

</td> <td width="45%" align="center"> <img src="assets/dashboard_recording.png" width="100%"> <br> <b>Figure 3 - Dashboard Parameter Control Interface (Expanded View)</b> </td> </tr> </table>

---

<a id="sec23"></a>

### 2.3. AI Trigger-based Monitoring and Controllable Cognitive Output [⌃](#top)

With the support of multimodal vision models, Sentinel is capable not only of “seeing the scene”, but also of performing structured understanding and risk assessment. The system adopts a layered mechanism of “motion trigger + model analysis”:

- Uses “traditional computer vision algorithms + large model inference” for layered processing, reducing token consumption and API costs;
- When trigger conditions are met, the system calls the model and enters the OBSERVE state;
- Invokes the vision model for semantic analysis and outputs structured JSON results;
- Records observation results and displays them in real time on the Dashboard.

<table> <tr> <td width="%">

AI module capabilities include:

#### ① Structured Semantic Output

Under the current configuration, model analysis outputs follow a unified structure: whether a person is present (has_person), risk level (risk_level), confidence (confidence), scene summary (summary)......

Structured outputs facilitate subsequent rule engine processing or statistical data analysis.

---

#### ② Event-level State Management

The system records the complete lifecycle of a defined event:

SLEEP → OBSERVE state machine, trigger/duration statistics, AI call health monitoring......

This allows the system not only to determine whether an event has occurred, but also to manage the evaluation criteria of such decisions.

---

#### ③ Flexible Model Rule Configuration

Users can modify multiple prompt-related parameters:

Prompt Template (role definition), Scene Profile (long-term scene context), Session Focus (short-term task focus), Extra Rules (additional constraints)

to make model behavior programmable and controllable.

</td> <td width="45%" align="center"> <img src="assets\ai_monitoring_record.png" width="100%"> <br> <b>Figure 4 - AI Enabled Status</b> </td> </tr> </table>

---

<a id="sec24"></a>

### 2.4. Mobile Camera Capture Application (CamFlow) [⌃](#top)

Sentinel does not rely on dedicated surveillance cameras. Instead, it provides a self-developed Android client **CamFlow** to handle image acquisition and data upload.

CamFlow connects directly to Sentinel on the local network. The phone controls capture. The PC handles preview, recording, snapshots and AI.

<table>
<tr>
<td width="55%">

#### ① Pair the phone

- Select **Add CamFlow** in the administrator panel.
- Scan the QR code or enter the PC address and one-use code. Confirm the address and device name, then tap **Pair with PC**.

#### ② Choose a view

- Click **Enable Ingest** on the PC. On the phone, use **Switch camera** to select a lens and tap **Start camera**.
- **Hide preview** hides the image on the phone. The PC keeps receiving frames.
- Select a [capture profile](CamFlow_UserGuide.md#resolution-preference) or adjust the three image settings individually.

#### ③ Monitor from the PC

- With [Background mode](CamFlow_UserGuide.md#background-mode) enabled, you can switch apps or turn off the screen. Stop from the notification or in CamFlow.
- In [Administrator](#device-status), check battery, screen state and the time of the last frame.

</td>

<td width="45%" align="center">

<img src="assets/camflow-live.png" width="65%" alt="CamFlow streaming with camera controls and Background mode">

<br>
<b>Figure 5 - CamFlow Application Interface</b>

</td>
</tr>
</table>

> 📘 For detailed functionality and usage instructions, please refer to **[CamFlow User Guide](CamFlow_UserGuide.md)**.

---

### Contributing 🤝

This project is still evolving, and contributions and issues are **highly welcome**!

If you have ideas, improvements, or bug fixes, feel free to open a PR or submit an issue. Even small contributions are meaningful — feel free to jump in.

---

<a id="sec3"></a>

## 3. Project Deployment [⌃](#top)

| Device | Download | First steps |
|---|---|---|
| Windows x64 PC | [Sentinel v1.1.9 ZIP](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Windows-x64.zip) | Extract the entire folder, open `Sentinel.exe` and select [Start Sentinel](#desktop-start). |
| Linux host (optional) | [Sentinel v1.1.9 deployment ZIP](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Linux-x64.zip) | Extract the ZIP, build with [Docker Compose](#linux-compose) and open Dashboard in a browser. |
| Android phone | [CamFlow v1.2.0 APK](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/camflow-v1.2.0/CamFlow-v1.2.0.apk) | [Install CamFlow](#sec34) and [pair with the PC](#camera-pairing). |

The Windows ZIP and Android APK require neither Linux nor Docker. [Get the source](#sec32) only if you plan to run from the repository.

### Project Structure 📂

```
Sentinel/
│
├── server.py                     # Program entry point (starts Flask, initializes runtime environment, launches threads)
├── README.md                     # Project documentation
├── CamFlow_UserGuide.md          # Android user guide
├── requirements.txt              # Dependency installation list
├── Dockerfile                    # Linux service image
├── compose.yaml                  # Ports, data mount and shutdown policy
├── .env.example                  # Host configuration example
├── deploy/                       # Container dependencies and administrator command
├── version.properties            # Shared version metadata for PC, Android, and documentation
├── Sentinel.cmd                  # First-run setup and graphical launcher generation
├── Sentinel.exe                  # Locally generated Windows launcher (ignored by Git)
├── sentinel_desktop.py           # Desktop window and service controls
├── .gitignore                    # Git ignore rules
├── LICENSE                       # MIT License
│
├── app/                          # Main application package
│   │
│   ├── __init__.py               # Package initialization
│   │
│   ├── ai/                       # AI-related modules (optional)
│   │   ├── ai_ark.py             # Vision model interface implementation (replaceable)
│   │   ├── ai_monitor_worker.py  # AI monitoring thread (SLEEP/OBSERVE state machine)
│   │   ├── ai_store.py           # AI event writing and persistence
│   │   ├── motion_trigger.py     # Low-cost motion detection module
│   │   └── __init__.py
│   │
│   ├── config/                   # Configuration management module
│   │   ├── config.json           # Automatically generated after saving in Dashboard
│   │   ├── config_store.py       # Configuration validation and read/write logic
│   │   └── __init__.py
│   │
│   ├── core/                     # Core runtime modules
│   │   ├── auth.py               # Administrator sessions and device pairing
│   │   ├── camflow.py            # Pairing QR, phone status and frame ordering
│   │   ├── frame_buffer.py       # Latest frame cache (system data sharing center)
│   │   ├── logger.py             # Logging initialization
│   │   ├── runtime.py            # Global runtime state management
│   │   ├── upload_stats.py       # Upload statistics
│   │   └── __init__.py
│   │
│   ├── net/                      # Networking modules
│   │   ├── lan.py                # LAN addresses for the desktop, Dashboard and pairing QR code
│   │   ├── net_discovery.py      # Retained experimental LAN module (not enabled by the default workflow)
│   │   └── __init__.py
│   │
│   ├── recorder/                 # Video recording module
│   │   ├── storage.py            # Registered recording retention and disk protection
│   │   ├── recorder.py           # Video writing logic
│   │   ├── recorder_worker.py    # Recording thread controller
│   │   └── __init__.py
│   │
│   └── web/                      # Web interface and API layer
│       ├── webapp.py             # Flask routes and APIs
│       ├── upload_diagnostics.py # Upload timing and request correlation
│       ├── __init__.py
│       │
│       ├── static/               # Frontend static assets
│       │   ├── access.js          # Login, access state and camera pairing
│       │   ├── dashboard.js
│       │   └── style.css
│       │
│       └── templates/            # HTML templates
│           └── dashboard.html
│
├── PhoneCamSender/               # Android client source code (Android Studio project)
│   ├── app/                      # Android application module
│   ├── gradle/                   # Gradle configuration
│   ├── build.gradle.kts
│   ├── settings.gradle.kts
│   ├── ...
│   ├── CamFlow-v1.1.2.apk        # Previous Android client
│   └── CamFlow-v1.2.0.apk        # Current Android package
│
├── assets/                       # Images used in README
│   ├── camflow-live.png          # Camera screen
│   ├── camflow-pair.png
│   ├── camflow-settings.png
│   ├── camflow-dark.png
│   ├── app_main_page.jpg
│   ├── app_setting_page.jpg
│   └── app_failed_hint.jpg
│
├── log/                          # Runtime log directory (empty at first run)
│   ├── server.log                # System runtime log
│   └── ai_events.jsonl           # AI event records
│
└── recordings/                   # Video and snapshot output directory (empty at first run)
    ├── snapshots/
    └── videos/
```

---

<a id="sec31"></a>

### 3.1. Environment Requirements [⌃](#top)

| Component | Requirements |
|---|---|
| [Windows desktop](#windows-install) | Windows 10 or 11 x64 with Microsoft Edge WebView2 Runtime. The ZIP includes Python. For the source launcher, install Python 3.12. |
| Command-line server | Windows, macOS or Linux with Python 3.9 or later. |
| [Linux host](#linux-compose) (optional) | Ubuntu 24.04 x86_64 with Docker Engine and the Compose plugin. Python runs inside the container. |
| CamFlow | Android 8.0 or later with camera access. Connect the phone and PC to the same trusted LAN. |

---

<a id="sec32"></a>

### 3.2. Obtain the Project Source Code [⌃](#top)

Run the following commands in a terminal.

```bash
git clone https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring.git
cd CCTV-Smartphone-AI-Monitoring
```

---

<a id="sec33"></a>

### 3.3. PC-side Deployment [⌃](#top)

Go directly to [Windows Desktop](#windows-install) or the optional [Linux host setup](#linux-compose). Steps 3.3.1 and 3.3.2 cover the command-line server.

#### 3.3.1. Create a Virtual Environment (Recommended)

> Windows System

```bash
python -m venv venv            # Create virtual environment
venv\Scripts\activate          # Activate virtual environment
```

> macOS / Linux System

```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3.3.2. Install Dependencies

```bash
pip install -r requirements.txt
```

The dependency list includes:

```
flask>=2.2                     # Web service
numpy>=1.23                    # Image data processing
opencv-python>=4.8             # Image decoding and video writing
volcengine-python-sdk[ark]     # AI module dependency
```

<a id="windows-install"></a>

#### 3.3.3. Windows Desktop

**Windows x64 package**　Extract [Sentinel v1.1.9](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Windows-x64.zip) to a new folder. Keep `Sentinel.exe` and `_internal` together. Double-click the EXE to [start the service](#desktop-start). When upgrading, close the previous version first and [reuse the data directory](#sec52) to keep settings and pairings.

**From source**　Install Python 3.12 and double-click [Sentinel.cmd](Sentinel.cmd) in the project root. Accept the first-run prompt to prepare `.venv` and install the desktop dependencies. Setup also generates **Sentinel.exe** with the camera icon in the project root. After setup, double-click this EXE to open Sentinel without a command window. If dependencies are missing, the launcher prompts you to run Sentinel.cmd again.

**Desktop shortcut** — Right-click **Sentinel.exe** and select **Send to → Desktop (create shortcut)**. On Windows 11, choose **Show more options** first if needed. Keep the source launcher alongside `.venv` and the source files. Recreate the shortcut if you move the folder.

If the runtime is missing, install [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) and reopen Sentinel.

<details>
<summary>Build a Windows x64 package from source (optional)</summary>

Run these PowerShell commands from the project root with a separate Windows x64 Python 3.12 environment.

```powershell
python -m venv .local-validation\desktop-build-env
$buildPython = ".\.local-validation\desktop-build-env\Scripts\python.exe"
& $buildPython -m pip install -r requirements-desktop-build.txt
.\build_desktop.ps1 -Python $buildPython
```

Open `Sentinel.exe` from the new `.local-validation\desktop-build-*\dist\Sentinel\` folder. If you move the app, move that entire folder together.

</details>

---

<a id="linux-compose"></a>

#### 3.3.4. Linux Host (Docker Compose, Optional)

Run Sentinel on an always-on Linux host. Your phone can keep uploading when your everyday PC is off, and you can manage Sentinel from a browser on the same LAN. This setup targets one instance on Ubuntu 24.04 x86_64 with [Docker Engine and the Compose plugin](https://docs.docker.com/engine/install/ubuntu/). ARM, vendor NAS packages and public Internet access are outside this setup.

Extract the [Sentinel v1.1.9 deployment ZIP](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Linux-x64.zip), including hidden files, or use the [project source](#sec32). Open the folder containing `compose.yaml` and run these commands once as a non-root user with Docker access. The first build requires internet access.

```bash
docker compose version
ip -4 addr
id -u
id -g
cp -n .env.example .env
mkdir -m 700 sentinel-data
```

Edit `.env` to match your network and account.

| Setting | Example | How to choose |
| --- | --- | --- |
| `SENTINEL_LAN_IP` | `192.168.1.20` | Required. Use the host interface reachable from the phone in the 10.x, 172.16–31.x or 192.168.x private ranges. Avoid Docker bridges and VPNs. |
| `SENTINEL_PORT` | `8888` | An available TCP port on the host. The default is `8000`. The container always listens on `8000`. |
| `SENTINEL_UID`, `SENTINEL_GID` | `1000`, `1000` | Enter the results of `id -u` and `id -g` respectively. This account needs read and write access to `sentinel-data`. |
| `TZ` | `Asia/Shanghai` | Used for log timestamps and media filenames. Media date filters use the browser’s local time. |

```bash
docker compose up -d --build
docker compose ps
docker compose exec sentinel python admin.py
```

Compose builds the image from your checkout. The last command creates the first administrator token in the running container and displays it once in your terminal. Store it securely. Regular container logs do not contain the token. Skip this command if you already have an administrator. To replace a lost token, run `docker compose exec sentinel python admin.py --reset` on the host. This invalidates the previous token, administrator sessions and unused pairing codes. Paired phones stay registered.

Continue to [Dashboard and pairing](#linux-start). Use a trusted LAN only, restrict access on the host and router, and keep the HTTP port off the public Internet. Thanks to [@COCONUTwwater for the original Docker proposal in PR #1](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/pull/1).

---

<a id="sec34"></a>

### 3.4. Android-side Deployment [⌃](#top)

**Compatibility**　[CamFlow v1.2.0](PhoneCamSender/CamFlow-v1.2.0.apk) works with Sentinel v1.1.9 on both Windows and Linux. Phones already running v1.2.0 need no update. Update an older app in place to keep its pairing and capture preferences. CamFlow v1.1.2 can still upload images without phone status reports. Earlier unauthenticated clients cannot upload.

The Android application CamFlow is responsible for camera capture and image upload.  
The application source code is located in the repository path:

```
PhoneCamSender/
```

The precompiled APK file is located at:

```
PhoneCamSender/CamFlow-v1.2.0.apk
```

#### 3.4.1. Quick Installation via APK (Recommended)

1. Download the [CamFlow v1.2.0 APK](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/camflow-v1.2.0/CamFlow-v1.2.0.apk) on the phone or transfer the APK from `PhoneCamSender/`.
2. Open the APK and allow installation from the trusted source if prompted. Choose **Update** if CamFlow is already installed.
3. Open CamFlow and follow the [pairing instructions](CamFlow_UserGuide.md#camera-pairing). If the phone shows **Ready**, check the saved address before starting the camera.

#### 3.4.2. Build and Install via Android Studio (Optional)

For developers who want to debug or modify features, the app can be built from source:

1. Open Android Studio;

2. Open the project directory: `Sentinel/PhoneCamSender`;

3. Connect an Android device;

4. Wait for Gradle synchronization to complete, then run the project.

> 📘 For detailed Android-side functionality and usage instructions, please refer to **[CamFlow User Guide](CamFlow_UserGuide.md)**.

<a id="sec4"></a>

---

## 4. Run the Project [⌃](#top)

> Start Sentinel on the PC, pair CamFlow, enable **Ingest** in Dashboard and tap **Start camera** on the phone. Ingest and recording start switched off.

---

<a id="sec41"></a>

### 4.1. Start the PC Side (Server + Dashboard) [⌃](#top)

<a id="desktop-start"></a>

#### 4.1.1. Windows Desktop

1. Open **Sentinel.exe** in the extracted folder or use its shortcut. If running from source, first [set up the launcher](#windows-install). Click **Start Sentinel**.
2. On first use, click **Show token**, save the token, and enter it in the access panel at the top of Dashboard. Click **I saved the token** to dismiss the token panel.
3. Follow the [camera pairing steps](#camera-pairing), enable **Ingest** and tap **Start camera** on the phone.
4. Click **Stop Sentinel** to finish the current recording and stop the service. Minimizing keeps it running. Closing the window while the service is running asks whether to stop and exit.

#### 4.1.2. Command Line and Browser

From the project root, run:

```bash
python server.py
```

Open the **Dashboard** address printed in the terminal on the PC. The terminal displays the administrator token on first startup. Other devices on the same network can open the **LAN Web** address in a browser. For the phone app, use the address labeled **CamFlow**.

---

<a id="linux-start"></a>

#### 4.1.3. Access and Control on Linux

1. After [first setup](#linux-compose), open `http://192.168.1.20:8888/` in your browser using your host IP and published port. Sign in through the top access panel and select **Add CamFlow**.
2. Scan the QR code or type the same address shown at the top, `192.168.1.20:8888`, and the pairing code. Keep the host address stable. After an IP or port change, apply the settings with `docker compose up -d` and pair again under **Settings → Pair with another PC** on the phone.
3. After every service start, select **Enable Ingest** and tap **Start camera** on the phone. Start recording separately if needed. [Default and privacy modes](#privacy-mode) apply to visitors.
4. Select **Shutdown** in Dashboard or run `docker compose stop` on the host. Wait for the last recording to close and the service to exit before [backup or upgrade](#linux-backup). Automatic restart is off. Run `docker compose up -d` after shutdown or a host reboot.

**Troubleshooting**　Open `http://192.168.1.20:8888/ping` on the phone and look for `OK`. On timeout, check the LAN, Wi-Fi isolation, firewall and port availability. Use `docker compose config` to check the effective IP and port. Shell variables can override `.env`. If the container exits, run `docker compose logs --tail=50 sentinel`. For mount or permission errors, check the folder, UID/GID and free space before changing any data.

---

<a id="sec42"></a>

### 4.2. Start CamFlow (Android App) [⌃](#top)

#### 4.2.1. Connect to Sentinel

1. Join the same trusted network as the PC. Start Sentinel and sign in as administrator.
2. Select **Add CamFlow**. In CamFlow, tap **Scan QR code** or type the **CamFlow** address beside the Dashboard subtitle (for example, `192.168.1.10:8000`) and the eight-character code.
3. Confirm the address and **Device name**, then tap **Pair with PC**. The connection is saved automatically. A paired phone opens at **Ready**.

**Check connection** tests reachability. To replace a saved connection, use **Settings → Pair with another PC**. See [Pairing](CamFlow_UserGuide.md#camera-pairing).

#### 4.2.2. Start and stop

1. On the PC select **Enable Ingest**. On the phone select **Start camera** and allow camera access. **Streaming** appears after Sentinel accepts a frame.
2. Check the angle in **Live View**. **Switch camera** changes lenses. **Hide preview** and **Show preview** affect the phone display only.
3. To keep sending while switching apps or locking the phone, turn on **Background mode** and allow notifications. By default, leaving CamFlow stops capture. Returning after a stop requires **Start camera**.
4. Select **Stop camera** or use **Stop** in the notification. The PC keeps its own Ingest, recording and AI settings.

See [Background mode](CamFlow_UserGuide.md#background-mode) and [Upload diagnostics](CamFlow_UserGuide.md#upload-diagnostics).

---

<a id="sec43"></a>

### 4.3. Dashboard Guide [⌃](#top)

> Dashboard uses `dashboard.html`, `access.js`, `dashboard.js` and `style.css`; data and access checks come from backend APIs. The controls below require administrator login. Visitors only receive the viewing access described in [Viewing modes](#privacy-mode).
---

#### 4.3.1. Page Structure

The layout of the Dashboard is divided into three sections: top bar + left monitoring panel + right settings panel.

- **Top Bar**
  - Title: `Sentinel System Dashboard` and subtitle: `Vision Monitoring & Risk Detection System`
  - **Access panel** is collapsed on load and after sign-in. Expand it to sign in, remember this device, log out or manage paired cameras.
  - **CamFlow** next to the subtitle shows the server address to enter on the phone when LAN access is available.
  - Button: `Shutdown` (administrator only)
- **Left Panel**
  - `Live View`: real-time video preview + quick control buttons
  - `Monitor Status`: system status summary + `Logs`: system logs
- **Right Panel**
  - `Settings`: all configurable parameter input fields
  - `AI Monitoring`: AI module switches and configuration
  - `Apply / Save / Load`: configuration application and persistence

> The divider between panels is draggable, allowing adjustment of the display ratio;  
> Click the `Collapse` button to hide the right-side Settings panel and enlarge the Live View area.  
> Click `Expand Settings` to the left of `Shutdown` to reopen the panel. In a narrow desktop window, Settings appears below the monitoring area.

---

#### 4.3.2. Live View Section

The latest frame uploaded from the mobile device enters the PC-side FrameBuffer, and the browser continuously refreshes the display in Live View via `/stream` using MJPEG.

① Display Logic

The video shown in Live View depends on whether CamFlow is uploading frames and whether PC-side Ingest (allowing `/upload` to write into FrameBuffer) is enabled.

- **When Ingest is OFF**: displays `Ingest OFF - enable in dashboard`;
- **When Ingest is ON but no frame has been received yet**: displays `Waiting for frames...`.

---

② Core Button Area

Below Live View, there are three buttons. All are OFF by default:  
`Enable Ingest`, `Start Recording`, `Snapshot`.

1. **Enable / Disable Ingest**
   - Function: controls whether the server accepts image uploads from CamFlow;
   - Feature: when clicking `Disable Ingest`, the preview immediately returns to placeholder state, allowing easy observation of data flow;
   - Usage: click to toggle `Ingest` ON/OFF.

2. **Start / Stop Recording**
   - Function: controls whether the recording thread writes FrameBuffer data into segmented video files;
   - Feature: recording and preview functions are independent. Recording only requires `Ingest` to be ON;
   - Output path structure: `recordings/videos/YYYYMMDD/<cam_name>_YYYYMMDD_HHMMSS.mp4`; XVID/MJPG fallback files use `.avi`;
   - Usage: click to toggle `Recording` ON/OFF.

3. **Snapshot**
   - Function: saves the current frame as an image.
   - Output path structure: `recordings/snapshots/YYYYMMDD/snapshot_YYYYMMDD_HHMMSS.jpg`, configurable in Settings;
   - Usage: click to trigger screenshot.

---

#### 4.3.3. Monitor Status Section

`Monitor Status` is an area that aggregates system runtime information and refreshes dynamically according to current system settings.

The table below provides a structured explanation of core fields:

| Field | Format | Meaning | Usage & Troubleshooting |
|------|----------|------|----------------|
| **Ingest** | Boolean (ON / OFF) | Whether camera uploads are being accepted | If OFF, `/upload` will be rejected. If no video appears, check this first |
| **Recording** | Boolean (ON / OFF) | Whether video recording is currently active | If ON but no file is generated → check `Output Root`, codec, or recording thread |
| **Last frame age** | Number (seconds) | Time since the last successfully written frame | Should remain at small fractions of a second. If continuously increasing → upload interrupted or rejected |
| **Upload FPS** | Number (frames/sec) | Estimated upload frame rate | Close to 0 → CamFlow not uploading or Ingest is OFF |
| **Stream FPS** | Number (frames/sec) | Browser MJPEG refresh rate | Reduce if browser lags; too high increases CPU usage |
| **JPEG Quality** | Number (0–100) | Preview image compression quality | Higher quality = clearer image but higher load; high quality + high FPS may cause performance pressure |
| **Frame stale after (sec)** | Seconds | Mark the image stale after no new frames | Default 5; range 1–120. |
| **Pause recording after no frames (sec)** | Seconds | Close the current recording segment after a gap | Default 5; range 1–300. |
| **Resume recording after camera returns** | Automatic / Manual | Open a new segment on recovery, or stop until manually started | Default Automatic. |
| **Record FPS** | Number (frames/sec) | Recording frame rate | Too high increases disk pressure; too low results in choppy video |
| **Segment Seconds** | Number (seconds) | Video segmentation duration | Reduce if files become too large; too small generates many files |
| **Recording file** | String (file path) | Current video file being written | If `Recording = ON` but empty → recording thread not functioning properly |
| **Rec elapsed** | Time string (HH:MM:SS) | Duration of current recording session | If not increasing → recording not actually started |
| **Seg remaining** | Number (seconds) | Remaining time for current segment | Abnormal jumps → time configuration or segmentation logic error |
| **Upload counts** | Structured counter fields | Upload result statistics | Increases when Ingest is ON; contains multiple subfields |

---

#### Upload counts Field Breakdown:

| Subfield | Meaning | Normal Trend | Abnormal Explanation |
|--------|------|----------|----------|
| **200_ok** | Successful upload and write count | Should continuously increase | If not increasing, no valid uploads |
| **400_missing_image** | Request missing `image` field | Should remain 0 | Client field name error |
| **400_decode_failed** | Data received but failed to decode | Should remain 0 | Data corruption or non-JPEG content |
| **503_ingest_disabled** | Rejected uploads due to Ingest OFF | Increases when `Ingest = OFF` | Ingest not enabled |

---

#### 4.3.4. Logs Section

Below `Monitor Status`, there is a collapsible Logs area used to view real-time server runtime logs.

- Collapsed by default; click the `Logs` row to expand;
- Logs are read from `log/server.log` (generated during project runtime);
- When the system encounters issues, open the Logs section to inspect runtime information.

> Note: Logs only display the most recent 50 entries.  
> To review earlier logs, open the `log/server.log` file directly to view the complete content.

---

#### 4.3.5. Settings Section

The right-side Settings panel contains system parameter input fields and configuration buttons.  
When modifying system configuration, parameters must first be adjusted in the Settings area and then applied to the system.

① Settings Fields

The table below explains configuration options available in the Dashboard.  
> It is recommended to understand the “purpose” and “recommended range rationale” before modifying parameters to avoid performance or stability issues.

| Configuration | Format | Purpose | Recommended Range |
|------|----------|------|--------------|
| **Viewing mode** | Default / Privacy | Controls visitor access | See [viewing modes](#privacy-mode); changing this setting persists configuration even with Autosave off. |
| **Stream FPS** | Number (frames/sec) | Controls MJPEG refresh rate in browser | Recommended 8–15. Too high increases CPU and bandwidth usage; below 5 causes noticeable lag. |
| **JPEG Quality** | Number | Controls JPEG compression quality | Recommended 60–80. Too low causes blur; too high significantly increases CPU load at high FPS. |
| **Record FPS** | Number (frames/sec) | Controls recording frame rate | Recommended 10–15. Too high increases disk pressure and file size; below 8 reduces smoothness. |
| **Segment Secs** | Number (seconds) | Controls video segmentation duration | Recommended 60–3600. Too large creates huge files; too small creates many fragments. |
| **Output Root** | String (file path) | Video and snapshot output directory | Recommended default `recordings`; avoid system root directories or unauthorized paths. |
| **Cam Name** | String (identifier) | Camera identifier written into filenames | Recommended simple identifiers (e.g., `phone1`); avoid spaces or special characters. |
| **Codec** | String (FourCC) | Video encoding format: `mp4v` / `XVID` / `MJPG` / `avc1` | `mp4v` is the recommended Windows default. The recorder falls back to XVID/MJPG if needed. `avc1` requires an H.264/OpenH264 library compatible with the installed OpenCV build. |
| **Autosave** | Boolean (true / false) | Whether to automatically write to `config.json` after clicking Apply | Recommended enabled during development; disable during frequent experimentation to avoid overwriting configurations. |

---

> Note: Parameter modifications do not take effect automatically.  
> Changes must be applied using the buttons below.  
> It is recommended to stop current system tasks before applying new parameters to ensure full effect.

② AI Monitoring Section

Under default configuration, the AI module is disabled.  
To enable it, click the `Enable` button on the right side of the AI Monitoring panel.  
Once enabled, AI settings and status sections will appear on the Dashboard.

For detailed information, refer to [4.4. AI Monitoring Features](#sec44).

③ Application Buttons

- Difference between Apply / Save / Load

  - **Apply**
    - Submits current input parameters to backend `/api/config` and immediately updates runtime configuration.
    - If parameters are invalid (out of range / wrong type), the backend will reject and return an error message.

  - **Save**
    - Writes the current configuration to local file (`app/config/config.json`).

  - **Load**
    - Loads `config.json` from disk and refreshes the page form.

> - On first system startup, a pre-filled configuration set is used;  
> - To customize system configuration, modify parameters in the Settings panel and click `Apply`;  
> - (If `Autosave` is not enabled) click `Save` to persist configuration locally;  
> - Later, click `Load` to reload saved configuration into the form without re-entering values.

---

<a id="recording-storage"></a>

##### 4.3.5.1. Recording Retention and Disk Protection

| Setting | Default | Behavior |
| --- | --- | --- |
| `record_cleanup_enabled` | false | Explicit administrator confirmation enables permanent deletion of registered completed recordings |
| `record_retention_days` | 7 | Expired recordings are removed first |
| `record_max_storage_gb` | 20 GiB | Remove oldest completed recordings when over quota |
| `record_min_free_gb` | 1 GiB | Stop/reject recording when disk space is low; display the reason in Dashboard |

Cleanup only touches completed recordings registered by this version under the current Output Root's `videos` directory. It excludes active segments, snapshots, unregistered historical files and manually placed files, and refuses symlinks or Windows junctions. Deletion bypasses the recycle bin. Unregistered files still consume disk space and need separate management. Periodic quota enforcement is not a hard disk quota; an active segment can temporarily exceed it. Changing the output directory leaves previous directories for manual management.

Adjust these fields in Settings and click **Apply** as an administrator; enabling cleanup requires confirmation of permanent deletion.

---

#### 4.3.6. Shutdown

> ⚠️ This is the “terminate service” button.  
> The top `Shutdown` button triggers the system shutdown procedure: stop recording, disable ingest, stop the Python service, and attempt to close the page.

---

<a id="admin-access"></a>

#### 4.3.7. Administrator Access and Token Recovery

Expand the top access panel and enter the token shown on first desktop or command-line startup. For Linux containers, [issue or reset the token](#linux-compose) on the host. The panel starts collapsed and closes after sign-in.

By default, an administrator session lasts up to 8 hours. On a trusted device, reopen the access panel after signing in and select **Remember this device for 30 days** to stay signed in when reopening the same browser or desktop app. Select **Stop remembering this device** to turn this off, or **Log out** to end the session immediately. Resetting the administrator token ends all administrator sessions.

If you lose the token, stop Sentinel and select **Reset administrator token** in the desktop window. For a command-line installation, stop the service and run `python server.py --reset-admin-token` with the same data directory. Save the replacement token. Paired cameras can continue using their existing credentials.

<a id="privacy-mode"></a>

#### 4.3.8. Default and Privacy Viewing Modes

| Mode / identity | Permission |
| --- | --- |
| Default-mode visitor | Live view and basic status only |
| Privacy-mode visitor | Login page only; video and status require administrator login |
| Administrator | Configuration, recording, snapshots, logs, AI events, shutdown and device management |
| Paired CamFlow | Uploads frames and reports its own status without management permissions |

Select **Viewing mode** and click **Apply**. Changing the mode saves the current configuration even with Autosave off. Privacy mode stops existing anonymous streams; it cannot recall images already viewed or saved.

Authentication does not encrypt transport. Default HTTP is for trusted LANs, not direct public exposure; configure HTTPS for untrusted networks. Cloud AI sends sampled images to the selected model provider.

<a id="camera-pairing"></a>

#### 4.3.9. Camera Pairing and Revocation

1. Open **Administrator → Add CamFlow**. The QR code contains the LAN address and a one-use code. The countdown starts at five minutes. Generating another code invalidates the previous one.
2. If **QR address** appears, select the PC address reachable from the phone and use the newly generated code. You can also enter the address and code manually. [Pair the phone](CamFlow_UserGuide.md#camera-pairing) and check the name in the device list. Keep the administrator token on the PC.
3. **Revoke** blocks this phone's uploads and status reports. **Forget this PC** removes only the phone's local credential. Pair again to resume.

Android Keystore protects the credential for the saved server address. The credential is excluded from backups. Sentinel stores only a device-token hash.

> If the phone shows **Ready** but the administrator list is empty, check the PC's [data directory](#sec52). Each directory has its own pairings. Pair again when using a new directory and enable **Ingest** after each service start. See [connection checks](CamFlow_UserGuide.md#connection-check).

<a id="device-status"></a>

##### 4.3.9.1. Camera Status in the Administrator Panel

The status line below **Live View** identifies the phone whose frame was last accepted. Expand **Administrator** to see each paired device's lens, screen, battery and charging state, background setting, app version, last contact, last frame, received frame rate and dimensions. Visitors cannot see device details.

| Status | What to check |
|---|---|
| Paired · No active session | Start the camera on the phone. Pairing alone does not establish that it is online. |
| Live · Screen off | Frames are arriving while the phone reports its screen is off. |
| Online · No new frames | Status reports are arriving. Check the camera and the [frame freshness threshold](#frame-freshness). |
| Ingest off | Select **Enable Ingest** to accept frames. |
| Device details unavailable | The phone uses an older client or its last report is over 35 seconds old. Images may still arrive. |
| Last contact lost | Neither a frame nor a report arrived in the last 35 seconds. Check the phone and connection. |
| Stopped | The phone reported the end of its session. Start again on the phone. |

All phones share one stream for Live View, recording and AI. An alert appears when different phones send frames within ten seconds. Stop the other phones to keep a single source.

---

<a id="frame-freshness"></a>

#### 4.3.10. Frame Freshness and Recording Recovery

Below Live View, the page identifies live frames, waiting for frames, Ingest off, or stale frames. By default, 5 seconds without a new frame marks the image stale; the stream itself also overlays STALE on the old image. Fresh uploads automatically restore live state. Failed status requests show that the server is unavailable rather than labeling an old image live. Snapshots require a fresh frame.

Configure **Frame stale after (sec)** and **Pause recording after no frames (sec)** independently in Settings, then click Apply. By default, recording closes its current segment after a 5-second gap and waits. With **Resume recording after camera returns** set to Automatic, fresh frames start a new segment; Manual stops recording until Start Recording is pressed. No old image is recorded when Ingest is off or no frame exists. Disk protection and manual Stop do not automatically restart recording.

Within the threshold, the latest frame is still written at Record FPS. The recording does not fill the entire outage with a still image; segments before and after recovery remain separate files.

<a id="shared-stream"></a>

#### 4.3.11. Multiple Viewers and Shared Encoding

Browsers viewing the same feed reuse the JPEG for the same frame and JPEG Quality. New frames, image-state transitions or quality changes refresh the encoded result. Stream FPS still controls each connection's send rate, and each viewer still consumes bandwidth. Encoding uses a separate lock and does not hold the upload frame-buffer lock.

<a id="media-library"></a>

#### 4.3.12. Browse and Download Recordings and Snapshots

After administrator login, expand **Recordings & Snapshots** on the left. Select Recordings or Snapshots, click Refresh, and use Previous / Next for pages of up to 25 items. The list shows filenames, modification times, sizes and Download links, newest modified first. No deletion controls are provided.

Use **Start date** and **End date** to filter by the file's **Modified** date in your local time zone. Either date can be left blank, and both selected dates include the whole day. Changing either date or clicking **Clear filter** returns to the first page. Matching files are still listed newest first, with the same download links.

Only recordings and snapshots under the current Output Root that follow the system's filename rules are listed, including matching historical files. The active recording segment is hidden and cannot be downloaded; refresh after it closes. Downloads require administrator login; visitors and paired phones cannot access them. Symbolic links and Windows junctions are rejected.

Changing Output Root switches the browser to that directory; old directories remain on disk. Cleanup may remove a listed file before download, in which case refresh the list. Listing a historical file does not register it for automatic cleanup.

---

<a id="desktop-appearance"></a>

#### 4.3.13. Desktop Appearance

Use **Appearance** in the desktop toolbar to switch between **Default · Light**, **Default · Dark**, and **Windows XP · Luna Blue**. Sentinel remembers the selected theme. The live view and current sign-in stay open while you switch. [The light appearance is shown in Figure 1](#top).

<p align="center">
  <img src="assets/desktop-dark.png" alt="Sentinel running in the default dark theme with live video and AI results" width="88%">
</p>

<p align="center"><em>Default · Dark</em></p>

<p align="center">
  <img src="assets/desktop-luna.png" alt="Sentinel running in Windows XP Luna Blue with live video and AI results" width="88%">
</p>

<p align="center"><em>Windows XP · Luna Blue</em></p>

---

<a id="sec44"></a>

### 4.4. AI Monitoring Features (Optional Feature) [⌃](#top)

> The AI module is an **optional enhancement module**:  
> Even without configuring any API Key, the system can fully operate basic functions such as **video upload / live preview / recording / snapshot / logs**.

Sentinel’s AI module adopts an event-driven **layered trigger-based visual cognition architecture**.  
Instead of performing inference on every frame, the system uses lightweight motion detection, a dual-state machine control mechanism, and structured event management to achieve **lower-cost** long-term intelligent monitoring.

The modular design supports pluggable models, structured output contracts, and system decoupling, ensuring scalability, interpretability, and maintainability.

---

#### AI Module Main Workflow Framework (From Frame to Dashboard)

```
┌─────────────────────────────────────────────────────────────────────┐
│                            Data Input Layer                    
│  CamFlow → POST /upload → FrameBuffer (Latest Frame Cache)  
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                Lightweight Motion Trigger Layer (Cost Reduction)    
│  - Compute frame difference ratio                            
│  - If motion_ratio > threshold                                
│  - Trigger frequency controlled by Motion Min Interval        
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼ If triggered, STATE: SLEEP → OBSERVE
┌─────────────────────────────────────────────────────────────────────┐
│                     AI State Machine Control Layer            
│    STATE ∈ { SLEEP, OBSERVE }                                
│  SLEEP:                                                       
│    - Only runs motion trigger                                 
│    - Does not call model                                      
│  OBSERVE:                                                     
│    - Calls model every AI Interval                            
│    - Manages dwell timing                                     
│    - Calculates event_duration                                
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Vision Model Interface Layer              
│  - Construct Prompt (Role + Scene + Session + Extra)         
│  - Compress JPEG (AI JPEG Quality)                            
│  - Call third-party vision model API                          
│  - Receive JSON output                                        
│  - Perform Output Contract validation                         
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                 Event Lifecycle Management Layer              
│  - dwell ≥ threshold → confirmed                              
│  - No target ≥ End Grace → end event                          
│  - Write to ai_events.jsonl                                   
│  - Update AI runtime status                                   
└──────────────────────────────┬──────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Visualization & Display Layer            
│  - /api/ai_status                                             
│  - Display current AI Result                                  
│  - Display Info: Times, Metrics                               
│  - Display History List                                       
└─────────────────────────────────────────────────────────────────────┘
```

---

<a id="sec45"></a>

### 4.5. Dashboard AI Module Guide [⌃](#top)

> When the Dashboard page is first opened, the AI module is disabled by default.  
> Click the `Enable` button on the right side of the AI Monitoring panel to activate the AI module.

The AI module on the Dashboard consists of two parts:

- AI Settings (Configuration Area): determines whether AI is enabled, call frequency, thresholds, etc.;
- AI Status (Information Area): displays state machine status, health status, and AI monitoring history.

---

#### 4.5.1. AI Settings Fields

It is recommended to understand the purpose of each parameter before enabling the AI module, in order to control model call sensitivity and reasonably tune for different scenarios.

| Configuration | Format | Purpose | Recommended Value |
|--------|----------|------|----------|
| **Provider** | Select option | Selects the active visual model platform | Ark, OpenAI, Gemini, DashScope, SiliconFlow, or OpenAI-compatible / Local. |
| **Model ID** | String (model ID) | Specifies the generic visual model ID | Use a vision-capable model ID; Ark can be left empty to fall back to Legacy Ark Model. |
| **Provider Hint** | Auto hint | Shows the default Base URL, key source, and model guidance for the selected Provider | Updates automatically when the Provider changes to reduce configuration mistakes. |
| **Base URL** | String (endpoint URL) | Custom third-party / local model service URL | Can be left empty for built-in Providers; usually required for `openai_compatible`. |
| **Provider API Key** | String (key) | Generic model service credential | Must be obtained from the provider. See [4.6. Third-party Model Integration](#sec46). |
| **Timeout (sec)** | Number (seconds) | Timeout for one model request | Allowed range: 5–120 seconds; default: 30 seconds. |
| **Legacy Ark Model** | String (model ID) | Backward-compatible Ark / Volcengine model field | Used when Model ID is empty. Existing configurations may contain a retired model, so enter an available model in Model ID. |
| **Legacy Ark API Key** | String (key) | Backward-compatible Ark / Volcengine API Key | Used as an Ark fallback only when the generic Provider API Key is empty. |
| **OBSERVE Interval (sec)** | Number (seconds) | Minimum interval between model calls in OBSERVE state | Recommended 2–3 seconds. Too small increases token consumption. |
| **Dwell Threshold (sec)** | Number (seconds) | Duration a target must persist before confirming an event | Recommended 3–5 seconds. Increasing reduces occasional false positives. |
| **End Grace (sec)** | Number (seconds) | Delay before ending event after target disappears | Recommended 2–3 seconds to avoid interruption due to brief occlusion. |
| **AI JPEG Quality** | Number (50–95) | JPEG compression quality sent to model | Recommended 75–90. Too high increases bandwidth and encoding cost. |
| **Motion Threshold (ratio)** | Decimal (ratio) | Frame change ratio threshold for motion detection | Recommended 0.1–0.3. Lower values increase sensitivity; raise if AI triggers too frequently. |
| **Motion Min Interval (sec)** | Number (seconds) | Minimum time between motion triggers | Recommended 1–3 seconds to prevent excessive triggering. |
| **Prompt Template (Role)** | Long text (role definition) | Defines model role and output format specification | Recommend explicitly requiring “JSON-only output”. |
| **Scene Profile (Long-term)** | Long text (long-term context) | Provides fixed environmental background description | Describe camera position, scene type, etc. |
| **Session Focus (Short-term)** | Long text (temporary focus) | Temporary monitoring objective | Example: “Focus on whether strangers enter the area.” |
| **Extra Prompt / Rules** | Long text (additional rules) | Additional output format, language, or risk evaluation rules | Can specify output language or restrict fields. |

> Parameters usually require tuning according to lighting conditions, camera angle, and target types.  
> After modification, observe 1–2 complete event cycles before evaluating effectiveness.

---

① Detailed Explanation of Text-type Parameters (Recommended Reading)

> The following four fields belong to Prompt engineering parameters and directly affect model output structure and semantic understanding.

- Prompt Template (Role): defines the model’s role and output structure.

Example:

```
You are a video surveillance assistant. You will receive a monitoring image and background information. Only output a JSON object including whether a person is present, number of people, activity, risk level, and a brief summary.
```

- Scene Profile (Long-term): provides long-term fixed background context to help the model determine what is considered “abnormal”.

Example:

```
Home scenario: the camera faces the living room.
Office scenario: the camera faces the workspace area. Multiple people during working hours are normal.
```

- Session Focus (Short-term): temporary task configuration that can change according to short-term requirements.

Example:

```
Currently focus on whether children approach the balcony area.
```

- Extra Prompt / Rules: supplementary output and language constraints.

Example:

```
Use Chinese for the summary.
If uncertain, keep has_person=false.
```

---

② Output Contract and Automatic Structure Constraint Mechanism

To ensure stable parsing of model outputs in the Dashboard, the backend implements an **Output Contract mechanism**.

> Regardless of how the task is described in the Prompt Template, the model’s final output must conform to the predefined JSON structure required by the system.

---

#### 4.5.2. AI Status Section

This area visualizes the runtime status of the backend AI state machine in real time.

① Status Header

Located at the top of the AI Status panel, displaying the current state machine runtime status:

```
┌────────────────────────┬──────────────────┬─────────────────┬──────────────────────┐
| STATE: SLEEP / OBSERVE | Event: evt_xxxxx | Dwell: Yes / No | Health: Fine / Error |
└────────────────────────┴──────────────────┴─────────────────┴──────────────────────┘
```

| Field | Format | Meaning |
|--------|----------|------|
| STATE | SLEEP / OBSERVE | Indicates whether AI is currently active |
| Event | String (evt_xxxxx) | Current active event ID |
| Dwell | Yes / No | Whether dwell confirmation threshold has been reached |
| Health | Fine / Error | Whether the most recent model call succeeded |

- Model Info shows the current Provider, client type, model ID, Base URL, whether the API Key is configured, request timeout, and a `Ready` / `Needs ...` configuration status.

- State Machine Description

🔹 SLEEP: only runs traditional vision algorithms; does not call the vision model; low resource consumption.

🔹 OBSERVE: periodically calls the vision model, analyzes structured fields, and performs event recording.

---

② Last AI Result

> To stabilize output structure, the system enforces an Output Contract mechanism.  
> The model must output a JSON object containing at least the following fields:

```
{
  "has_person": bool,
  "person_count": int,
  "activity": str,
  "risk_level": "info|warn|critical",
  "confidence": float,
  "summary": str
}
```

After structured extraction, the Dashboard presents a human-readable format (example):

```
Person: No | Count: 0 | Activity: unknown | Risk: info | Conf: 99%
Summary: This indoor CCTV scene contains no people...
```

| Field | JSON Key | Format | Description |
|--------|----------|------|------|
| Person | has_person | Boolean (Yes / No) | Whether a person is detected |
| Count | person_count | Number | Number of people |
| Activity | activity | String | Behavior description |
| Risk | risk_level | info / warn / critical | Risk level |
| Conf | confidence | 0–100% | Model confidence |
| Summary | summary | String | Natural language summary |

The system includes Output Contract safeguards.  
If the model response is incomplete, it will be processed to ensure the Dashboard always receives valid output.

---

③ Time Information (Times)

Calculates runtime timing information for the event monitoring module (example):

```
Last trigger: 2026-02-24 01:48:37 (2m ago)
Last AI call: 2026-02-24 01:51:05 (6s ago)
Event start:  2026-02-24 01:48:37 (2m ago)
```

| Field | Meaning |
|--------|----------|
| Last trigger | Most recent motion trigger time |
| Last AI call | Most recent model call time |
| Event start | Start time of current event |

---

④ Event Metrics (Metrics) (Example)

```
Person present (acc): 115.0 s
Event duration: 153.9 s
```

| Metric | Meaning |
|--------|----------|
| Person present (acc) | Accumulated time a person was confirmed present during event |
| Event duration | Total duration of the current event |

Note: Only after dwell_confirmed (confirmed persistent presence) does the system begin accumulating effective person presence time.

---

⑤ Raw JSON Output

Below Metrics, there is a collapsible Raw JSON section used to view the latest original JSON output from the model.

- Collapsed by default; click `Raw JSON` to expand.

Useful for debugging Prompt configuration and checking field completeness.

---

⑥ History List

When the system runs for the first time, this section is empty.  
After an event ends, it is written into `log/ai_events.jsonl` and displayed in chronological order on the page (example):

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

> Note: The History List only displays the most recent 20 records.  
> To review earlier entries, open `log/ai_events.jsonl` directly to view the complete content.

---

<a id="sec46"></a>

### 4.6. Third-party Model Integration [⌃](#top)

Sentinel's AI module now uses a switchable visual model Provider architecture. You can switch to OpenAI, Gemini, DashScope, SiliconFlow, or other third-party / local visual model services that expose an OpenAI-compatible API through configuration.

> Model switching can be completed through the Dashboard configuration panel, `app/config/config.json`, environment variables, or code defaults. The Dashboard can edit Provider / Model / Base URL / API Key / Timeout and display the currently effective model information.

---

#### 4.6.1. Module Structure

The model replacement capability is implemented by the following files:

| File | Purpose |
|------|---------|
| `app/ai/vision_client.py` | Unified visual model client entry point. Handles Provider resolution, client creation, and OpenAI-compatible requests. |
| `app/ai/ai_ark.py` | Existing Ark visual model client, kept for backward compatibility. |
| `app/ai/ai_monitor_worker.py` | AI monitoring worker. Creates the current model client through `create_vision_client()`. |
| `app/config/config_store.py` | Adds and validates general model configuration fields. |
| `app/web/webapp.py` | Adds sanitized `model_info` to `/api/ai/status`. |
| `app/web/templates/dashboard.html` | Adds Provider configuration fields to AI Settings and the Model Info block to the AI Status area. |
| `app/web/static/dashboard.js` | Loads and submits Provider configuration, then renders the current model information and configuration completeness state. |

The AI model call chain is:

```text
Config source (Dashboard / config.json / env) -> ConfigStore -> resolve_provider_settings() -> create_vision_client()
                                                              |- ArkVisionClient
                                                              `- OpenAICompatibleVisionClient
Visual frame FrameBuffer -> analyze_frame(frame) -> JSON result -> AI EventStore / Dashboard
```

The AI worker only depends on the unified `analyze_frame()` method, so adding more providers later does not require major changes to the state machine.

---

#### 4.6.2. Supported Providers

Built-in Providers currently include:

| Provider | Type | Default Base URL | Description |
|----------|------|------------------|-------------|
| `ark` | Native Ark client | `https://ark.cn-beijing.volces.com/api/v3` | Keeps the existing Volcengine Ark integration. |
| `openai` | OpenAI-compatible | `https://api.openai.com/v1` | For OpenAI Chat Completions vision models. |
| `gemini` | OpenAI-compatible | `https://generativelanguage.googleapis.com/v1beta/openai` | For Gemini's OpenAI-compatible interface. |
| `dashscope` | OpenAI-compatible | `https://dashscope.aliyuncs.com/compatible-mode/v1` | For Alibaba Cloud Model Studio / Qwen compatible mode. |
| `siliconflow` | OpenAI-compatible | `https://api.siliconflow.cn/v1` | For SiliconFlow compatible mode. |
| `openai_compatible` | OpenAI-compatible | None | For custom compatible APIs or local model gateways. |

> Whether image input is supported depends on the selected model itself. Make sure `ai_model` points to a vision-capable model.

---

#### 4.6.3. Configuration Fields

The following general fields were added:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `ai_provider` | string | `ark` | Current model provider. |
| `ai_model` | string | empty | General model ID. If Provider is Ark and this field is empty, the system falls back to `ark_model`. |
| `ai_base_url` | string | empty | Custom model service base URL. Some built-in Providers have default Base URLs. |
| `ai_api_key` | string | empty | General model API Key. If empty, the system tries environment variables. |
| `ai_request_timeout_sec` | integer | `30` | Model request timeout, allowed range 5 to 120 seconds. |

For backward compatibility, these Ark fields are still supported:

| Field | Description |
|-------|-------------|
| `ark_model` | Ark / Volcengine model ID. |
| `ark_api_key` | Ark / Volcengine API Key. |

When `ai_provider = "ark"`, model selection priority is:

```text
AI_MODEL environment variable
  > ai_model
  > ark_model
```

API Key priority is:

```text
AI_API_KEY environment variable
  > ai_api_key
  > ARK_API_KEY environment variable
  > ark_api_key
```

---

#### 4.6.4. Environment Variables

Environment variables can temporarily override configuration files, which is useful for local tests or deployments.

General environment variables:

| Environment Variable | Description |
|----------------------|-------------|
| `AI_PROVIDER` | Overrides `ai_provider`. |
| `AI_MODEL` | Overrides `ai_model`. |
| `AI_BASE_URL` | Overrides `ai_base_url`. |
| `AI_API_KEY` | Overrides `ai_api_key`. |

Provider-specific environment variables:

| Provider | Environment Variables |
|----------|-----------------------|
| `ark` | `ARK_API_KEY` |
| `openai` | `OPENAI_API_KEY` |
| `gemini` | `GEMINI_API_KEY` / `GOOGLE_API_KEY` |
| `dashscope` | `DASHSCOPE_API_KEY` / `QWEN_API_KEY` |
| `siliconflow` | `SILICONFLOW_API_KEY` |

---

#### 4.6.5. Use an Ark / Volcengine Model

Activate a vision-capable model in the Ark console first. In Dashboard, select **Ark / Volcengine** and enter the following settings:

```json
{
  "ai_provider": "ark",
  "ai_model": "doubao-seed-2-0-mini-260428",
  "ai_base_url": "https://ark.cn-beijing.volces.com/api/v3",
  "ai_api_key": "YOUR_ARK_API_KEY"
}
```

Click **Apply**, then **Save**. In **AI Status → Model Info**, check that Model shows the selected model. A successful AI result confirms that the service can process the camera frame.

The earlier example, `doubao-seed-2-0-mini-260215`, stopped service on October 22, 2026. The example above uses its recommended replacement. Check model availability in the console when configuring an installation. [Official model deprecation notice](https://docs.volcengine.com/docs/ark/model-deprecation-notice?lang=zh)

You can also use environment variables:

```powershell
$env:AI_PROVIDER = "ark"
$env:AI_MODEL = "doubao-seed-2-0-mini-260428"
$env:ARK_API_KEY = "YOUR_ARK_API_KEY"
```

`AI_MODEL` takes priority over Dashboard's **Model ID**, which takes priority over **Legacy Ark Model**. If the old model still appears in Model Info, check those fields. If your account uses a custom inference endpoint, enter its available `ep-…` ID in Model ID.

For `InvalidEndpoint.ClosedEndpoint`, check model retirement and endpoint status in the Ark console. Activate the replacement model and update Model ID, then click **Apply** and **Save**.

---

#### 4.6.6. Use an OpenAI Vision Model

Configuration example:

```json
{
  "ai_provider": "openai",
  "ai_model": "gpt-4o-mini",
  "ai_api_key": "YOUR_OPENAI_API_KEY"
}
```

Environment variable example:

```powershell
$env:AI_PROVIDER = "openai"
$env:AI_MODEL = "gpt-4o-mini"
$env:OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"
```

The system automatically uses:

```text
https://api.openai.com/v1/chat/completions
```

---

#### 4.6.7. Use Gemini OpenAI-compatible API

Configuration example:

```json
{
  "ai_provider": "gemini",
  "ai_model": "gemini-2.5-flash",
  "ai_api_key": "YOUR_GEMINI_API_KEY"
}
```

Environment variable example:

```powershell
$env:AI_PROVIDER = "gemini"
$env:AI_MODEL = "gemini-2.5-flash"
$env:GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

The system automatically uses:

```text
https://generativelanguage.googleapis.com/v1beta/openai/chat/completions
```

---

#### 4.6.8. Use DashScope / Qwen Compatible Mode

Configuration example:

```json
{
  "ai_provider": "dashscope",
  "ai_model": "qwen-vl-plus",
  "ai_api_key": "YOUR_DASHSCOPE_API_KEY"
}
```

Environment variable example:

```powershell
$env:AI_PROVIDER = "dashscope"
$env:AI_MODEL = "qwen-vl-plus"
$env:DASHSCOPE_API_KEY = "YOUR_DASHSCOPE_API_KEY"
```

The system automatically uses:

```text
https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
```

---

#### 4.6.9. Use a Custom OpenAI-compatible Service

For a third-party relay service, local model gateway, or self-hosted compatible service, use:

```json
{
  "ai_provider": "openai_compatible",
  "ai_model": "your-vision-model",
  "ai_base_url": "http://127.0.0.1:9000/v1",
  "ai_api_key": "YOUR_API_KEY"
}
```

The final request URL is automatically resolved to:

```text
http://127.0.0.1:9000/v1/chat/completions
```

If `ai_base_url` already points to the full endpoint:

```json
{
  "ai_base_url": "http://127.0.0.1:9000/v1/chat/completions"
}
```

The system uses that endpoint directly and does not append the path again.

---

#### 4.6.10. Current Model Info in Dashboard

The AI Status area in Dashboard now includes a `Model Info` block showing the effective backend model settings.

Example:

```text
Status:   Ready
Provider: openai
Client:   openai_compatible
Model:    gpt-4o-mini
Base URL: https://api.openai.com/v1
API Key:  configured
Timeout:  30s
```

Field description:

| Item | Description |
|------|-------------|
| `Status` | Configuration completeness state, usually `Ready` or `Needs model / API key / base URL`. |
| `Provider` | Current model platform. |
| `Client` | Actual backend client type. |
| `Model` | Current model ID. |
| `Base URL` | Current request base URL. |
| `API Key` | Shows only whether a key is configured. The real key is never returned. |
| `Timeout` | Request timeout. |

If the API Key is missing, Dashboard shows:

```text
Status: Needs API key
API Key: missing
```

In this state, AI model calls will not work, but basic video upload, preview, recording, and snapshot functions are not affected.

---

#### 4.6.11. Model Output Format

Regardless of the Provider, model output must be parseable as one JSON object.

The current system expects these fields:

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

Field description:

| Field | Type | Description |
|-------|------|-------------|
| `has_person` | boolean | Whether a person appears in the frame. |
| `person_count` | number or null | Number of people. |
| `activity` | string | Activity state, such as `passing` / `standing` / `lingering` / `unknown`. |
| `risk_level` | string | Suggested values: `info` / `warn` / `critical`. |
| `summary` | string | Short description. |
| `confidence` | number | Confidence score from 0 to 1. |

If some fields are missing, the system tries to fill defaults. For stable behavior, it is still recommended to require the model to output only JSON in the prompt:

```text
Only output one JSON object. Do not output markdown or extra explanations.
```

---

<a id="sec5"></a>

## 5. Version Information & Notes [⌃](#top)

<a id="sec51"></a>

### 5.1. System Version [⌃](#top)

The Sentinel system consists of **PC-side service program + Web Dashboard + Android CamFlow client**.  
The current version information is as follows:

- **Sentinel (PC + Dashboard) Version**: v1.1.9
- **CamFlow (Android) Version**: v1.2.0
- **Documentation Version**: v1.1.9
- **Last Updated**: 2027-01-01

The Dashboard footer shows the current PC version. Use **CamFlow v1.2.0** for [phone status](#device-status) and ordered uploads.

---

<a id="sec52"></a>

### 5.2. Data Locations [⌃](#top)

| Entry point | Default data folder |
| --- | --- |
| Windows desktop | `%LOCALAPPDATA%\Sentinel` |
| `python server.py` | Project root |
| Docker Compose | Host `./sentinel-data` → container `/data`. See [backup and restore](#linux-backup). |

Each data folder has its own settings, administrator token, paired devices, logs and default `recordings` directory. Both Windows launchers share the same default folder. Upgrading the Windows package leaves these data in place.

To switch from `server.py` to the desktop app, stop the old service first. To keep your pairings, use `--data-dir` with the original project root containing `app\config`. For example, open PowerShell in the extracted `Sentinel` folder and run the following command.

```powershell
.\Sentinel.exe --data-dir "C:\Projects\CCTV-Smartphone-AI-Monitoring"
```

You can also append the arguments to the EXE path in the shortcut’s **Target** field. Quote paths containing spaces. `Sentinel.cmd` accepts the same options. A relative **Output Root** starts in the data folder. Absolute paths stay unchanged.

Use `--port 8001` to change the port and update the address on the phone. Using `--host 127.0.0.1` limits access to the PC and prevents phones from connecting over the LAN.

---

<a id="linux-backup"></a>

#### 5.2.1. Linux Backup, Upgrade and Restore

The container runs with `--data-dir /data`. The entire folder maps to `./sentinel-data` on the host. It contains settings, the administrator token hash and pairings in `app/config`, logs in `log`, and videos, the recording index and snapshots in `recordings` by default. Keep **Output Root** relative. Check any old absolute paths and external media separately before upgrading, as they may fall outside the mount.

**Offline backup**　Save your settings in Dashboard. Run the following commands from the project root, checking that the service has stopped before archiving. Keep the archive private because it contains sensitive settings and images.

```bash
docker compose stop
docker compose ps -a
umask 077
tar -czf "../sentinel-$(date +%Y%m%d-%H%M%S).tar.gz" .env sentinel-data
```

**Upgrade**　Keep `.env` and `sentinel-data`, update the deployment files or source and run `docker compose up -d --build`. Sign in with your existing token and check your paired devices and [recordings and snapshots](#media-library). Phones can reuse their pairing at the same address.

**Restore**　Stop the old instance. Use a newly extracted deployment ZIP or a fresh checkout with no existing `.env` or `sentinel-data`. From its root, run `tar -xzf ../sentinel-YYYYMMDD-HHMMSS.tar.gz` using your archive name. Check folder ownership, permissions, host IP and port before running `docker compose up -d --build`. Restoring also restores access as of the backup date. Revoke any devices removed since the backup again. If you changed the administrator token after the backup, reset it again.

---

<a id="sec53"></a>

### 5.3. Version Updates [⌃](#top)

Sentinel v1.1.9 adds optional [Docker Compose deployment on a Linux host](#linux-compose), improves the pairing QR display and prevents rapid snapshots from overwriting each other.

See the [update log in Issue #2](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/issues/2) for the full version history.

---

<a id="sec54"></a>

### 5.4. Usage & License [⌃](#top)

Sentinel is released under the **MIT License**.

Copyright © 2026 Suzuran0y

- This project is intended for **learning, research, and technical validation** purposes and is a prototype system.
- If deploying the current version in a real production or commercial environment, you must implement additional measures:
  - Deployment-specific access controls beyond the built-in authentication
  - Transmission encryption
  - Log desensitization and privacy compliance policies
  - Stability and resource limitation mechanisms

> Note: CamFlow involves image data capture and transmission.  
> Ensure compliance with local laws and obtain appropriate authorization before use.

---

<a id="CR"></a>

**Community Recognition ⭐**

<p align="center">

<table align="center">
<tr>

<td align="center" width="33.33%">

<a href="https://github.com/ruanyf/weekly">
  <img src="https://github.com/ruanyf.png" width="115"/>
</a>

<br>

<b>ruanyf</b><br>
<sub><a href="https://github.com/ruanyf/weekly/blob/master/docs/issue-388.md">Weekly #388</a></sub>

</td>

<td align="center" width="33.33%">

<a href="https://space.bilibili.com/67079745">
  <img src="https://i0.hdslb.com/bfs/face/8a70069e1dc9ab89c1d688c2cefd3596864315ea.jpg" width="115"/>
</a>

<br>

<b>xuanli199</b><br>
<sub><a href="https://www.bilibili.com/video/BV1srwxzMEdn/">Tech Review #93</a></sub>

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

<a id="stars"></a>

### Star History [⌃](#top)

[![Star History Chart](https://api.star-history.com/svg?repos=suzuran0y/CCTV-Smartphone-AI-Monitoring&type=Date)](https://star-history.com/#suzuran0y/CCTV-Smartphone-AI-Monitoring&Date)
