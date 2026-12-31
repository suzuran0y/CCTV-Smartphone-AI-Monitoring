<a id="top"></a>

# CamFlow 使用说明

[![Version](https://img.shields.io/badge/version-v1.2.0-black)](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/issues/2)
[![Android](https://img.shields.io/badge/Android-8.0%2B-green)](#sec13)
[![Sentinel](https://img.shields.io/badge/Sentinel-v1.1.9-blue)](README_CN.md)
[![Protocol](https://img.shields.io/badge/CamFlow-protocol%201-orange)](#sec42)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](#sec54)
<br>
[🇺🇸 English](CamFlow_UserGuide.md) | [🇨🇳 中文](CamFlow_UserGuide_CN.md)

CamFlow 将 Android 手机变成 [Sentinel](README_CN.md) 的摄像头。手机负责选择镜头和控制拍摄，电脑负责实时预览、录像、截图与 AI 分析。

<p align="center">
  <img src="assets/camflow-pair.png" width="29%" alt="Pair with Sentinel">
  &nbsp;&nbsp;
  <img src="assets/camflow-live.png" width="29%" alt="CamFlow streaming">
  &nbsp;&nbsp;
  <img src="assets/camflow-settings.png" width="29%" alt="CamFlow settings">
  <br>
  <b>图 1 - 配对、采集与设置</b>
</p>

> **快速开始**　[安装 CamFlow](#sec13) → [配对 PC](#camera-pairing) → 在 PC 开启 **Ingest** → 在手机点击 **Start camera**。需要锁屏后继续使用时，先开启 [Background mode](#background-mode)。

---

## 目录

- [1. 项目概览](#sec1)
  - [1.1. 工作方式](#sec11)
  - [1.2. 功能概览](#sec12)
  - [1.3. 安装与升级](#sec13)
- [2. 使用流程](#sec2)
  - [2.1. 启动与主界面](#sec21)
  - [2.2. 连接 PC](#sec22)
  - [2.3. 采集设置与诊断](#sec23)
  - [2.4. 日常使用与后台运行](#sec24)
- [3. 常见问题](#sec3)
- [4. 开发者文档](#sec4)
  - [4.1. 运行结构](#sec41)
  - [4.2. 接口与兼容性](#sec42)
- [5. 版本信息与项目说明](#sec5)
  - [5.1. 配套版本](#sec51)
  - [5.2. 网络与凭据](#sec52)
  - [5.3. 使用范围](#sec53)
  - [5.4. 使用与授权说明](#sec54)

---

<a id="sec1"></a>

## 1. 项目概览 [⌃](#top)

<a id="sec11"></a>

### 1.1. 工作方式 [⌃](#top)

手机和 PC 接入同一可信局域网即可使用。配对成功后，CamFlow 记住 PC 地址和设备凭据。每次新开拍摄都由你在手机上发起。已在后台运行时，重新打开应用会回到当前拍摄。

多台设备可以分别配对。它们共用一路画面，PC 按最近收到的有效帧更新预览、录像和 AI 输入。建议一次只开启一台手机。

<a id="sec12"></a>

### 1.2. 功能概览 [⌃](#top)

| 控件 | 用途 |
|---|---|
| **Start camera / Stop camera** | 开始或停止本机拍摄与上传。 |
| **Switch camera** | 在前置和后置摄像头间切换，可在待机或采集过程中操作。 |
| **Hide preview / Show preview** | 只控制手机预览，便于临时遮住本地画面。 |
| **Background mode** | 允许切换应用、回桌面或息屏后继续采集。首次安装默认关闭。 |
| **Settings** | 更换 PC、清除配对或调整采集参数。 |
| **Show diagnostics** | 在画面下方展开运行数据，排查上传问题。 |

<a id="sec13"></a>

### 1.3. 安装与升级 [⌃](#top)

1. 先[启动 Sentinel](README_CN.md#sec41)。Windows x64 用户可下载 [Sentinel v1.1.9 目录包](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Windows-x64.zip)，按 [Windows 部署步骤](README_CN.md#windows-install)操作。使用常开的 Linux 主机时，按 [Docker Compose 部署步骤](README_CN.md#linux-compose)启动服务。
2. 在 Android 8.0 或更高版本的手机上下载 [CamFlow v1.2.0](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/camflow-v1.2.0/CamFlow-v1.2.0.apk)，也可以从仓库复制[配套 APK](PhoneCamSender/CamFlow-v1.2.0.apk)。打开 APK，仅对可信来源允许安装。
3. 从 v1.1.2 升级时直接覆盖安装，保留原配对和三项画质参数。签名不匹配时请先检查安装包来源。卸载会移除本机凭据。

自行构建时，用 Android Studio 打开 [PhoneCamSender](PhoneCamSender/)，等待 Gradle 同步，选择设备后运行 app 模块。

---

<a id="sec2"></a>

## 2. 使用流程 [⌃](#top)

<a id="sec21"></a>

### 2.1. 启动与主界面 [⌃](#top)

首次打开进入 **Pair with Sentinel**。已有有效本地凭据时进入 **Ready**。相机页从上到下依次显示设备名及地址、预览、镜头与显示控制、实测尺寸和上传速率、后台运行与诊断。界面随系统切换浅色与深色。

开始采集后，底部的 **Stop camera** 始终可用。进入应用内的 **Settings** 可以继续采集。小屏或横屏时，上下滑动即可查看其余项目。

<a id="sec22"></a>

### 2.2. 连接 PC [⌃](#top)

<a id="camera-pairing"></a>

#### 2.2.1. 扫码或手动配对

手机与电脑接入同一可信局域网。请使用自己 Dashboard 上显示的 **CamFlow** 地址。本文截图取自 Android 模拟器，预览沿用 [Sentinel 图 1](README_CN.md#top) 的实拍画面，地址与设备名仅作示例。

1. 在 Dashboard 展开 **Administrator**，点击 **Add CamFlow**。若出现 **QR address**，选择手机能访问的 PC 地址。切换地址会生成新码。只有最新的二维码和对应的 8 位配对码有效，5 分钟内可用一次。
2. 手机点击 **Scan QR code**，允许使用摄像头，对准 PC 二维码。扫描在手机上完成，只填入地址和配对码。
3. 手动配对时，在 **PC address** 输入 Dashboard 副标题旁的地址，例如 `192.168.1.10:8000`，再填写 **One-use code**。省略端口时默认使用 8000。使用 HTTPS 时请写明协议和端口。

   使用 [Linux 主机](README_CN.md#linux-start)时，**PC address** 填主机局域网 IP 和发布端口，例如 `192.168.1.20:8888`。扫码后也请核对该地址。更改地址或端口后需重新配对。
4. 核对地址，在 **Device name** 填写容易辨认的名称，例如 `Front door`。点击 **Pair with PC**，成功后自动保存并返回待机页。

手机显示 **Ready** 后，在 PC 点击 **Enable Ingest**，再在手机点击 **Start camera**。确认手机显示 **Streaming**，并在 PC 的 **Live View** 中看到画面更新。每次重启 Sentinel 服务后都要重新开启 Ingest。

> **Check connection** 只检查 PC 是否可达。配对码失效时可保留地址和名称，换用新码重试。二维码和配对码请勿公开，管理员令牌只在 PC 上使用。

#### 2.2.2. 更换或移除连接

- **Pair with another PC**　先确认停止当前采集，成功配对后替换旧连接。若失败，点击 **Back** 可返回原连接。
- **Forget this PC**　停止采集并清除手机上的凭据。设备记录仍保留在 PC。
- **Revoke**　管理员在 PC 撤销该设备的上传和状态上报权限。需要继续使用时重新配对。

<a id="sec23"></a>

### 2.3. 采集设置与诊断 [⌃](#top)

<a id="resolution-preference"></a>

#### 2.3.1. 选择采集档位

进入 **Settings → Capture profile**，选择预设或分别修改三项参数，点击 **Apply settings**。新安装默认采用 **Balanced**。

| 档位 | Resolution preference | 上传间隔 | JPEG 质量 | 适用场景 |
|---|---|---|---|---|
| Battery saver | Low | 500 ms | 35 | 变化较少的画面 |
| Balanced | Medium | 250 ms | 55 | 日常监看 |
| High detail | High | 120 ms | 75 | 短时间观察细节，注意发热与网络占用 |
| Custom | 自选 | 自选 | 自选 | 保留独立参数组合 |

**Resolution preference** 只代表偏好。CameraX 根据设备支持的输出选择尺寸，不同档位可能得到相同结果。主界面显示当前实际图像尺寸。改变分辨率时相机会短暂重新配置，上传间隔和质量可在采集中调整。

<a id="upload-diagnostics"></a>

#### 2.3.2. 查看上传状态

主界面显示最近一次成功上传的时间，以及近 10 秒内 PC 确认接收的平均帧率。刚开始时按已运行时间计算。点击 **Show diagnostics** 展开详细数据。

| 字段 | 含义 |
|---|---|
| Accepted / Failed / Dropped | PC 已接收、请求失败、因并发占满或帧过旧而跳过的数量。 |
| Encode / In flight | 最近一次 JPEG 编码耗时和正在处理的上传数。最多同时两笔，不积压旧帧。 |
| ID / JPEG / Network | 请求编号、图像字节数、当前或最近一次请求的网络阶段和耗时。 |
| Server processing | PC 回传的处理耗时。未收到回执时无法判断。 |

<a id="sec24"></a>

### 2.4. 日常使用与后台运行 [⌃](#top)

<a id="background-mode"></a>

#### 2.4.1. 锁屏后继续上传

<table>
<tr>
<td width="68%">

1. 在 PC 点击 **Enable Ingest**。手机保持解锁，选择前置或后置摄像头，点击 **Start camera** 并允许访问摄像头。
2. 确认手机显示 **Streaming**，在 PC 的 **Live View** 查看实际构图。拍摄中切换镜头时画面会短暂停顿。
3. 打开 **Background mode**，阅读提示并选择 **Allow**。若系统请求通知权限，请允许。以后会记住这个开关，开始拍摄仍需手动操作。
4. 切换到其他应用，或按电源键让屏幕熄灭。在 PC 展开 [Administrator](README_CN.md#device-status) 查看手机状态与最近一帧时间。解锁后点通知可返回 CamFlow。
5. 在通知栏点击 **Stop**，或返回应用点击 **Stop camera**。没有网络时也可以停止。PC 上的录像按[断流处理设置](README_CN.md#frame-freshness)收尾。

</td>
<td width="32%" align="center">
<img src="assets/camflow-dark.png" width="95%" alt="深色界面中的后台运行开关">
<br>
<b>图 2 - 开启后台运行</b>
</td>
</tr>
</table>

#### 2.4.2. 隐藏预览和后台运行有什么区别？

| 操作 | 手机画面 | 向 PC 发送图像 |
|---|---|---|
| Hide preview | 临时隐藏，点 Show preview 恢复 | 继续 |
| 关闭后台运行后离开应用或锁屏 | 关闭 | 停止，返回后手动开始 |
| 开启后台运行后离开应用或息屏 | 暂停绘制，返回后恢复 | 继续，通知栏可停止 |
| Stop camera / Stop | 关闭 | 结束本次采集 |

> 息屏时手机仍须开机。关机、强制停止、系统终止进程或重启后，请重新打开 CamFlow 并手动开始。省电策略、相机权限或其他应用占用摄像头均可能影响采集。应用不会主动锁屏。

---

<a id="sec3"></a>

## 3. 常见问题 [⌃](#top)

<a id="known-issues"></a>
<a id="network-quality"></a>

<a id="connection-check"></a>

#### 扫码后提示 Cannot reach PC，如何排查？

1. 确认 Sentinel 服务已启动。核对手机上的 **PC address** 与 PC 当前 Wi-Fi 或有线网卡的局域网地址。若出现 **QR address**，选择与手机网络相通的地址后重新扫码。也可手动修改地址，保留未过期的配对码。
2. 点击 **Check connection**，或在手机浏览器打开 `http://192.168.1.10:8000/ping`，将示例地址和端口替换成实际值。此步无需开启 Ingest。若超时，检查网络隔离、VPN 路由和防火墙对当前服务程序的入站规则。
3. 返回 **OK** 后，核对设备名，点击 **Pair with PC**。若原来保存了其他连接，从 **Settings → Pair with another PC** 进入。PC 端生成新码后需使用最新的配对码。

#### 已经配对，为什么还没有画面？

先在 PC 展开 **Administrator** 查看设备。桌面版和直接运行 `server.py` 默认使用不同的[数据目录](README_CN.md#sec52)。当前列表里没有这台手机时，请切回原数据目录，或与当前服务重新配对。重启 PC 服务后要重新打开 **Ingest**。

**Ready** 表示已保存连接。先点击 PC 的 **Enable Ingest** 和手机的 **Start camera**。出现 **Waiting for Ingest** 时，开启接收后等待自动检查或点 **Retry now**。只有 PC 接纳图像后才显示 **Streaming**。

#### 为什么 PC 显示在线，画面却没有更新？

手机状态与图像分开传输。对照 **Last seen** 和 **Last frame**。若前者持续更新、后者越来越久，请查看手机相机是否被占用，展开 **Show diagnostics** 查看上传状态。旧版手机没有电量与屏幕报告。

#### 连接中断后如何恢复？

检查 Wi-Fi、PC 地址、端口与防火墙。**Reconnecting** 期间 CamFlow 逐步延长重试间隔，网络恢复后只发送新帧。接收关闭或持续无法恢复约 5 分钟时会结束会话。重新开始前请检查 **Ingest**。普通网络超时不会清除配对。

#### 通知权限被拒绝或锁屏后停止了怎么办？

在系统的应用设置中允许 CamFlow 使用摄像头和发送通知，再回到相机页启用 **Background mode**。只允许前台使用时请保持应用可见、屏幕点亮。若系统仍中断采集，请检查设备的电池管理设置和相机访问开关。

#### 提示重新配对时怎么办？

在 PC 查看设备是否被撤销。进入 **Add CamFlow** 生成新码并重新配对。若提示 **Check PC access**，先核对服务地址、访问权限与代理配置。

---

<a id="sec4"></a>

## 4. 开发者文档 [⌃](#top)

<a id="sec41"></a>

### 4.1. 运行结构 [⌃](#top)

```text
CamFlow
  CameraX → ImageAnalysis ┬→ Local preview
                          └→ JPEG → POST /upload → Sentinel → Live View / Recorder / AI
  Camera service → POST /api/camflow/status → Administrator
```

前台可见时由用户发起拍摄。相机服务管理会话、图像分析与上传。预览只在界面需要时显示。后台运行时使用 Android 相机类型前台服务，并提供持续通知。扫描二维码只在配对页面临时使用相机。

<a id="sec42"></a>

### 4.2. 接口与兼容性 [⌃](#top)

| 接口 | 用途 |
|---|---|
| `GET /ping` | 检查可达性，成功时返回 OK。 |
| `GET /api/version` | 在 data 中声明 camflow_protocol 和 camflow_capabilities。 |
| `POST /api/devices/pair` | 提交 code 和 name，取得本机的设备凭据。 |
| `POST /api/camflow/status` | 设备认证。上报会话开始、运行、等待和停止，返回接收开关和建议间隔。 |
| `POST /upload` | 设备认证。multipart 的 image 字段携带 JPEG，图像上限 8 MiB。 |
| `GET /api/devices` | 管理员查看设备列表与运行状态。 |
| `GET /api/status` · `GET /stream` | 按查看权限提供系统状态和 MJPEG 预览。设备摘要只对管理员返回。 |

手机发起配对和状态请求时携带 `X-Sentinel-Request: 1`。上传和上报使用设备的 `Authorization: Bearer` 凭据。协议 1 在上传时携带 `X-CamFlow-Session`、`X-CamFlow-Frame` 和请求编号 `X-CamFlow-Upload-ID`。同一设备的旧会话、重复帧或迟到帧无法覆盖新画面。

正常采集时约每 10 秒上报一次。PC 以接收时间分别判断状态与图像是否新鲜。状态报告超过 35 秒后不再显示旧电量和屏幕信息。画面过期阈值默认 5 秒，由管理员配置。

---

<a id="sec5"></a>

## 5. 版本信息与项目说明 [⌃](#top)

<a id="sec51"></a>

### 5.1. 配套版本 [⌃](#top)

- **CamFlow**　v1.2.0 · Android 8.0+
- **Sentinel**　v1.1.9 · [Dashboard](README_CN.md#sec43)
- **文档日期**　2027-01-01

CamFlow v1.1.2 仍可向新版 PC 上传图像。新版 CamFlow 与 Sentinel v1.1.7 配合使用时可手动配对和上传图像。两端都更新后可使用扫码配对、完整设备状态和帧序检查。

<a id="sec52"></a>

### 5.2. 网络与凭据 [⌃](#top)

在可信局域网中使用默认 HTTP 连接。需要加密传输时请配置 HTTPS，并在手机手动填写完整的 HTTPS 地址。设备令牌通过 Android Keystore 保护并绑定到 PC 地址。请勿把令牌、二维码或未过期的配对码放进截图。

<a id="sec53"></a>

### 5.3. 使用范围 [⌃](#top)

CamFlow 发送图像与本机运行状态。录像、截图和 AI 分析由 PC 管理。当前使用一路共享画面，不采集音频。

<a id="sec54"></a>

### 5.4. 使用与授权说明 [⌃](#top)

CamFlow 采用 MIT 许可证。请在获得授权的场所使用，尊重被拍摄人员的隐私，并妥善保管录像和截图。

Copyright © 2026 Suzuran0y
