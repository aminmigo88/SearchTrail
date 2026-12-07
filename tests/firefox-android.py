"""Exercise the packaged XPI through Firefox on a connected Android emulator."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Event, Thread

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, NoSuchShadowRootException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.support.ui import WebDriverWait

REPO = Path(__file__).resolve().parents[1]
REACTIVATED = Event()


class AndroidOptions(webdriver.FirefoxOptions):
    def to_capabilities(self):
        caps = super().to_capabilities()
        # Start Android Firefox on a blank page and skip its first-run onboarding.
        caps["moz:firefoxOptions"]["androidIntentArguments"] = [
            "-a", "android.intent.action.VIEW", "-d", "about:blank", "--ez", "automationtest", "true",
        ]
        return caps


class Fixture(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/source-active-again":
            REACTIVATED.set()
            self.send_response(204)
            self.end_headers()
            return
        super().do_GET()


def write_page(folder, name, body):
    html = '<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1">'
    (folder / name).write_text(html + f"<title>{name}</title>" + body, encoding="utf-8")


def exercise(browser, url, video_assistant):
    wait = WebDriverWait(browser, 20, ignored_exceptions=(
        NoSuchElementException, NoSuchShadowRootException, StaleElementReferenceException,
    ))

    def control(selector, host="[data-searchtrail]"):
        return wait.until(lambda d: d.find_element(By.CSS_SELECTOR, host).shadow_root.find_element(By.CSS_SELECTOR, selector))

    browser.get(url + "/search.html")
    source = browser.current_window_handle
    control(".launcher")
    # Record the return from inside the original document. Switching WebDriver's
    # selected window to inspect it would itself activate the tab and mask failures.
    browser.execute_script("""
      let left = false;
      document.addEventListener('visibilitychange', () => {
        if (document.hidden) left = true;
        else if (left) fetch('/source-active-again');
      });
    """)
    browser.find_element(By.ID, "result").click()
    child = wait.until(lambda d: next((h for h in d.window_handles if h != source), None))
    browser.switch_to.window(child)
    wait.until(lambda d: d.current_url == url + "/result.html")
    control(".launcher")
    browser.find_element(By.ID, "next").click()
    wait.until(lambda d: d.current_url == url + "/detail.html")
    control(".menu-launcher").click()
    wait.until(lambda d: len(d.find_element(By.CSS_SELECTOR, "[data-searchtrail]").shadow_root.find_elements(
        By.CSS_SELECTOR, ".tree .on-path")) == 3)
    control(".nav button:nth-child(3)").click()
    control(".page:not([hidden]) button.primary").click()
    assert control(".page:not([hidden]) .visit .open").get_attribute("title") == url + "/detail.html"
    control(".launcher:not(.menu-launcher)").click()
    wait.until(lambda d: d.current_url == url + "/result.html")
    control(".launcher:not(.menu-launcher)").click()
    assert REACTIVATED.wait(12), "The original search tab did not become visible"
    browser.switch_to.window(source)
    browser.close()
    browser.switch_to.window(child)
    control(".launcher:not(.menu-launcher)").click()
    wait.until(lambda d: d.current_url == url + "/search.html")
    print("PASS: two kinds of navigation, branching ancestry, bookmark, open and closed source returns.", flush=True)

    if video_assistant:
        assert browser.install_addon(video_assistant, temporary=True) == "asistente-video@ffox.local"
        browser.find_element(By.ID, "media").click()
        control(".launcher")
        browser.find_element(By.ID, "play").click()
        wait.until(lambda d: d.execute_script("return document.querySelector('video').currentTime > 0"))
        control("button", '[data-asistente-video="fab"]').click()
        wait.until(lambda d: d.execute_script("return !!document.fullscreenElement"))
        browser.execute_script("return document.exitFullscreen()")
        control(".launcher:not(.menu-launcher)").click()
        wait.until(lambda d: d.current_url == url + "/search.html")
        print("PASS: playing video, Video Assistant floating button and fullscreen, SearchTrail return.", flush=True)


def main():
    xpi, = (REPO / "dist").glob("*-firefox-android-unsigned.xpi")
    with TemporaryDirectory() as name:
        folder = Path(name)
        write_page(folder, "search.html", '<a id="result" href="result.html" target="_blank">Result</a> <a id="media" href="video.html">Video</a>')
        write_page(folder, "result.html", '<a id="next" href="detail.html">Details</a>')
        write_page(folder, "detail.html", "<p>Details</p>")
        companion = os.environ.get("VIDEO_ASSISTANT_XPI")
        if companion:
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=s=320x180:d=2",
                            "-c:v", "libvpx", "-an", str(folder / "fixture.webm")], check=True)
            write_page(folder, "video.html", '<video muted loop playsinline width="300" src="fixture.webm"></video>'
                       '<button id="play" onclick="document.querySelector(\'video\').play()">Play</button>')
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Fixture, directory=name))
        port = server.server_port
        Thread(target=server.serve_forever, daemon=True).start()
        subprocess.run(["adb", "reverse", f"tcp:{port}", f"tcp:{port}"], check=True)
        try:
            options = AndroidOptions()
            options.enable_mobile(android_package="org.mozilla.firefox")
            service = Service(executable_path=os.environ["GECKODRIVER"])
            with webdriver.Firefox(options=options, service=service) as browser:
                print("Firefox Android", browser.capabilities["browserVersion"], flush=True)
                addon_id = browser.install_addon(str(xpi), temporary=True)
                assert addon_id == "searchtrail@aminmigo88.github.io", addon_id
                exercise(browser, f"http://127.0.0.1:{port}", companion)
        finally:
            subprocess.run(["adb", "reverse", "--remove", f"tcp:{port}"], check=False)
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
