# pc/app/web/webapp.py
import os
import time
import threading
import sqlite3
from datetime import datetime

import cv2
import numpy as np
from flask import Flask, request, Response, jsonify, render_template, g, send_file
from app.core.auth import AuthStore, install_auth
from app.web.upload_diagnostics import install_upload_diagnostics
from app.recorder.storage import maintain_storage
from app.web.stream_renderer import SharedJpegRenderer, frame_state
from app.web.media_library import list_media, open_media

from app.config.config_store import validate_and_normalize
from app.ai.vision_client import safe_provider_info
from app.recorder.recorder_worker import stop_recorder
from app.version import RELEASE_DATE, SENTINEL_VERSION, version_info

MAX_UPLOAD_BYTES = 8 * 1024 * 1024
SENSITIVE_CONFIG_KEYS = {"ai_api_key", "ark_api_key"}


def _redact_config_patch(patch: dict) -> dict:
    """Return a log-safe config patch without exposing provider credentials."""
    return {
        key: "******" if key in SENSITIVE_CONFIG_KEYS and value else value
        for key, value in patch.items()
    }


def create_app(cfg_store, frame_buf, stats, rec_rt, ai_rt, event_store, logger, stop_event, threads, server_log_path: str, auth_store=None) -> Flask:
    """
    Flask app factory.

    IMPORTANT:
    - We keep all routes/JSON fields identical to your original version.
    - We explicitly bind template/static folders so moving files will not break the UI.
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    templates_dir = os.path.join(base_dir, "templates")
    static_dir = os.path.join(base_dir, "static")

    app = Flask(__name__, template_folder=templates_dir, static_folder=static_dir)
    # Leave room for multipart metadata while enforcing an explicit image limit below.
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES + 1024 * 1024
    auth_store = auth_store or AuthStore(os.path.join(os.path.dirname(cfg_store.path), "auth.sqlite3"))
    install_upload_diagnostics(app, logger)
    install_auth(app, auth_store, cfg_store)
    cameras = app.extensions["camflow"]
    renderer = SharedJpegRenderer(frame_buf)
    app.extensions["stream_renderer"] = renderer

    # Disable Werkzeug access logs (keep your original behavior)
    import logging as _logging
    _logging.getLogger("werkzeug").disabled = True

    @app.errorhandler(413)
    def request_too_large(_):
        if request.path == "/upload":
            stats.mark_too_large()
            logger.warning("413 upload request too large")
            return "image too large", 413
        return "request too large", 413

    @app.get("/ping")
    def ping():
        return "OK"

    @app.post("/upload")
    def upload():
        cfg = cfg_store.get_copy()
        if not bool(cfg.get("ingest_enabled", False)):
            stats.mark_rejected()
            return "ingest disabled", 503

        read_started = time.perf_counter()
        f = request.files.get("image")
        if f is None:
            stats.mark_missing()
            logger.warning("400 missing image field")
            return "missing image", 400

        data = f.stream.read(MAX_UPLOAD_BYTES + 1)
        g.upload_read_ms = round((time.perf_counter() - read_started) * 1000, 1)
        g.upload_bytes = len(data)
        if len(data) > MAX_UPLOAD_BYTES:
            stats.mark_too_large()
            logger.warning(f"413 image too large bytes>{MAX_UPLOAD_BYTES}")
            return "image too large", 413

        decode_started = time.perf_counter()
        try:
            img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None
        except cv2.error:
            img = None
        g.upload_decode_ms = round((time.perf_counter() - decode_started) * 1000, 1)
        if img is None:
            stats.mark_decode_failed()
            logger.warning(f"400 decode failed bytes={len(data)}")
            return "decode failed", 400

        issue = cameras.publish(g.device, g.device_token, request.headers, img, frame_buf, cfg_store)
        if issue:
            stats.mark_rejected()
            code, status = issue
            if status == 503:
                return "ingest disabled", 503
            return jsonify(ok=False, code=code), status
        stats.mark_ok()
        return "OK"

    def mjpeg_generator():
        session_token = request.cookies.get("sentinel_session", "")
        while not stop_event.is_set():
            cfg = cfg_store.get_copy()
            # Recheck existing streams: privacy changes, logout and reset must take effect.
            if cfg.get("viewer_auth_required") and not auth_store.session(session_token):
                return
            stream_fps = int(cfg.get("stream_fps", 10))
            interval = 1.0 / max(1, stream_fps)
            if stop_event.wait(interval):
                return
            cfg = cfg_store.get_copy()
            if cfg.get("viewer_auth_required") and not auth_store.session(session_token):
                return
            jpg = renderer.render(cfg)
            if jpg is None:
                continue
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Content-Length: " + str(len(jpg)).encode() + b"\r\n\r\n" +
                jpg + b"\r\n"
            )

    @app.get("/stream")
    def stream():
        from flask import stream_with_context
        return Response(stream_with_context(mjpeg_generator()), mimetype="multipart/x-mixed-replace; boundary=frame")

    @app.get("/")
    @app.get("/dashboard")
    def dashboard():
        return render_template(
            "dashboard.html",
            desktop_origin=(app.config.get("DESKTOP_ORIGIN", "")
                            if request.host == app.config.get("DESKTOP_DASHBOARD_HOST") else ""),
            camflow_address=app.config.get("CAMFLOW_ADDRESS"),
            sentinel_version=SENTINEL_VERSION,
            release_date=RELEASE_DATE,
        )

    @app.get("/api/version")
    def api_version():
        return jsonify({"ok": True, "data": version_info()})

    @app.get("/api/config")
    def api_get_config():
        cfg = cfg_store.get_copy()
        # Do not send the real key back to the frontend
        if cfg.get("ark_api_key"):
            cfg["ark_api_key"] = "******"
        else:
            cfg["ark_api_key"] = ""
        if cfg.get("ai_api_key"):
            cfg["ai_api_key"] = "******"
        else:
            cfg["ai_api_key"] = ""
        return jsonify(cfg)

    @app.put("/api/config")
    def api_put_config():
        patch = request.get_json(silent=True) or {}
        if not isinstance(patch, dict):
            return jsonify(ok=False, error="configuration must be an object"), 400

        # If frontend returns placeholder/empty value, treat it as "do not modify ark_api_key"
        if "ark_api_key" in patch:
            v = patch.get("ark_api_key")
            if v is None or str(v).strip() in ("", "******"):
                patch.pop("ark_api_key", None)
        if "ai_api_key" in patch:
            v = patch.get("ai_api_key")
            if v is None or str(v).strip() in ("", "******"):
                patch.pop("ai_api_key", None)

        ok, cleaned, err = validate_and_normalize(patch)
        if not ok:
            return jsonify({"ok": False, "error": err}), 400

        new_cfg = cfg_store.set_many(cleaned)
        autosave = bool(new_cfg.get("autosave", True))
        if autosave or "viewer_auth_required" in cleaned:
            if not cfg_store.save_to_disk(logger):
                return jsonify(ok=False, error="Applied in memory, but configuration could not be saved; check disk permissions"), 500

        # If recording is ON and key recording params changed, remind user to restart recording.
        changed_record_params = any(
            k in cleaned for k in ("record_fps", "segment_seconds", "out_root", "cam_name", "codec")
        )
        note = ""
        if bool(new_cfg.get("recording")) and changed_record_params:
            note = "Recording is ON. Some record params will fully apply after Stop+Start recording."

        logger.info(f"config updated: {_redact_config_patch(cleaned)}")
        return jsonify({"ok": True, "note": note})

    @app.post("/api/config/save")
    def api_save_config():
        if not cfg_store.save_to_disk(logger):
            return jsonify(ok=False, error="configuration save failed"), 500
        return jsonify({"ok": True})

    @app.post("/api/config/load")
    def api_load_config():
        if not cfg_store.load_from_disk(logger):
            return jsonify(ok=False, error="configuration load failed; existing settings retained"), 400
        return jsonify({"ok": True})

    @app.post("/api/ingest/enable")
    def api_ingest_enable():
        cfg_store.set_key("ingest_enabled", True)
        cfg = cfg_store.get_copy()
        if bool(cfg.get("autosave", True)):
            cfg_store.save_to_disk(logger)
        logger.info("ingest enabled")
        return jsonify({"ok": True, "ingest_enabled": True})

    @app.post("/api/ingest/disable")
    def api_ingest_disable():
        # No decoded frame may be published between switching off and clearing the buffer.
        with auth_store.lock:
            cfg_store.set_key("ingest_enabled", False)
            frame_buf.clear()
            cameras.source = None

        cfg = cfg_store.get_copy()
        if bool(cfg.get("autosave", True)):
            cfg_store.save_to_disk(logger)
        logger.info("ingest disabled")
        return jsonify({"ok": True, "ingest_enabled": False})

    @app.post("/api/record/start")
    def api_record_start():
        try:
            with rec_rt.lock:
                active = rec_rt.rec.current_path if rec_rt.rec else None
                storage_cfg = cfg_store.get_copy()
                if rec_rt.rec:
                    storage_cfg["out_root"] = os.path.dirname(rec_rt.rec.out_root)
                rec_rt.storage = maintain_storage(storage_cfg, active, logger)
                if not rec_rt.storage["can_record"]:
                    raise OSError("Disk free space below configured minimum")
                rec_rt.last_error = ""
        except (OSError, ValueError, sqlite3.Error) as exc:
            return jsonify(ok=False, error=str(exc)), 409
        cfg_store.set_key("recording", True)
        cfg = cfg_store.get_copy()
        if bool(cfg.get("autosave", True)):
            cfg_store.save_to_disk(logger)

        with rec_rt.lock:
            rec_rt.recording_start_ts = time.time()

        logger.info("recording started")
        return jsonify({"ok": True, "recording": True, "note": ""})

    @app.post("/api/record/stop")
    def api_record_stop():
        cfg_store.set_key("recording", False)
        cfg = cfg_store.get_copy()
        if bool(cfg.get("autosave", True)):
            cfg_store.save_to_disk(logger)

        stop_recorder(rec_rt, logger)
        with rec_rt.lock:
            rec_rt.recording_start_ts = None

        logger.info("recording stopped")
        return jsonify({"ok": True, "recording": False})

    def _save_snapshot(base_root, jpeg):
        from app.recorder.storage import safe_root
        now = datetime.now()
        snap_root = str(safe_root(os.path.join(base_root, "snapshots")))
        day_dir = os.path.join(snap_root, now.strftime("%Y%m%d"))
        safe_root(day_dir)
        os.makedirs(day_dir, exist_ok=True)
        stem = now.strftime("snapshot_%Y%m%d_%H%M%S_%f")
        # The system clock can return the same timestamp for concurrent requests.
        for suffix in range(1000):
            path = os.path.join(day_dir, f"{stem}{suffix or ''}.jpg")
            try:
                with open(path, "xb") as output:
                    output.write(jpeg)
                return path
            except FileExistsError:
                continue
        raise OSError("No available snapshot filename")

    @app.post("/api/system/shutdown")
    def api_system_shutdown():
        shutdown = app.config.get("SERVER_SHUTDOWN")
        if shutdown is None:
            return jsonify(ok=False, error="shutdown unavailable in this hosting environment"), 503
        logger.warning("Shutdown requested from web UI")

        # Graceful shutdown order
        try:
            cfg_store.set_key("recording", False)
            stop_recorder(rec_rt, logger)
            with rec_rt.lock:
                rec_rt.recording_start_ts = None
        except Exception as e:
            logger.warning(f"shutdown: stop recorder failed: {e}")

        try:
            cfg_store.set_key("ingest_enabled", False)
        except Exception as e:
            logger.warning(f"shutdown: disable ingest failed: {e}")

        # Save config if autosave
        try:
            cfg = cfg_store.get_copy()
            if bool(cfg.get("autosave", True)):
                cfg_store.save_to_disk(logger)
        except Exception as e:
            logger.warning(f"shutdown: save config failed: {e}")

        # Signal workers to exit
        try:
            stop_event.set()
        except Exception as e:
            logger.warning(f"shutdown: set stop_event failed: {e}")

        # Best-effort join so writers flush more cleanly
        try:
            for _, t in (threads or {}).items():
                if t and t.is_alive():
                    t.join(timeout=2.0)
        except Exception as e:
            logger.warning(f"shutdown: join threads failed: {e}")

        threading.Thread(target=shutdown, daemon=True, name="http-shutdown").start()
        return jsonify({"ok": True, "message": "shutting down"})

    @app.post("/api/snapshot")
    def api_snapshot():
        cfg = cfg_store.get_copy()
        frame, age, _ = frame_buf.snapshot()
        state = frame_state(cfg["ingest_enabled"], age, cfg.get("frame_stale_seconds", 5))
        if state != "live":
            return jsonify({"ok": False, "error": "no fresh frame", "frame_state": state}), 409
        base_root = str(cfg.get("out_root", "recordings"))
        ok, jpeg = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
        if not ok:
            return jsonify({"ok": False, "error": "write failed"}), 500
        try:
            path = _save_snapshot(base_root, jpeg)
        except (OSError, ValueError):
            return jsonify(ok=False, error="snapshot directory unavailable"), 409

        logger.info(f"snapshot saved: {path}")
        return jsonify({"ok": True, "path": path})

    @app.get("/api/media")
    def api_media():
        try:
            page = int(request.args.get("page", "1"))
            page_size = int(request.args.get("page_size", "25"))
            if not 1 <= page <= 400 or not 1 <= page_size <= 25:
                raise ValueError("invalid pagination")
            start_arg = request.args.get("modified_from")
            end_arg = request.args.get("modified_before")
            try:
                modified_from = int(start_arg) if start_arg is not None else None
                modified_before = int(end_arg) if end_arg is not None else None
            except ValueError:
                raise ValueError("invalid modification timestamp") from None
            if modified_from is not None and modified_before is not None and modified_from >= modified_before:
                raise ValueError("invalid modification date range")
            cfg = cfg_store.get_copy()
            with rec_rt.lock:
                active = rec_rt.rec.current_path if rec_rt.rec else None
            result = list_media(cfg["out_root"], request.args.get("kind", "videos"), active, page, page_size,
                                modified_from=modified_from, modified_before=modified_before)
            return jsonify(ok=True, **result)
        except ValueError as exc:
            return jsonify(ok=False, error=str(exc)), 400
        except OSError:
            return jsonify(ok=False, error="media directory unavailable"), 409

    @app.get("/api/media/download")
    def api_media_download():
        kind = request.args.get("kind", "videos")
        try:
            with rec_rt.lock:
                active = rec_rt.rec.current_path if rec_rt.rec else None
                stream, info, name = open_media(cfg_store.get_copy()["out_root"], kind,
                                                request.args.get("path", ""), active)
        except FileNotFoundError:
            return jsonify(ok=False, error="media no longer exists; refresh the list"), 404
        except PermissionError:
            return jsonify(ok=False, error="media is in use or unavailable"), 409
        except ValueError:
            return jsonify(ok=False, error="invalid media path"), 400
        except OSError:
            return jsonify(ok=False, error="media unavailable"), 409
        try:
            response = send_file(stream, download_name=name, as_attachment=True, conditional=False,
                                 etag=False, last_modified=info.st_mtime)
            response.content_length = info.st_size
            response.make_conditional(request.environ, accept_ranges=True, complete_length=info.st_size)
            response.call_on_close(stream.close)
            return response
        except BaseException:
            stream.close()
            raise

    @app.get("/api/status")
    def api_status():
        cfg = cfg_store.get_copy()

        _, age, _ = frame_buf.snapshot(copy=False)
        state = frame_state(cfg["ingest_enabled"], age, cfg.get("frame_stale_seconds", 5))
        age = None if age is None else round(age, 3)
        counts = stats.snapshot_counts()
        upload_fps = round(stats.upload_fps(), 2)
        if not g.is_admin:
            return jsonify(sentinel_version=SENTINEL_VERSION,
                           ingest_enabled=bool(cfg.get("ingest_enabled")),
                           recording=bool(cfg.get("recording")),
                           last_frame_age_sec=age, upload_fps=upload_fps,
                           frame_state=state, frame_stale_seconds=cfg.get("frame_stale_seconds", 5),
                           stream_fps=cfg["stream_fps"], jpeg_quality=cfg["jpeg_quality"])

        # recorder info
        with rec_rt.lock:
            opened = (rec_rt.rec is not None)
            recording_start_ts = rec_rt.recording_start_ts
            r = rec_rt.rec

        rec_file = None
        seg_remaining = None
        total_elapsed = None
        recording_codec = None

        if r is not None and getattr(r, "current_path", None) and getattr(r, "segment_start_ts", None):
            rec_file = r.current_path
            recording_codec = getattr(r, "active_codec", None)
            seg_elapsed = time.time() - r.segment_start_ts
            seg_remaining = max(0.0, float(cfg.get("segment_seconds", 60)) - seg_elapsed)

        if bool(cfg.get("recording")) and recording_start_ts is not None:
            total_elapsed = time.time() - recording_start_ts

        return jsonify({
            "sentinel_version": SENTINEL_VERSION,
            "camera": cameras.current(cfg),
            "ingest_enabled": bool(cfg.get("ingest_enabled")),
            "recording": bool(cfg.get("recording")),
            "stream_fps": int(cfg.get("stream_fps")),
            "jpeg_quality": int(cfg.get("jpeg_quality")),
            "record_fps": int(cfg.get("record_fps")),
            "segment_seconds": int(cfg.get("segment_seconds")),
            "out_root": cfg.get("out_root"),
            "cam_name": cfg.get("cam_name"),
            "codec": cfg.get("codec"),
            "last_frame_age_sec": age,
            "frame_state": state,
            "frame_stale_seconds": cfg.get("frame_stale_seconds", 5),
            "recording_waiting_for_frames": rec_rt.waiting_for_frames,
            "record_gap_seconds": cfg.get("record_gap_seconds", 5),
            "record_auto_resume": cfg.get("record_auto_resume", True),
            "upload_fps": upload_fps,

            "recorder_opened": opened,
            "recording_file": rec_file,
            "recording_codec": recording_codec,
            "recording_elapsed_sec": None if total_elapsed is None else round(total_elapsed, 1),
            "segment_remaining_sec": None if seg_remaining is None else round(seg_remaining, 1),

            "upload_counts": counts,
            "recording_error": rec_rt.last_error,
            "storage": rec_rt.storage,
        })

    @app.get("/api/ai/status")
    def api_ai_status():
        # Return AI thread runtime state (SLEEP/OBSERVE, event id, dwell seconds, last model output, etc.)
        try:
            snap = ai_rt.snapshot()
            snap["model_info"] = safe_provider_info(cfg_store.get_copy())
        except Exception as e:
            return jsonify({"ok": False, "error": str(e)}), 500
        return jsonify({"ok": True, "data": snap})

    @app.get("/api/ai/events")
    def api_ai_events():
        # ?n=50 returns latest N events (JSONL tail cache)
        n = request.args.get("n", "50")
        try:
            events = event_store.latest(int(n))
        except Exception as e:
            return jsonify({"ok": False, "error": str(e)}), 500
        return jsonify({"ok": True, "data": events})

    @app.get("/api/log/tail")
    def api_log_tail():
        n = request.args.get("n", "200")
        try:
            n = max(50, min(int(n), 2000))
        except Exception:
            n = 200

        log_path = server_log_path
        if not os.path.exists(log_path):
            return jsonify({"ok": True, "data": []})

        try:
            with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()[-n:]
            return jsonify({"ok": True, "data": [ln.rstrip("\n") for ln in lines]})
        except Exception as e:
            return jsonify({"ok": False, "error": str(e)}), 500

    return app
