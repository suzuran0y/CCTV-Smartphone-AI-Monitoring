import base64
import io
import json

import cv2
import numpy as np
import pytest

from conftest import authenticate
from app.net import lan


def test_tunnel_is_never_the_advertised_lan(monkeypatch):
    candidates = ["198.18.0.1", "169.254.40.1", "127.0.0.1", "192.168.31.50",
                  "192.168.31.50", "172.25.1.40", "10.2.0.12", "198.19.1.1"]
    monkeypatch.setattr(lan, "_local_addresses", lambda: candidates)
    assert lan.camera_addresses("0.0.0.0", 8011) == [
        "192.168.31.50:8011", "172.25.1.40:8011", "10.2.0.12:8011"]
    assert lan.camera_addresses("127.0.0.1", 8000) == []
    assert lan.camera_addresses("10.2.0.12", 8000) == ["10.2.0.12:8000"]
    candidates[:] = ["198.18.0.1", "127.0.0.1"]
    assert lan.camera_addresses("0.0.0.0", 8000) == []


def test_pairing_address_must_belong_to_the_server(system):
    app, auth, token, *_ = system
    admin = authenticate(app.test_client(), auth, token)
    path = "/api/devices/pairing-code"
    assert admin.post(path).json["qr"] is None
    first, second = "192.168.31.50:8011", "10.0.0.9:8011"
    app.config.update(CAMFLOW_ADDRESS=first, CAMFLOW_ADDRESSES=[first, second])
    assert first in admin.get("/").get_data(as_text=True)
    assert admin.post(path, json={}).json["address"] == first
    chosen = admin.post(path, json={"address": second}).json
    assert chosen["address"] == second and chosen["addresses"] == [first, second]
    assert chosen["qr"]
    assert admin.post(path, json={"address": "192.168.31.12:8011"}).status_code == 400
    # A rejected address must not replace the active pairing code.
    assert auth.pair(chosen["code"], "Door") is not None


def phone(app, auth, name="Door"):
    client = app.test_client()
    device = auth.pair(auth.pairing_code(), name)
    client.environ_base.update(HTTP_X_SENTINEL_REQUEST="1", HTTP_AUTHORIZATION="Bearer " + device["device_token"])
    return client, device["device_id"]


def report(client, **values):
    data = dict(protocol=1, session=123, seq=1, app="1.2.0", state="starting", battery=65,
                charging=False, interactive=False, background=True, lens="rear")
    data.update(values)
    return client.post("/api/camflow/status", json=data)


def send(client, seq=None, session=123):
    jpg = cv2.imencode(".jpg", np.zeros((24, 32, 3), np.uint8))[1]
    headers = {} if seq is None else {"X-CamFlow-Session": str(session), "X-CamFlow-Frame": str(seq)}
    return client.post("/upload", headers=headers, data={"image": (io.BytesIO(jpg.tobytes()), "image.jpg")})


def test_pair_qr_and_public_capabilities(system, monkeypatch):
    app, auth, token, *_ = system
    app.config["CAMFLOW_ADDRESS"] = "192.168.1.11:8000"
    monkeypatch.setattr(auth, "pairing_code", lambda: "12AB34CD")
    admin = authenticate(app.test_client(), auth, token)
    reply = admin.post("/api/devices/pairing-code")
    assert "no-store" in reply.headers["Cache-Control"]
    png = np.frombuffer(base64.b64decode(reply.json["qr"]), dtype=np.uint8)
    payload = cv2.QRCodeDetector().detectAndDecode(cv2.imdecode(png, cv2.IMREAD_GRAYSCALE))[0]
    assert json.loads(payload) == {"camflow": 1, "server": "http://192.168.1.11:8000", "code": reply.json["code"]}
    version = app.test_client().get("/api/version").json["data"]
    assert version["camflow_protocol"] == 1 and "ingest_enabled" not in version


def test_frame_order_stop_restart_and_revoke(system):
    app, auth, token, cfg, buffer, *_ = system
    client, key = phone(app, auth)
    admin = authenticate(app.test_client(), auth, token)
    assert report(admin).status_code == 401
    assert report(client).json["ingest_enabled"] is False
    assert report(client).status_code == 200
    assert send(client, 1).status_code == 503
    cfg.set_key("ingest_enabled", True)
    assert send(client, 3).status_code == 200
    for n in (1, 3):
        assert send(client, n).json["code"] == "old_frame"
    assert send(client).status_code == 409
    assert buffer.sequence == 1
    assert report(client, state="active", seq=2).status_code == 200
    assert report(client).status_code == 409
    assert report(client, state="stopped", seq=3).status_code == 200
    assert send(client, 4).status_code == 409
    assert report(client).status_code == 409
    assert admin.get("/api/status").json["camera"]["status"] == "stopped"
    assert report(client, session=124).status_code == 200
    assert report(client, session=123, seq=5, state="stopped").status_code == 409
    assert send(client, 1, 124).status_code == 200
    app.extensions["camflow"].forget(key)
    assert send(client, 2, 124).json["code"] == "session_required"
    assert report(client, session=124, seq=2, state="active").json["code"] == "session_required"
    assert report(client, session=124, seq=3).status_code == 200
    assert admin.delete("/api/devices/" + key).status_code == 200
    assert report(client).status_code == send(client, 5).status_code == 401
    assert admin.get("/api/status").json["camera"] is None


def test_independent_freshness_privacy_and_legacy(system):
    app, auth, token, cfg, *_ = system
    admin = authenticate(app.test_client(), auth, token)
    client, _ = phone(app, auth)
    old, _ = phone(app, auth, "Garage")
    cfg.set_key("ingest_enabled", True)
    registry = app.extensions["camflow"]
    now = 100
    registry.clock = lambda: now
    current = lambda: admin.get("/api/status").json["camera"]
    assert report(client).status_code == 200
    assert send(client, 1).status_code == 200
    assert "camera" not in app.test_client().get("/api/status").json
    assert current()["details"]["interactive"] is False
    assert current()["frame_size"] == "32×24"
    now += 8
    assert current()["status"] == "online"
    now += 30
    assert current()["status"] == "lost"
    assert current()["details"] is None
    assert send(client, 2).status_code == 200
    assert current()["status"] == "live" and current()["details"] is None
    assert send(old).status_code == 200
    assert current()["name"] == "Garage" and current()["shared"]
    assert current()["details"] is None
    assert report(client, seq=2, state="active").status_code == 200
    assert current()["name"] == "Garage"


@pytest.mark.parametrize("value", [dict(battery=True), dict(battery=-1), dict(interactive=1),
                                   dict(lens="both"), dict(session="abc"), dict(seq=-1),
                                   dict(state="live"), dict(error="arbitrary"), dict(app="x"*50)])
def test_invalid_report(system, value):
    app, auth, *_ = system
    client, _ = phone(app, auth)
    assert report(client, **value).status_code == 400


def test_status_limit_and_stop(system):
    app, auth, *_ = system
    client, _ = phone(app, auth)
    assert report(client, padding="x"*4096).status_code == 413
    for seq in range(1, 31):
        assert report(client, seq=seq).status_code == 200
    assert report(client, seq=31).status_code == 429
    assert report(client, seq=32, state="stopped").status_code == 200
