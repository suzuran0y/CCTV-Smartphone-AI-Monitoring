"""Sentinel command-line service; also used by the Windows desktop launcher."""
import argparse
import json
import os
import signal
import sqlite3
import sys
import threading
from pathlib import Path

from werkzeug.serving import make_server

from app.ai.ai_monitor_worker import start_ai_monitor_thread
from app.ai.ai_store import AiRuntime, EventStore
from app.config.config_store import ConfigStore, DEFAULT_CONFIG
from app.core.auth import AuthStore
from app.core.frame_buffer import FrameBuffer
from app.core.instance_lock import instance_lock
from app.core.logger import setup_logger
from app.core.runtime import RecorderRuntime
from app.core.upload_stats import UploadStats
from app.net.lan import camera_addresses, published_address
from app.recorder.recorder_worker import start_record_thread, stop_recorder
from app.version import SENTINEL_VERSION
from app.web.webapp import create_app

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "log")
APP_CONFIG_DIR = os.path.join(BASE_DIR, "app", "config")
SERVER_LOG_PATH = os.path.join(LOG_DIR, "server.log")
AI_EVENTS_PATH = os.path.join(LOG_DIR, "ai_events.jsonl")
CONFIG_PATH = os.path.join(APP_CONFIG_DIR, "config.json")


