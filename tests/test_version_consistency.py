import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path

from app.version import (
    CAMFLOW_APK_PATH,
    CAMFLOW_APK_SHA256,
    CAMFLOW_SOURCE_VERSION,
    CAMFLOW_VERSION_CODE,
    RELEASE_DATE,
    SENTINEL_VERSION,
)


ROOT = Path(__file__).resolve().parents[1]


def test_runtime_versions_match_android_build_and_readmes():
    gradle = (ROOT / "PhoneCamSender" / "app" / "build.gradle.kts").read_text(encoding="utf-8")
    readme_cn = (ROOT / "README_CN.md").read_text(encoding="utf-8")
    readme_en = (ROOT / "README.md").read_text(encoding="utf-8")

    assert 'rootProject.file("../version.properties")' in gradle
    assert "versionName = camflowVersion" in gradle
    assert "versionCode = camflowVersionCode" in gradle
    assert isinstance(CAMFLOW_VERSION_CODE, int)
    assert CAMFLOW_VERSION_CODE > 0
    apk_path = ROOT / CAMFLOW_APK_PATH
    assert apk_path.is_file()
    assert f"v{CAMFLOW_SOURCE_VERSION}" in apk_path.name
    assert hashlib.sha256(apk_path.read_bytes()).hexdigest().upper() == CAMFLOW_APK_SHA256
    for readme in (readme_cn, readme_en):
        assert f"v{SENTINEL_VERSION}" in readme
        assert f"v{CAMFLOW_SOURCE_VERSION}" in readme
        assert CAMFLOW_APK_PATH in readme
        assert RELEASE_DATE in readme
        for anchor in ("linux-compose", "linux-start", "linux-backup"):
            assert f'<a id="{anchor}"></a>' in readme
        assert "docker compose exec sentinel python admin.py" in readme

    for guide_name in ("CamFlow_UserGuide.md", "CamFlow_UserGuide_CN.md"):
        guide = (ROOT / guide_name).read_text(encoding="utf-8")
        assert f"v{SENTINEL_VERSION}" in guide
        assert f"v{CAMFLOW_SOURCE_VERSION}" in guide
        assert RELEASE_DATE in guide and "#linux-start" in guide

    dashboard = (ROOT / "app/web/templates/dashboard.html").read_text(encoding="utf-8")
    assert 'id="pairingQR"' in dashboard
    assert "scan the QR code or enter the address and code" in dashboard
    layout = ET.parse(ROOT / "PhoneCamSender/app/src/main/res/layout/activity_settings.xml")
    texts = [node.get("{http://schemas.android.com/apk/res/android}text", "") for node in layout.iter()]
    pairing = ET.parse(ROOT / "PhoneCamSender/app/src/main/res/layout/pair_camera.xml")
    assert any(node.get("{http://schemas.android.com/apk/res/android}text") == "Pair with Sentinel"
               for node in pairing.iter())
    assert "Resolution preference" in texts
    assert any("not fixed pixel sizes" in text for text in texts)
    main = (ROOT / "PhoneCamSender/app/src/main/java/com/example/phonecamsender/MainActivity.kt").read_text(encoding="utf-8")
    assert "resolution?.summary(values.resolution)" in main
    assert "BuildConfig.VERSION_NAME" in main
    manifest = ET.parse(ROOT / "PhoneCamSender/app/src/main/AndroidManifest.xml")
    service = manifest.find("application/service")
    assert service.get("{http://schemas.android.com/apk/res/android}foregroundServiceType") == "camera"
    assert service.get("{http://schemas.android.com/apk/res/android}exported") == "false"
    assert "getResolutionText()" not in main
    assert "(actual $actualResolution)" not in main
