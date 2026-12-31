"""Exercise the Compose service contract over HTTP, including on hosts without Docker."""
import base64
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import socket
import sqlite3
import subprocess
import sys
import time

import cv2
import numpy as np
import pytest
import requests

from app.core.camflow import pairing_qr
from app.net.lan import published_address
from app.version import RELEASE_DATE, SENTINEL_VERSION

ROOT = Path(__file__).resolve().parents[1]
SERVER = [sys.executable, "server.py", "--container", "--data-dir"]
TOKEN_PREFIX = "Administrator token (shown once; store securely): "


@pytest.mark.parametrize("host", ["", "0.0.0.0", "localhost", "127.0.0.1", "::1", "192.168.1.1:8000",
                                  "8.8.8.8", "169.254.1.1", "172.32.0.1", "10.0.0.1/8", "198.18.0.1"])
def test_invalid_lan(host):
    with pytest.raises(ValueError, match="SENTINEL_LAN_IP"):
        published_address(host, "8000")


@pytest.mark.parametrize("port", ["", "0", "0080", "65536", "80:80", "8888-8889", "+8000", "９"])
def test_invalid_port(port):
    with pytest.raises(ValueError, match="SENTINEL_PORT"):
        published_address("10.1.2.3", port)


def test_deployment_fails_before_changing_existing_data(tmp_path):
    env = dict(os.environ, SENTINEL_LAN_IP="172.16.0.8", SENTINEL_PORT="8888")
    data = tmp_path / "data"
    data.mkdir()
    for key in ("SENTINEL_LAN_IP", "SENTINEL_PORT"):
        incomplete = env.copy()
        incomplete.pop(key)
        proc = subprocess.run([*SERVER, data], cwd=ROOT, capture_output=True, env=incomplete, timeout=15)
        assert proc.returncode and key.encode() in proc.stderr and not list(data.iterdir())
    config = data / "app/config/config.json"
    config.parent.mkdir(parents=True)
    config.write_bytes(b"invalid previous config")
    proc = subprocess.run([*SERVER, data, "--host", "127.0.0.1", "--port", "0"], cwd=ROOT,
                          capture_output=True, env=env, timeout=15)
    assert proc.returncode and b"Cannot load configuration" in proc.stderr
    assert config.read_bytes() == b"invalid previous config"
    proc = subprocess.run([*SERVER, config], cwd=ROOT, capture_output=True, env=env, timeout=15)
    assert proc.returncode and b"UID/GID" in proc.stderr and TOKEN_PREFIX.encode() not in proc.stdout