def desktop_event(event, **fields):
    print("SENTINEL_EVENT " + json.dumps({"event": event, **fields}), flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset-admin-token", action="store_true", help="Reset local administrator token and exit")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", default=8000, type=int)
    parser.add_argument("--data-dir", type=Path, help="Writable root for settings, logs and relative output paths")
    parser.add_argument("--container", action="store_true", help="Use Compose networking and host-only token setup")
    parser.add_argument("--desktop-shell-port", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not 0 <= args.port <= 65535:
        parser.error("invalid service port")
    if args.desktop_shell_port is not None and not 1 <= args.desktop_shell_port <= 65535:
        parser.error("invalid desktop shell port")
    if args.container:
        if not args.data_dir or args.desktop_shell_port is not None or args.reset_admin_token:
            parser.error("Container mode requires --data-dir and uses docker compose exec sentinel python admin.py")
        try:
            args.published = published_address(os.getenv("SENTINEL_LAN_IP", ""), os.getenv("SENTINEL_PORT", ""))
        except ValueError as error:
            parser.error(str(error))
        os.umask(0o077)
    root = args.data_dir.resolve() if args.data_dir else None
    config_dir = root / "app/config" if root else Path(APP_CONFIG_DIR)
    log_path = root / "log/server.log" if root else Path(SERVER_LOG_PATH)
    events_path = root / "log/ai_events.jsonl" if root else Path(AI_EVENTS_PATH)
    config_path = config_dir / "config.json" if root else Path(CONFIG_PATH)
    try:
        if args.container and (not root.is_dir() or not os.access(root, os.W_OK | os.X_OK)):
            raise PermissionError("Missing or unwritable data mount")
        config_dir.mkdir(parents=True, exist_ok=True)
        with instance_lock(config_dir / ".sentinel-service.lock"):
            if root:
                os.chdir(root)
            run_service(args, config_dir, config_path, log_path, events_path)
    except (OSError, sqlite3.Error) as error:
        if not args.container:
            raise
        parser.error(f"Cannot use {root}. Check the bind mount, UID/GID, permissions and free space. {error}")


def run_service(args, config_dir, config_path, log_path, events_path):
    desktop = args.desktop_shell_port is not None
    auth_store = AuthStore(str(config_dir / "auth.sqlite3"))
    # The container's main process never generates or prints the administrator token.
    token = None if args.container else auth_store.initialize(reset=args.reset_admin_token)
    if token:
        if desktop:
            desktop_event("token", token=token)
        else:
            print("Administrator token (shown once; store securely): " + token, flush=True)
    if args.reset_admin_token:
        print("Administrator sessions revoked. Camera pairings are unchanged.")
        return

    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = setup_logger(str(log_path))
    cfg_store = ConfigStore(path=str(config_path), initial=DEFAULT_CONFIG.copy())
    if not cfg_store.load_from_disk(logger):
        raise RuntimeError("Cannot load configuration; fix it before starting to preserve privacy settings.")
    stop_event = threading.Event()
    frame_buf = FrameBuffer()
    rec_rt = RecorderRuntime()
    ai_rt = AiRuntime()
    event_store = EventStore(str(events_path))
    threads = {}
    app = create_app(cfg_store, frame_buf, UploadStats(), rec_rt, ai_rt, event_store,
                     logger, stop_event, threads, str(log_path), auth_store=auth_store)
    try:
        http_server = make_server(args.host, args.port, app, threaded=True)
    except SystemExit as error:
        raise RuntimeError(f"Cannot listen on {args.host}:{args.port}; check whether the port is in use.") from error

    app.config["SERVER_SHUTDOWN"] = http_server.shutdown
    port = http_server.server_port
    bind_ip = http_server.server_address[0]
    addresses = [args.published] if args.container else camera_addresses(bind_ip, port)
    app.config["CONTAINER_MODE"] = args.container
    app.config["CAMFLOW_ADDRESS"] = addresses[0] if addresses else None
    app.config["CAMFLOW_ADDRESSES"] = addresses
    lan = app.config["CAMFLOW_ADDRESS"] or ""
    if desktop:
        app.config.update(DESKTOP_ORIGIN=f"http://127.0.0.1:{args.desktop_shell_port}",
                          DESKTOP_DASHBOARD_HOST=f"127.0.0.1:{port}")
    try:
        cfg_store.set_many({"ingest_enabled": False, "recording": False})
        if not cfg_store.save_to_disk(logger):
            raise RuntimeError("Cannot save startup configuration.")
        threads["record"] = start_record_thread(cfg_store, frame_buf, rec_rt, logger, stop_event)
        threads["ai"] = start_ai_monitor_thread(cfg_store, frame_buf, ai_rt, event_store, logger, stop_event)
        local_host = "127.0.0.1" if bind_ip == "0.0.0.0" else bind_ip
        if ":" in local_host:
            local_host = f"[{local_host}]"
        local_url = f"http://{local_host}:{port}/"
        if desktop:
            def wait_for_parent():
                # EOF means Stop or parent exit. Control never travels over the LAN.
                sys.stdin.read(1)
                http_server.shutdown()
            threading.Thread(target=wait_for_parent, name="desktop-control", daemon=True).start()
            desktop_event("ready", url=local_url, lan=lan)
        elif args.container:
            print(f"Sentinel v{SENTINEL_VERSION} Server Started\n Dashboard: http://{lan}/\n CamFlow: {lan}\n"
                  " First login: docker compose exec sentinel python admin.py\n"
                  " Default ingest: OFF (enable in dashboard)", flush=True)
        else:
            connection = (f" LAN Web: http://{lan}/\n CamFlow: {lan}" if lan
                          else " CamFlow: no LAN address detected")
            print(f"Sentinel v{SENTINEL_VERSION} Server Started\n Dashboard: {local_url}\n"
                  f"{connection}\n"
                  " Default ingest: OFF (enable in dashboard)", flush=True)
        # Docker stop sends SIGTERM. Unwind serve_forever just like Ctrl+C;
        # shutdown() would deadlock if called from the serving thread.
        if os.name == "posix" and threading.current_thread() is threading.main_thread():
            previous = signal.signal(signal.SIGTERM, signal.default_int_handler)
            try:
                http_server.serve_forever()
            finally:
                signal.signal(signal.SIGTERM, previous)
        else:
            http_server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()
        stopped = cfg_store.set_many({"ingest_enabled": False, "recording": False})
        stop_recorder(rec_rt, logger)
        for worker in threads.values():
            worker.join(timeout=2)
        http_server.server_close()
        if args.container and stopped.get("autosave") and not cfg_store.save_to_disk(logger):
            raise RuntimeError("Cannot save shutdown configuration. Check /data permissions and free space.")


if __name__ == "__main__":
    main()
