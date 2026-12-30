"""Optional file:// integration test for the bilingual Mac fixture. Requires Playwright."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
from zipfile import ZipFile

from playwright.sync_api import sync_playwright


def test_review(engine, folder, executable=None):
    with TemporaryDirectory() as temp:
        root = Path(temp) / "移动后 # offline"
        shutil.copytree(folder, root)
        browser = engine.launch(executable_path=executable)
        page = browser.new_page(viewport={"width": 1300, "height": 910}, offline=True)
        page.set_default_timeout(4500)
        # Leave the system clipboard alone and inspect the exact argument instead.
        page.add_init_script("""Object.defineProperty(navigator,"clipboard",{value:{
          writeText: async value=>{window.copied=value}}})""")
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("request", lambda req: errors.append(req.url) if not req.url.startswith("file:") else None)
        page.goto((root / "index.html").as_uri())
        assert not errors, errors
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        langs = manifest["locales"]
        page.get_by_text("English", exact=True).click()
        assert page.locator("h1").inner_text() == "Pocket Plot"
        page.get_by_text("对照", exact=True).click()
        assert page.locator("#copy .field").first.locator(".value").all_text_contents() == ["口袋花圃", "Pocket Plot"]
        page.locator("#copy .field").nth(3).locator("button").first.click()
        assert page.evaluate("window.copied") == langs["zh-Hans"]["description"]
        assert str(len(langs["zh-Hans"]["keywords"].encode())) + " / 100 字节" in page.locator("#copy").inner_text()
        page.locator("#shots").get_by_text("原图", exact=True).click()
        page.locator("#shots .picture").nth(1).click()
        assert page.locator("#large").get_attribute("src").endswith("raw/zh-Hans-02.png")
        page.locator("#tools").get_by_text("成图", exact=True).click()
        assert page.locator("#large").get_attribute("src").endswith("zh-Hans/macos/02.png")
        page.locator("#tools").get_by_text("1:1 / 适应").click()
        assert page.locator("#large").get_attribute("class") == "zoom"
        page.keyboard.press("Escape")
        page.locator("#shots").get_by_text("成图", exact=True).click()
        page.locator("summary").first.click()
        assert page.get_by_text(langs["en-US"]["aso"]).is_visible()
        assert page.locator("#checks").get_attribute("open") is not None
        page.wait_for_function("Array.from(document.querySelectorAll('main img')).every(i=>i.complete && i.naturalWidth)")
        for selector in ("#shots figure a[download]", "#shots a[download$='.zip']", "#all a"):
            link = page.locator(selector).first
            with page.expect_download() as download:
                link.click()
            item = download.value
            path = root / link.get_attribute("href")
            assert item.path().read_bytes() == path.read_bytes()
            if path.suffix == ".zip":
                with ZipFile(path) as archive:
                    if selector == "#all a":
                        archive.extractall(Path(temp) / "extract")
                    else:
                        assert archive.namelist() == langs["zh-Hans"]["screenshots"]["macos"]
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.goto((Path(temp) / "extract/index.html").as_uri())
        assert page.locator("#all").inner_text() == "整包已解压"
        assert page.evaluate("Array.from(document.querySelectorAll('main img')).every(i=>i.naturalWidth)")
        assert not errors, errors
        browser.close()
        print(engine.name, "PASS file:// offline, copy payload, bilingual, zoom, 3 downloads, mobile, unpacked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", type=Path)
    parser.add_argument("--chromium")
    args = parser.parse_args()
    with sync_playwright() as p:
        test_review(p.chromium, args.delivery, args.chromium)
        test_review(p.webkit, args.delivery)
