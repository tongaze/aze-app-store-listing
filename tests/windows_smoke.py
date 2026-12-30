"""Exercise the documented PowerShell commands against the real demo capture."""
import json
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def commands(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    return re.findall(r"```powershell\n(.*?)```", text, re.S)


def smoke(tmp):
    install, = commands("README.md")
    copy, render, check = commands("skills/aze-app-store-listing/references/capture.md")
    capture = ROOT / "examples/package/raw/garden.png"
    package = tmp / "真实截图 demo"
    package.mkdir()
    raw, layout, final = "raw/en-US-01.png", "source/en-US-01.json", "screenshots/en-US/iphone/01.png"
    row = dict(order=1, raw=raw, editable=layout, final=final)
    fields = dict(raw=[raw], editable=[layout], screenshots={"iphone": [final]},
                  screenshot_sources={"iphone": [row]})
    manifest = dict(schema_version=2, scope="screenshots", release_type="first",
                    platforms=["iphone"], sizes={"iphone": [1206, 2622]}, locales={"en-US": fields})
    (package / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (package / "evidence.md").write_text("Pocket Plot simulator demo", encoding="utf-8")
    script = tmp / "smoke.ps1"
    script.write_text("\n".join([
        "param($APP_REPO, $Capture, $Package)",
        "$ErrorActionPreference = 'Stop'",
        install, "if ($LASTEXITCODE) { exit $LASTEXITCODE }",
        copy, render, "if ($LASTEXITCODE) { exit $LASTEXITCODE }",
        check, "exit $LASTEXITCODE",
    ]), encoding="utf-8-sig")
    subprocess.run(["pwsh", "-NoProfile", "-File", script, tmp / "App 项目", capture, package],
                   check=True, cwd=ROOT)
    with ZipFile(tmp / "真实截图 demo-review/downloads/release.zip") as archive:
        assert archive.read(raw) == capture.read_bytes()
        assert archive.read(layout) == (package / layout).read_bytes()
        assert archive.read(final) == (package / final).read_bytes()
        assert "index.html" in archive.namelist()
    with Image.open(package / final) as image:
        assert (image.size, image.mode) == ((1206, 2622), "RGB")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        smoke(Path(folder))
