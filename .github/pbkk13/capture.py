from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen
import os
import re
import shutil
import signal
import subprocess
import sys
import time

from playwright.sync_api import expect, sync_playwright

ROOT = Path(os.environ["GITHUB_WORKSPACE"])
OUT = ROOT / "pbkk13-transfer"
OUT.mkdir(exist_ok=True)
BASE = "http://127.0.0.1:8000"
TEMP = Path(os.environ["RUNNER_TEMP"])


def wait_for(function, label, seconds=20):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        result = function()
        if result is not None:
            return result
        time.sleep(0.25)
    raise RuntimeError(label)


def window(flag, pattern):
    result = subprocess.run(["xdotool", "search", "--onlyvisible", flag, pattern],
                            capture_output=True, text=True)
    for candidate in result.stdout.splitlines():
        geometry = subprocess.check_output(
            ["xdotool", "getwindowgeometry", "--shell", candidate], text=True)
        width = re.search(r"^WIDTH=(\d+)$", geometry, re.MULTILINE)
        if width and int(width[1]) > 700:
            return candidate
    return None


def screenshot(win, filename):
    subprocess.run(["xdotool", "windowraise", win], check=True)
    subprocess.run(["xdotool", "windowfocus", "--sync", win], check=True, timeout=5)
    time.sleep(0.2)
    magick = shutil.which("magick")
    cmd = [magick, "import"] if magick else [shutil.which("import")]
    subprocess.run([*cmd, "-window", win, "-quality", "91", str(OUT / filename)],
                   check=True, timeout=10)


def url_ok(url):
    try:
        with urlopen(url, timeout=1) as response:
            return response.status
    except OSError:
        return None


@contextmanager
def server():
    with (TEMP / "pbkk13-serve.log").open("w+") as log:
        proc = subprocess.Popen(
            ["php", "artisan", "serve", "--host=127.0.0.1", "--port=8000", "--tries=0"],
            stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
        )
        try:
            assert wait_for(lambda: url_ok(BASE + "/"), "Server Laravel belum siap") == 200
            yield
        except BaseException:
            log.seek(0)
            print(log.read(), flush=True)
            raise
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                proc.wait(timeout=8)


def terminal(filename, command, lines):
    title = filename
    status = TEMP / (filename + ".status")
    proc = subprocess.Popen(
        ["xterm", "-T", title, "-geometry", f"120x{lines}+20+20",
         "-fa", "DejaVu Sans Mono", "-fs", "12", "-fg", "#f3eff4",
         "-bg", "#191821", "-e", "bash", "-c",
         'printf "\\033[38;5;215m$ %s\\033[0m\\n" "$1"; '
         'bash -c "$1"; echo "$?" > "$2"; read -r _',
         "pbkk13", command, str(status)])
    try:
        wait_for(lambda: status.exists() and status.stat().st_size or None, "Terminal belum selesai")
        assert status.read_text().strip() == "0"
        screenshot(wait_for(lambda: window("--name", title), "Terminal hilang"), filename)
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def chrome_shot(page, filename):
    page.screenshot()
    screenshot(wait_for(lambda: window("--class", "chrome"), "Chrome tidak terlihat"), filename)


def route(page, path, filename, expected, heading=False):
    response = page.goto(BASE + path, wait_until="networkidle")
    assert response is not None and response.status == 200 and page.url == BASE + path
    locator = page.get_by_role("heading", level=1) if heading else page.locator("body")
    expect(locator).to_have_text(expected)
    chrome_shot(page, filename)
    print(f"Chrome HTTP 200 {page.url}", flush=True)


mode = sys.argv[1]
with sync_playwright() as playwright:
    if mode == "app":
        terminal("08-view-blade.jpg", "nl -ba resources/views/site/halo_juga.blade.php", 34)
        terminal("09-artisan-route-list.jpg", "php artisan --version && php artisan route:list --no-ansi", 20)
    browser = playwright.chromium.launch(
        executable_path=shutil.which("google-chrome"),
        headless=False,
        args=["--window-size=1320,1040", "--window-position=30,24",
              "--no-first-run", "--disable-features=Translate"],
    )
    page = browser.new_context(no_viewport=True).new_page()
    if mode == "app":
        source = Path("app/Http/Controllers/SiteController.php")
        final_source = source.read_bytes()
        try:
            source.write_text(r"""<?php
namespace App\Http\Controllers;

class SiteController extends Controller
{
    public function haloJuga(): string
    {
        return 'halo juga, bro';
    }
}
""")
            with server():
                route(page, "/halo-juga", "15-halo-juga-sebelum-blade.jpg", "halo juga, bro")
        finally:
            source.write_bytes(final_source)
        with server():
            route(page, "/", "11-halaman-utama.jpg", "Hello World Laravel", heading=True)
            route(page, "/helo", "12-helo.jpg", "Hello World")
            route(page, "/hello", "13-hello.jpg", "Hello World")
            route(page, "/halo", "14-halo.jpg", "Halo, bro")
            route(page, "/halo-juga", "16-halo-juga-blade.jpg", "halo juga, bro", heading=True)
    else:
        target = "https://github.com/fazdy/PBKK---C/tree/main/Tugas/Tugas%20Pertemuan%2013"
        response = page.goto(target, wait_until="domcontentloaded", timeout=35000)
        assert response is not None and response.status == 200 and page.url == target
        try:
            expect(page.locator('a[href$="/laravel-hello-world"]:visible').first).to_be_visible(timeout=18000)
            expect(page.locator('a[href$="/Laporan_Tugas_Pertemuan_13_PBKK.html"]:visible').first).to_be_visible(timeout=8000)
            expect(page.locator('a[href$="/screenshots"]:visible').first).to_be_visible(timeout=8000)
        except AssertionError:
            print("GitHub title:", page.title(), flush=True)
            print(page.locator("body").inner_text()[:1800], flush=True)
            raise
        chrome_shot(page, "18-github-main.jpg")
        print(f"Folder terverifikasi {page.url}", flush=True)
    browser.close()