class LocalService:
    """Run the actual container entry point on loopback and simulate only the port mapping."""
    host = "192.168.1.20"
    process = None

    def __init__(self, root):
        self.root = root
        self.data = root / "sentinel-data"
        self.data.mkdir(mode=0o700)
        self.output = root / "console.txt"

    def start(self, port):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            bound = sock.getsockname()[1]
        env = dict(os.environ, SENTINEL_LAN_IP=self.host, SENTINEL_PORT=str(port))
        with self.output.open("ab") as console:
            self.process = subprocess.Popen([*SERVER, self.data, "--host", "127.0.0.1", "--port", str(bound)],
                                            cwd=ROOT, env=env, stdout=console, stderr=console)
        return f"http://127.0.0.1:{bound}"

    def issue(self, *args):
        command = "import sys; from pathlib import Path; from deploy.admin import main; main(Path(sys.argv.pop(1)))"
        return subprocess.run([sys.executable, "-c", command, self.data, *args], cwd=ROOT,
                              capture_output=True, text=True, timeout=15)

    def stopped(self, terminate):
        if terminate:
            self.process.terminate()
        assert self.process.wait(timeout=15) == 0
        return self.output.read_text(errors="replace")

    def close(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.process.wait(timeout=10)


def token_from(result):
    if result.returncode or not result.stdout.startswith(TOKEN_PREFIX):
        pytest.fail("Could not issue the administrator token")
    return result.stdout[len(TOKEN_PREFIX):].strip()


def decode_qr(encoded):
    png = np.frombuffer(base64.b64decode(encoded), dtype=np.uint8)
    image = cv2.imdecode(png, cv2.IMREAD_GRAYSCALE)
    detector = cv2.QRCodeDetector()
    decoded = detector.detectAndDecode(image)[0]
    if not decoded:
        # OpenCV sometimes misses a valid symbol close to the edge of a small PNG.
        padded = cv2.copyMakeBorder(image, 64, 64, 64, 64, cv2.BORDER_CONSTANT, value=255)
        decoded = detector.detectAndDecode(padded)[0]
    return json.loads(decoded)


@pytest.mark.parametrize("address,code", [("192.168.1.20:8888", "56EEB7E8"), ("192.168.1.20:8000", "44889B05")])
def test_pairing_qr_with_small_margin(address, code):
    assert decode_qr(pairing_qr(address, code)) == {"camflow": 1, "server": "http://" + address, "code": code}


def pairing(admin, url, address):
    endpoint = url + "/api/devices/pairing-code"
    info = admin.post(endpoint, json={"address": address}, timeout=5).json()
    assert info["address"] == address and info["addresses"] == [address]
    assert decode_qr(info["qr"]) == {"camflow": 1, "server": "http://" + address, "code": info["code"]}
    assert admin.post(endpoint, json={"address": "172.17.0.2:8000"}, timeout=5).status_code == 400
    return info["code"]


def login(admin, url, token):
    reply = admin.post(url + "/api/auth/login", json={"token": token}, timeout=5)
    assert reply.status_code == 200
    admin.headers["X-CSRF-Token"] = reply.json()["csrf"]


def wait_ready(url, session):
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        try:
            if session.get(url + "/ping", timeout=1).content == b"OK":
                return
        except requests.RequestException:
            pass
        time.sleep(.15)
    pytest.fail("Service did not start")


def check_recordings(data, expected):
    videos = data / "recordings/videos"
    files = [p for p in videos.glob("*/*") if p.suffix in (".mp4", ".avi")]
    assert len(files) == expected
    with closing(sqlite3.connect(videos / ".sentinel-recordings.sqlite3")) as db:
        assert db.execute("SELECT COUNT(*) FROM recordings").fetchone()[0] == expected
    for path in files:
        capture = cv2.VideoCapture(str(path))
        try:
            assert capture.read()[0]
        finally:
            capture.release()


def record(admin, guest, url, device):
    headers = {"Authorization": "Bearer " + device}
    status = dict(protocol=1, session=123, seq=1, app="1.2.0", state="starting", battery=65,
                  charging=False, interactive=False, background=True, lens="rear")
    reply = guest.post(url + "/api/camflow/status", json=status, headers=headers, timeout=5)
    assert reply.json()["ingest_enabled"] is False
    headers.update({"X-CamFlow-Session": "123", "X-CamFlow-Frame": "1"})
    jpg = cv2.imencode(".jpg", np.full((96, 128, 3), 115, np.uint8))[1].tobytes()
    files = {"image": ("phone.jpg", jpg, "image/jpeg")}
    assert guest.post(url + "/upload", files=files, headers=headers, timeout=5).status_code == 503
    assert admin.post(url + "/api/ingest/enable", timeout=5).ok
    assert guest.post(url + "/upload", files=files, headers=headers, timeout=5).ok
    assert admin.get(url + "/api/status", timeout=5).json()["frame_state"] == "live"
    assert admin.post(url + "/api/snapshot", timeout=5).ok
    assert admin.post(url + "/api/record/start", timeout=5).ok
    deadline = time.monotonic() + 4
    while not admin.get(url + "/api/status", timeout=5).json()["recorder_opened"]:
        assert time.monotonic() < deadline, "Video writer did not open"
        time.sleep(.05)
    time.sleep(.3)


def exercise_service(service):
    """Same assertions for the subprocess and the real Linux Compose deployment."""
    data = service.data
    try:
        for run, port in enumerate((8888, 8888, 8000)):
            url = service.start(port)
            address = f"{service.host}:{port}"
            with requests.Session() as admin, requests.Session() as guest:
                for session in (admin, guest):
                    session.trust_env = False
                    session.headers["X-Sentinel-Request"] = "1"
                wait_ready(url, guest)
                page = guest.get(url + "/", timeout=5).text
                assert f"<code>{address}</code>" in page and "compose exec sentinel python admin.py" in page
                assert f"<span>v{SENTINEL_VERSION}</span>" in page and RELEASE_DATE in page
                version = guest.get(url + "/api/version", timeout=5).json()["data"]
                assert (version["sentinel"], version["release_date"]) == (SENTINEL_VERSION, RELEASE_DATE)
                if run == 0:
                    original = token_from(service.issue())
                    login(admin, url, original)
                    assert service.issue().returncode != 0
                    pair = url + "/api/devices/pair"
                    expired = pairing(admin, url, address)
                    with closing(sqlite3.connect(data / "app/config/auth.sqlite3")) as db, db:
                        db.execute("UPDATE pairing SET expires=0")
                    assert guest.post(pair, json={"code": expired}, timeout=5).status_code == 401
                    code = pairing(admin, url, address)
                    device = guest.post(pair, json={"code": code}, timeout=5).json()["device_token"]
                    assert guest.post(pair, json={"code": code}, timeout=5).status_code == 401
                    manual = admin.post(url + "/api/devices/pairing-code", timeout=5).json()
                    assert manual["address"] == address
                    old = guest.post(pair, json={"code": manual["code"]}, timeout=5).json()
                    assert admin.delete(url + "/api/devices/" + old["device_id"], timeout=5).ok
                    token = token_from(service.issue("--reset"))
                    assert admin.get(url + "/api/devices", timeout=5).status_code == 401
                    assert admin.post(url + "/api/auth/login", json={"token": original}, timeout=5).status_code == 401
                login(admin, url, token)
                status = admin.get(url + "/api/status", timeout=5).json()
                assert not status["recording"] and not status["ingest_enabled"]
                for path in ("/api/media", "/api/devices", "/api/config"):
                    assert guest.get(url + path, timeout=5).status_code == 401
                assert guest.post(url + "/api/devices/pairing-code", timeout=5).status_code == 401
                assert guest.post(url + "/upload", headers={"Authorization": "Bearer " + old["device_token"]},
                                  timeout=5).status_code == 401
                if run:
                    cfg = admin.get(url + "/api/config", timeout=5).json()
                    assert cfg["viewer_auth_required"] and cfg["stream_fps"] == 7
                    for kind in ("videos", "snapshots"):
                        cutoff = int(time.time()) + 86400
                        media = url + "/api/media?kind=" + kind
                        items = admin.get(media + f"&modified_before={cutoff}", timeout=5).json()["items"]
                        assert len(items) == run
                        assert not admin.get(media + f"&modified_from={cutoff}", timeout=5).json()["items"]
                        args = {"kind": kind, "path": items[0]["path"]}
                        download = admin.get(url + "/api/media/download", params=args, timeout=5)
                        assert download.ok and download.content == (data / "recordings" / kind / args["path"]).read_bytes()
                        assert guest.get(url + "/api/media/download", params=args, timeout=5).status_code == 401
                if run < 2:
                    record(admin, guest, url, device)
                if run == 0:
                    assert guest.get(url + "/api/status", timeout=5).ok
                    with guest.get(url + "/stream", stream=True, timeout=5) as stream:
                        assert stream.raw.read(7) == b"--frame"
                    changes = {"viewer_auth_required": True, "stream_fps": 7, "autosave": True}
                    assert admin.put(url + "/api/config", json=changes, timeout=5).ok
                for path in ("/stream", "/api/status"):
                    with guest.get(url + path, stream=True, timeout=5) as reply:
                        assert reply.status_code == 401
                if run == 2:
                    pairing(admin, url, address)
                terminate = run == 0 and os.name == "posix"
                if not terminate:
                    assert admin.post(url + "/api/system/shutdown", timeout=8).ok
                output = service.stopped(terminate)
                assert f"CamFlow: {address}" in output
                saved = json.loads((data / "app/config/config.json").read_text(encoding="utf-8"))
                assert not saved["ingest_enabled"] and not saved["recording"]
                server_log = (data / "log/server.log").read_text(errors="replace")
                assert server_log.count("recording started") == min(2, run + 1)
                if any(secret in output + server_log for secret in (TOKEN_PREFIX, original, token, device, code)):
                    pytest.fail("Credential in service logs")
                with pytest.raises(requests.ConnectionError):
                    guest.get(url + "/ping", timeout=2)
            check_recordings(data, min(2, run + 1))
            if run == 0:
                # Only disposable test directories. Keep the stopped data separate from the restored copy.
                backup = shutil.copytree(data, service.root / "backup")
                data.rename(service.root / "original")
                shutil.copytree(backup, data)
    finally:
        service.close()


def test_container_entrypoint(tmp_path):
    exercise_service(LocalService(tmp_path))
