"""Explicit Ubuntu CI test. Uses only a disposable Compose project and synthetic data."""
import json
import os
import shutil
import subprocess
import time
import uuid

import pytest

from app.net.lan import camera_addresses
from test_deployment import ROOT, exercise_service


class ComposeService:
    def __init__(self, root):
        self.root = root
        self.data = root / "sentinel-data"
        self.data.mkdir(mode=0o700)
        self.host = camera_addresses("0.0.0.0", 8000)[0].split(":")[0]
        self.project = "sentinel-test-" + uuid.uuid4().hex[:12]
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("COMPOSE_", "SENTINEL_"))}
        self.env.update(SENTINEL_LAN_IP=self.host, SENTINEL_UID=str(os.getuid()), SENTINEL_GID=str(os.getgid()))
        self.env["TZ"] = "Asia/Shanghai"

    def compose(self, *args, **kwargs):
        return subprocess.run(["docker", "compose", "-p", self.project, "-f", "compose.yaml", *args],
                              cwd=self.root, env=self.env, text=True, **kwargs)

    def prepare(self):
        # Never send a developer's working tree or run a real .env for this test.
        rules = (ROOT / ".dockerignore").read_text().splitlines()
        allowed = {line[1:] for line in rules if line.startswith("!")}
        for name in allowed | {"Dockerfile", "compose.yaml", ".dockerignore"}:
            path = self.root / name
            path.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(ROOT / name, path)
        for name in ("app/config/config.json", "app/config/auth.sqlite3", "app/ai/local_key.py",
                     "recordings/clip.mp4", "log/server.log", "PhoneCamSender/Keystore", "local.pfx", ".env"):
            path = self.root / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text("PRIVATE_FIXTURE=do-not-copy\n")
        # Export the actual filtered context before building any application layers.
        output = self.root.parent / (self.project + "-context")
        subprocess.run(["docker", "build", "-f", "-", "--output", f"type=local,dest={output}", "."],
                       input="FROM scratch\nCOPY . /\n", cwd=self.root, text=True, check=True)
        assert {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()} == allowed
        self.compose("build", check=True)
        self.data.chmod(0o500)
        try:
            reply = self.compose("run", "--rm", "--no-deps", "-T", "sentinel", capture_output=True, timeout=30)
            assert reply.returncode != 0 and "UID/GID" in reply.stderr + reply.stdout
            assert not list(self.data.iterdir())
        finally:
            self.data.chmod(0o700)

    def start(self, port):
        if port == 8000:
            self.env.pop("SENTINEL_PORT", None)  # Exercise the actual Compose default.
        else:
            self.env["SENTINEL_PORT"] = str(port)
        config = self.compose("config", "--format", "json", check=True, capture_output=True)
        settings = json.loads(config.stdout)["services"]["sentinel"]
        binding, = settings["ports"]
        assert binding["host_ip"] == self.host and int(binding["published"]) == port and binding["target"] == 8000
        self.compose("up", "-d", "--no-build", check=True)
        self.container = self.compose("ps", "-q", "sentinel", check=True, capture_output=True).stdout.strip()
        assert self.container
        return f"http://{self.host}:{port}"

    def issue(self, *args):
        return self.compose("exec", "-T", "sentinel", "python", "admin.py", *args, capture_output=True, timeout=15)

    def stopped(self, terminate):
        if terminate:
            self.compose("stop", check=True, timeout=35)
        code = subprocess.check_output(["docker", "wait", self.container], text=True, timeout=15).strip()
        assert code == "0"
        time.sleep(1)
        state = subprocess.check_output(["docker", "inspect", "-f", "{{.State.Status}} {{.RestartCount}}",
                                         self.container], text=True)
        assert state.strip() == "exited 0"
        output = self.compose("logs", "--no-color", check=True, capture_output=True).stdout
        self.compose("down", check=True)
        return output

    def close(self):
        self.compose("down", check=True)


def test_linux_compose(tmp_path):
    if os.getenv("SENTINEL_TEST_COMPOSE") != "1":
        pytest.skip("Set SENTINEL_TEST_COMPOSE=1 only on an isolated Linux runner")
    assert os.name == "posix" and os.getuid() != 0, "Requires non-root Docker access on Linux"
    service = ComposeService(tmp_path)
    service.prepare()
    exercise_service(service)
