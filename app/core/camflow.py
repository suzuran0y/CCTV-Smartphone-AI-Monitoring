"""Ephemeral CamFlow sessions. All mutations share the device revocation lock."""
from __future__ import annotations

import base64
from collections import deque
from dataclasses import dataclass, field
import json
import re
import time

import cv2

DETAIL_TTL = 35
MAX_SEQUENCE = (1 << 63) - 1
ERRORS = ("network", "camera", "permission", "encoding", "timeout", "ingest_off", "server")


def pairing_qr(address, code):
    if not address or not hasattr(cv2, "QRCodeEncoder_create"):
        return None
    payload = json.dumps({"camflow": 1, "server": "http://" + address, "code": code}, separators=(",", ":"))
    try:
        matrix = cv2.QRCodeEncoder_create().encode(payload)
        padded = cv2.copyMakeBorder(matrix, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=255)
        ok, png = cv2.imencode(".png", cv2.resize(padded, None, fx=6, fy=6, interpolation=cv2.INTER_NEAREST))
        return base64.b64encode(png).decode("ascii") if ok else None
    except cv2.error:
        return None


def positive(value):
    return type(value) is int and 0 < value <= MAX_SEQUENCE


def valid_report(body):
    if not isinstance(body, dict):
        return False
    version, battery = body.get("app"), body.get("battery")
    return (
        positive(body.get("protocol")) and body["protocol"] == 1
        and positive(body.get("session")) and positive(body.get("seq"))
        and body.get("state") in ("starting", "active", "waiting", "stopped")
        and body.get("error") in (None, *ERRORS)
        and isinstance(version, str) and re.fullmatch(r"[0-9][0-9a-zA-Z._-]{0,31}", version)
        and body.get("lens") in ("front", "rear")
        and type(body.get("interactive")) is bool and type(body.get("background")) is bool
        and (battery is None or (type(battery) is int and 0 <= battery <= 100))
        and (body.get("charging") is None or type(body["charging"]) is bool)
    )


@dataclass
class Camera:
    name: str
    session: int = 0
    event: int = 0
    frame: int = 0
    report_at: float | None = None
    frame_at: float | None = None
    size: str | None = None
    details: dict = field(default_factory=dict)
    samples: deque = field(default_factory=lambda: deque(maxlen=512))
    reports: deque = field(default_factory=deque)

    def snapshot(self, now, cfg):
        report_age = None if self.report_at is None else now - self.report_at
        frame_age = None if self.frame_at is None else now - self.frame_at
        last = max(t for t in (self.report_at, self.frame_at) if t is not None)
        stopped = self.details.get("state") == "stopped"
        fresh = report_age is not None and report_age <= DETAIL_TTL
        live = frame_age is not None and frame_age < cfg.get("frame_stale_seconds", 5)
        if stopped:
            status = "stopped"
        elif not cfg.get("ingest_enabled") and now - last <= DETAIL_TTL:
            status = "ingest_off"
        elif live and cfg.get("ingest_enabled"):
            status = "live"
        elif now - last > DETAIL_TTL:
            status = "lost"
        elif fresh:
            status = "online"
        else:
            status = "stale"
        samples = [t for t in self.samples if now - t < 10]
        fps = len(samples) / min(10, max(1, now - self.samples[0])) if samples else 0
        return dict(name=self.name, status=status, last_seen_sec=round(now - last, 1),
                    frame_age_sec=None if frame_age is None else round(frame_age, 1),
                    frame_size=self.size, fps=round(fps, 1),
                    details=self.details if fresh and not stopped else None,
                    error=self.details.get("error") if stopped or fresh else None)


class CameraRegistry:
    def __init__(self, store, clock=time.monotonic):
        self.store, self.clock = store, clock
        self.cameras = {}
        self.source = None

    def forget(self, device):
        self.cameras.pop(device, None)
        if self.source == device:
            self.source = None

    def report(self, device, token, data):
        if not valid_report(data):
            return "invalid_report", 400
        with self.store.lock:
            if not self.store.device_valid(token):
                return "pair_again", 401
            key, name = device
            now = self.clock()
            camera = self.cameras.get(key) or Camera(name)
            while camera.reports and now - camera.reports[0] >= 10:
                camera.reports.popleft()
            if len(camera.reports) >= 30 and data["state"] != "stopped":
                return "slow_down", 429
            session, seq = data["session"], data["seq"]
            if session > camera.session:
                if data["state"] not in ("starting", "stopped"):
                    return "session_required", 409
                camera = Camera(name, session=session, reports=camera.reports)
                if key == self.source:
                    self.source = None
            elif session < camera.session or camera.details.get("state") == "stopped":
                return "session_ended", 409
            elif seq <= camera.event:
                if seq == camera.event and data["state"] == camera.details["state"] == "starting":
                    return None
                return "old_event", 409
            camera.reports.append(now)
            camera.details = {k: data.get(k) for k in (
                "state", "app", "interactive", "background", "battery", "charging", "lens", "error")}
            camera.event, camera.report_at = seq, now
            self.cameras[key] = camera
            return None

    def publish(self, device, token, headers, image, buffer, cfg_store):
        """Check and publish together, after multipart read and JPEG decode."""
        session = headers.get("X-CamFlow-Session")
        sequence = headers.get("X-CamFlow-Frame")
        if session is not None or sequence is not None:
            if not all(re.fullmatch(r"[1-9][0-9]{0,18}", n or "") and positive(int(n))
                       for n in (session, sequence)):
                return "invalid_frame", 400
            session, sequence = int(session), int(sequence)
        with self.store.lock:
            if not self.store.device_valid(token):
                return "pair_again", 401
            if not cfg_store.get_copy().get("ingest_enabled"):
                return "ingest_off", 503
            key, name = device
            camera = self.cameras.get(key) or Camera(name)
            if session is not None:
                if not camera.session:
                    return "session_required", 409
                if session != camera.session or camera.details["state"] == "stopped":
                    return "session_ended", 409
                if sequence <= camera.frame:
                    return "old_frame", 409
            elif camera.session:
                return "session_required", 409
            buffer.set(image)
            camera.frame = sequence or 0
            camera.frame_at = self.clock()
            camera.samples.append(camera.frame_at)
            camera.size = f"{image.shape[1]}×{image.shape[0]}"
            self.cameras[key] = camera
            self.source = key
            return None

    def devices(self, cfg):
        with self.store.lock:
            now = self.clock()
            devices = self.store.devices()
            for item in devices:
                camera = self.cameras.get(item["id"])
                item["camera"] = camera.snapshot(now, cfg) if camera else None
            return devices

    def current(self, cfg):
        with self.store.lock:
            if self.source is None:
                return None
            now = self.clock()
            source = self.cameras[self.source].snapshot(now, cfg)
            source["shared"] = any(k != self.source and c.frame_at is not None and now - c.frame_at < 10
                                   for k, c in self.cameras.items()) and source["status"] == "live"
            return source
