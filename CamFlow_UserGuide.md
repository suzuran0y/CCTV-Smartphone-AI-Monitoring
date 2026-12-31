<a id="top"></a>

# CamFlow User Guide

[![Version](https://img.shields.io/badge/version-v1.2.0-black)](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/issues/2)
[![Android](https://img.shields.io/badge/Android-8.0%2B-green)](#sec13)
[![Sentinel](https://img.shields.io/badge/Sentinel-v1.1.9-blue)](README.md)
[![Protocol](https://img.shields.io/badge/CamFlow-protocol%201-orange)](#sec42)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](#sec54)
<br>
[🇺🇸 English](CamFlow_UserGuide.md) | [🇨🇳 中文](CamFlow_UserGuide_CN.md)

CamFlow turns an Android phone into a camera for [Sentinel](README.md). Choose a lens and control capture on the phone. Use the PC for live viewing, recording, snapshots and AI analysis.

<p align="center">
  <img src="assets/camflow-pair.png" width="29%" alt="Pair with Sentinel">
  &nbsp;&nbsp;
  <img src="assets/camflow-live.png" width="29%" alt="CamFlow streaming">
  &nbsp;&nbsp;
  <img src="assets/camflow-settings.png" width="29%" alt="CamFlow settings">
  <br>
  <b>Figure 1 - Pairing, capture and settings</b>
</p>

> **Quick start**　[Install CamFlow](#sec13) → [Pair with the PC](#camera-pairing) → Enable **Ingest** on the PC → Tap **Start camera** on the phone. Enable [Background mode](#background-mode) before locking the screen if you want capture to continue.

---

## Contents

- [1. Project Overview](#sec1)
  - [1.1. How CamFlow Works](#sec11)
  - [1.2. Main Controls](#sec12)
  - [1.3. Installation and Upgrades](#sec13)
- [2. Using CamFlow](#sec2)
  - [2.1. Opening the App](#sec21)
  - [2.2. Connecting to the PC](#sec22)
  - [2.3. Capture Settings and Diagnostics](#sec23)
  - [2.4. Everyday Use and Background Mode](#sec24)
- [3. Frequently Asked Questions](#sec3)
- [4. Developer Reference](#sec4)
  - [4.1. Architecture](#sec41)
  - [4.2. API and Compatibility](#sec42)
- [5. Version Information and Notes](#sec5)
  - [5.1. Version Pairing](#sec51)
  - [5.2. Network and Credentials](#sec52)
  - [5.3. Scope](#sec53)
  - [5.4. License and Usage](#sec54)

---

<a id="sec1"></a>

## 1. Project Overview [⌃](#top)

<a id="sec11"></a>

### 1.1. How CamFlow Works [⌃](#top)

Connect the phone and PC to the same trusted network. CamFlow saves the PC address and device credential after pairing. Start each new session on the phone. If capture is already running in the background, opening CamFlow returns to that session.

You can pair multiple phones. They share one stream. The latest accepted frame feeds the preview, recorder and AI, so use one phone at a time for a consistent view.

<a id="sec12"></a>

### 1.2. Main Controls [⌃](#top)

| Control | Purpose |
|---|---|
| **Start camera / Stop camera** | Start or stop capture and uploads on this phone. |
| **Switch camera** | Select the front or rear camera before or during capture. |
| **Hide preview / Show preview** | Hide or restore the picture on the phone only. |
| **Background mode** | Keep capturing after switching apps, going Home or turning the screen off. Off by default. |
| **Settings** | Change PCs, forget a pairing or adjust capture settings. |
| **Show diagnostics** | Expand the measurements below the preview to investigate upload problems. |

<a id="sec13"></a>

### 1.3. Installation and Upgrades [⌃](#top)

1. [Start Sentinel](README.md#sec41) on the PC. On Windows x64, download [Sentinel v1.1.9](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/sentinel-v1.1.9/Sentinel-v1.1.9-Windows-x64.zip) and follow the [Windows setup instructions](README.md#windows-install). For an always-on Linux host, follow the [Docker Compose setup](README.md#linux-compose).
2. On Android 8.0 or later, download [CamFlow v1.2.0](https://github.com/suzuran0y/CCTV-Smartphone-AI-Monitoring/releases/download/camflow-v1.2.0/CamFlow-v1.2.0.apk) or copy the [bundled APK](PhoneCamSender/CamFlow-v1.2.0.apk) from the repository. Open the APK and allow installation only from a trusted source.
3. Install over v1.1.2 to retain the pairing and all three capture preferences. Check the source if Android reports a signing mismatch. Uninstalling removes the local credential.

To build from source, open [PhoneCamSender](PhoneCamSender/) in Android Studio, wait for Gradle sync, select a device and run the app module.

---

<a id="sec2"></a>

## 2. Using CamFlow [⌃](#top)

<a id="sec21"></a>

### 2.1. Opening the App [⌃](#top)

The first launch opens **Pair with Sentinel**. A saved local credential takes you to **Ready**. The camera screen shows your device and PC address, the preview, controls, frame size and upload rate, background setting and diagnostics. The app follows the system light or dark theme.

During capture, **Stop camera** stays at the bottom, including in **Settings**. Scroll for additional controls on small screens or in landscape.

<a id="sec22"></a>

### 2.2. Connecting to the PC [⌃](#top)

<a id="camera-pairing"></a>

#### 2.2.1. QR and Manual Pairing

Connect the phone and PC to the same trusted LAN. Use the **CamFlow** address on your Dashboard. These Android emulator screenshots use the photograph from [Figure 1 in Sentinel](README.md#top) for the preview. The address and device name are examples.

1. On Dashboard, open **Administrator** and select **Add CamFlow**. If **QR address** appears, select the PC address reachable from the phone. Changing it generates a new code. Only the latest QR code and its eight-character code are valid, for five minutes and one pairing.
2. Tap **Scan QR code**, grant camera access and point the phone at the QR code. Scanning runs locally and fills in the address and code.
3. For manual pairing, enter the address beside the Dashboard subtitle in **PC address**, for example `192.168.1.10:8000`, and fill in **One-use code**. The default port is 8000. Include the scheme and port for HTTPS.

   For a [Linux host](README.md#linux-start), **PC address** is the host LAN IP and published port, for example `192.168.1.20:8888`. Check the same address after scanning. Pair again after changing the IP or port.
4. Verify the address and choose a recognizable **Device name**, such as `Front door`. Tap **Pair with PC**. The app saves the pairing and returns to Ready.

Once the phone shows **Ready**, select **Enable Ingest** on the PC and tap **Start camera** on the phone. Check that **Streaming** appears and the picture moves in **Live View**. When you restart Sentinel, enable Ingest again.

> **Check connection** checks whether the PC responds. If a code expires, keep the address and name and enter a fresh code. Keep pairing codes private. Only enter the administrator token on the PC.

#### 2.2.2. Changing or Removing a Connection

- **Pair with another PC**　Confirm stopping capture first. A successful pairing replaces the old connection. If it fails, use **Back** to return to the saved PC.
- **Forget this PC**　Stop capture and remove the local credential. The device entry stays on the PC.
- **Revoke**　An administrator can block this device's uploads and status reports on the PC. Pair again to restore access.

<a id="sec23"></a>

### 2.3. Capture Settings and Diagnostics [⌃](#top)

<a id="resolution-preference"></a>

#### 2.3.1. Choosing a Capture Profile

Open **Settings → Capture profile**. Choose a preset or adjust each control, then tap **Apply settings**. New installations use **Balanced**.

| Profile | Resolution preference | Upload interval | JPEG quality | When to use it |
|---|---|---|---|---|
| Battery saver | Low | 500 ms | 35 | Mostly still scenes |
| Balanced | Medium | 250 ms | 55 | Everyday monitoring |
| High detail | High | 120 ms | 75 | Short periods of higher detail. Watch heat and network use. |
| Custom | Selectable | Selectable | Selectable | Independent settings |

**Resolution preference** guides CameraX in choosing a supported output. Two preferences can produce the same size. The home screen shows measured frame dimensions. Changing resolution briefly reconfigures the camera. Interval and quality can be adjusted during capture.

<a id="upload-diagnostics"></a>

#### 2.3.2. Reading Upload Status

The home screen shows the last successful upload and the rate of confirmed frames over the last ten seconds, using the elapsed time for shorter sessions. Tap **Show diagnostics** for details.

| Field | Meaning |
|---|---|
| Accepted / Failed / Dropped | Accepted frames, failed requests and frames skipped because upload slots were full or a newer frame arrived first. |
| Encode / In flight | Latest JPEG encoding time and active uploads. At most two uploads are in flight, with no backlog. |
| ID / JPEG / Network | Request ID, image bytes, network stage and elapsed time for a current or recent request. |
| Server processing | Processing time reported by the PC when available. |

<a id="sec24"></a>

### 2.4. Everyday Use and Background Mode [⌃](#top)

<a id="background-mode"></a>

#### 2.4.1. Continue Uploading with the Screen Off

<table>
<tr>
<td width="68%">

1. Click **Enable Ingest** on the PC. With the phone unlocked, choose a lens, tap **Start camera** and grant camera access.
2. Wait for **Streaming** and verify the composition in **Live View** on the PC. Switching lenses during capture briefly interrupts the picture.
3. Turn on **Background mode**, read the prompt and choose **Allow**. Allow notifications when prompted. The switch is remembered. Starting the camera remains a manual action.
4. Switch apps or press the power button to turn off the display. Check the phone and last frame under [Administrator](README.md#device-status) on the PC. After unlocking, tap the notification to return to CamFlow.
5. Tap **Stop** in the notification or **Stop camera** in the app. You can stop even without a connection. The PC handles recording according to its [gap settings](README.md#frame-freshness).

</td>
<td width="32%" align="center">
<img src="assets/camflow-dark.png" width="95%" alt="Camera in dark mode with Background mode enabled">
<br>
<b>Figure 2 - Background mode</b>
</td>
</tr>
</table>

#### 2.4.2. How Do Preview and Background Controls Differ?

| Action | Phone preview | Upload to PC |
|---|---|---|
| Hide preview | Hidden until Show preview or returning to the app | Continues |
| Leave the app or lock with Background mode off | Off | Stops. Start again manually. |
| Leave the app or turn off the screen with Background mode on | Paused until you return | Continues with a Stop action in the notification |
| Stop camera / Stop | Off | Session ends |

> Keep the phone powered on. After shutdown, a force stop, process termination or a restart, reopen CamFlow and start manually. Battery restrictions, permissions or another app using the camera can interrupt capture. CamFlow never locks the phone for you.

---

<a id="sec3"></a>

## 3. Frequently Asked Questions [⌃](#top)

<a id="known-issues"></a>
<a id="network-quality"></a>

<a id="connection-check"></a>

#### What if scanning the QR code leads to Cannot reach PC?

1. Start the Sentinel service. Match **PC address** to the PC's Wi-Fi or Ethernet address. If **QR address** appears, select the address reachable from the phone and scan again. You can also edit the address manually and keep an unexpired code.
2. Tap **Check connection** or open `http://192.168.1.10:8000/ping` in the phone browser, substituting your PC address and port. This works with Ingest off. If it times out, check network isolation, VPN routing and inbound firewall rules for the running program.
3. Once the PC returns **OK**, confirm the device name and tap **Pair with PC**. For a previously saved connection, use **Settings → Pair with another PC**. Always use the most recent code generated on the PC.

#### Why is there no picture after pairing?

Open **Administrator** and check the device list. The desktop app and `server.py` use different [data directories](README.md#sec52) by default. If the phone is missing, switch back to the original directory or pair with the current service. Enable **Ingest** after each restart.

**Ready** means a connection has been saved. Select **Enable Ingest** on the PC and **Start camera** on the phone. For **Waiting for Ingest**, enable reception and wait for the next check or tap **Retry now**. **Streaming** appears once the PC accepts an image.

#### Why can the phone be online while the picture is stale?

Status reports travel separately from images. Compare **Last seen** with **Last frame**. If reports keep arriving while the frame gets older, check camera access and expand **Show diagnostics**. Older phones running the previous client do not report battery or screen state.

#### What happens when the network drops?

Check Wi-Fi, PC address, port and firewall settings. During **Reconnecting**, retries become less frequent. Only fresh frames are sent when the connection recovers. The session ends after about five minutes without recovery or with reception disabled. Check **Ingest** and start again. Network timeouts preserve pairing.

#### What if notifications are blocked or capture stops when locked?

Allow camera access and notifications in Android app settings. Return to CamFlow and enable **Background mode**. For foreground-only use, keep the app visible and the screen on. If capture still stops, check battery management and the system camera access switch.

#### What should I do if CamFlow asks me to pair again?

Check whether the PC revoked the phone. Select **Add CamFlow** for a fresh code and pair again. If you see **Check PC access**, check the address, access settings and proxy first.

---

<a id="sec4"></a>

## 4. Developer Reference [⌃](#top)

<a id="sec41"></a>

### 4.1. Architecture [⌃](#top)

```text
CamFlow
  CameraX → ImageAnalysis ┬→ Local preview
                          └→ JPEG → POST /upload → Sentinel → Live View / Recorder / AI
  Camera service → POST /api/camflow/status → Administrator
```

A visible user action starts capture. The camera service owns the session, analysis and upload. Preview is rendered only when needed. Background mode uses an Android camera foreground service with an ongoing notification. QR scanning uses the camera temporarily on the pairing page.

<a id="sec42"></a>

### 4.2. API and Compatibility [⌃](#top)

| Endpoint | Purpose |
|---|---|
| `GET /ping` | Reachability check. Returns OK. |
| `GET /api/version` | Advertises camflow_protocol and camflow_capabilities in data. |
| `POST /api/devices/pair` | Exchange code and name for a device credential. |
| `POST /api/camflow/status` | Authenticated start, active, waiting and stop reports. Returns Ingest state and report interval. |
| `POST /upload` | Authenticated multipart upload. The image field carries a JPEG up to 8 MiB. |
| `GET /api/devices` | Administrator device list and status. |
| `GET /api/status` · `GET /stream` | System status and MJPEG preview follow viewing permissions. The camera summary is administrator-only. |

Pairing and status requests include `X-Sentinel-Request: 1`. Uploads and reports use the device's `Authorization: Bearer` credential. Protocol 1 uploads carry `X-CamFlow-Session`, `X-CamFlow-Frame` and the request identifier `X-CamFlow-Upload-ID`. Superseded sessions, duplicate frames and late arrivals cannot replace a newer frame from the same device.

During capture the phone reports roughly every ten seconds. The PC uses its receipt times to assess reports and images separately. Battery and screen details expire after 35 seconds. The administrator controls the frame freshness threshold, which defaults to five seconds.

---

<a id="sec5"></a>

## 5. Version Information and Notes [⌃](#top)

<a id="sec51"></a>

### 5.1. Version Pairing [⌃](#top)

- **CamFlow**　v1.2.0 · Android 8.0+
- **Sentinel**　v1.1.9 · [Dashboard](README.md#sec43)
- **Guide updated**　2027-01-01

CamFlow v1.1.2 can still upload to the updated PC. CamFlow v1.2.0 can pair manually and upload to Sentinel v1.1.7. Update both sides for QR pairing, full phone status and frame ordering.

<a id="sec52"></a>

### 5.2. Network and Credentials [⌃](#top)

Use the default HTTP connection on a trusted LAN. For encrypted transport, configure HTTPS and enter the complete HTTPS address manually. Android Keystore protects the device credential, which is bound to the PC address. Keep tokens, QR codes and unexpired pairing codes out of screenshots.

<a id="sec53"></a>

### 5.3. Scope [⌃](#top)

CamFlow sends images and its own operating status. The PC manages recordings, snapshots and AI. The system uses one shared image stream and captures no audio.

<a id="sec54"></a>

### 5.4. License and Usage [⌃](#top)

CamFlow is available under the MIT License. Use it where you have permission, respect the privacy of people in view and protect recordings and snapshots.

Copyright © 2026 Suzuran0y
