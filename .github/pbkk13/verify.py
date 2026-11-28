"""Create evidence from a live Laravel server and real terminal/browser windows."""

from contextlib import contextmanager
from pathlib import Path
import json
import os
import shlex
import shutil
import signal
import subprocess
import time
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright

PROJECT = Path.cwd()
TEMP = Path(os.environ["RUNNER_TEMP"]) / "pbkk13-verify"
EVIDENCE = Path(os.environ["GITHUB_WORKSPACE"]) / "pbkk13-evidence"
TEMP.mkdir(exist_ok=True)
EVIDENCE.mkdir(exist_ok=True)
BASE = "http://127.0.0.1:8000"

CHROME = shutil.which("google-chrome")
IMPORT = shutil.which("magick") or shutil.which("import")


def run(cmd):
    return subprocess.check_output(cmd, text=True).strip()


def wait_for(check, message, seconds=15):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        value = check()
        if value:
            return value
        time.sleep(0.20)
    raise RuntimeError(message)


def find_window(flag, pattern):
    search = subprocess.run(
        ["xdotool", "search", "--onlyvisible", flag, pattern],
        text=True,
        capture_output=True,
    )
    for candidate in search.stdout.splitlines():
        geometry = subprocess.run(
            ["xdotool", "getwindowgeometry", "--shell", candidate],
            text=True,
            capture_output=True,
        ).stdout
        sizes = dict(line.split("=", 1) for line in geometry.splitlines() if "=" in line)
        if int(sizes.get("WIDTH", 0)) > 500 and int(sizes.get("HEIGHT", 0)) > 120:
            return candidate
    return None


def screenshot_window(window_id, name):
    args = [IMPORT, "import"] if Path(IMPORT).name == "magick" else [IMPORT]
    subprocess.run(
        [*args, "-window", window_id, "-quality", "91", str(EVIDENCE / f"{name}.jpg")],
        check=True,
        timeout=10,
    )


def xterm(title, height, *command):
    return subprocess.Popen(
        ["xterm", "-T", title, "-geometry", f"113x{height}+20+20",
         "-fa", "DejaVu Sans Mono", "-fs", "12", "-bg", "#191821",
         "-fg", "#f1edf3", "-e", *command],
        cwd=PROJECT,
    )


def terminal(name, commands, *, height=17, timeout=120, show_log=True):
    script, status, log = (TEMP / f"{name}.{ext}" for ext in ("sh", "status", "log"))
    script.write_text("set -euo pipefail\n" + "\n".join(
        f"printf '\\033[38;5;215m$ %s\\033[0m\\n' {shlex.quote(command)}\n{command}\n"
        for command in commands
    ))
    title = f"PBKK 13 - {name}"
    proc = xterm(title, height, "bash", "-c",
        'bash "$1" 2>&1 | tee "$2"; rc=${PIPESTATUS[0]}; '
        'printf "\\n"; echo "$rc" > "$3"; read -r _',
        "pbkk13", str(script), str(log), str(status))
    try:
        wait_for(lambda: status.exists() and status.stat().st_size > 0,
                 f"Perintah tidak selesai: {name}", seconds=timeout)
        window = wait_for(lambda: find_window("--name", f"^{title}$"), "Jendela terminal hilang")
        screenshot_window(window, name)
        transcript = log.read_text(errors="replace")
        if show_log or status.read_text().strip() != "0":
            print(f"\n--- {name} ---\n{transcript}", flush=True)
        if status.read_text().strip() != "0":
            raise RuntimeError(f"Perintah gagal: {name}")
        return transcript
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def http_status(url):
    try:
        with urlopen(url, timeout=1) as response:
            return response.status
    except OSError:
        return None


@contextmanager
def live_server(name):
    title = f"PBKK 13 - {name}"
    pid_file = TEMP / f"{name}.pid"
    log = TEMP / f"{name}.log"
    command = "php artisan serve --host=127.0.0.1 --port=8000"
    proc = xterm(title, 12, "bash", "-c",
        'printf "\\033[38;5;215m$ %s\\033[0m\\n" "$1"; '
        '(echo "$BASHPID" > "$2"; exec bash -c "exec $1") 2>&1 | tee "$3"',
        "pbkk13", command, str(pid_file), str(log))
    try:
        wait_for(lambda: http_status(BASE + "/") == 200, "Laravel tidak siap")
        yield title
    except BaseException:
        if log.is_file():
            print(log.read_text(errors="replace"), flush=True)
        raise
    finally:
        if pid_file.is_file():
            try:
                os.kill(int(pid_file.read_text()), signal.SIGINT)
            except ProcessLookupError:
                pass
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=5)
        wait_for(lambda: http_status(BASE + "/") is None, "Port Laravel belum dilepas")


def chrome_capture(page, path, name, check):
    response = page.goto(BASE + path, wait_until="networkidle")
    assert response is not None and response.status == 200, f"{path} gagal"
    assert page.url == BASE + path, f"Alamat berubah: {page.url}"
    check()
    window = wait_for(lambda: find_window("--class", "chrome"), "Chrome tidak memiliki jendela")
    screenshot_window(window, name)
    print(f"BROWSER HTTP {response.status} {page.url}", flush=True)


versions = terminal("01-versi-php-composer", [
    "uname -sm", "php -v", "composer --version", "git --version"
], height=15)
terminal("02-buat-proyek-laravel", [
    'composer create-project laravel/laravel "$RUNNER_TEMP/pbkk13-scaffold/laravel-hello-world" "^13.0" --no-install --no-scripts --no-interaction --no-progress'
], height=12)
terminal("03-struktur-proyek", ["tree --noreport -d -L 2 -I 'vendor|node_modules|storage'"], height=27)
terminal("04-routes-web", ["nl -ba routes/web.php"], height=23)
# Composer pertama kali menyelesaikan dan mengunci versi di checkout pengujian.
subprocess.run(["composer", "update", "--no-interaction", "--prefer-dist", "--no-progress"], check=True)
subprocess.run(["composer", "validate", "--strict"], check=True)
subprocess.run(["composer", "check-platform-reqs"], check=True)
shutil.copyfile(".env.example", ".env")
subprocess.run(["php", "artisan", "key:generate"], check=True)
controllers = PROJECT / "app/Http/Controllers"
welcome = controllers / "WelcomeController.php"
site = controllers / "SiteController.php"
sources = {path: path.read_bytes() for path in (welcome, site)}
results = {}
try:
    for source in sources:
        source.unlink()
    terminal("05-artisan-make-controller", [
        "php artisan make:controller WelcomeController --ansi",
        "php artisan make:controller SiteController --ansi",
    ], height=12)
    welcome.write_bytes(sources[welcome])
    site.write_text(r"""<?php

namespace App\Http\Controllers;

class SiteController extends Controller
{
    public function haloJuga(): string
    {
        return 'halo juga, bro';
    }
}
""")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CHROME, headless=False,
            args=["--window-size=1320,925", "--window-position=35,25", "--no-first-run"],
        )
        page = browser.new_context(no_viewport=True).new_page()
        with live_server("server-string"):
            chrome_capture(page, "/halo-juga", "15-halo-juga-sebelum-blade",
                           lambda: expect(page.locator("body")).to_have_text("halo juga, bro"))
        site.write_bytes(sources[site])
        terminal("06-welcome-controller", ["nl -ba app/Http/Controllers/WelcomeController.php"], height=15)
        terminal("07-site-controller", ["nl -ba app/Http/Controllers/SiteController.php"], height=18)
        terminal("08-view-blade", ["nl -ba resources/views/site/halo_juga.blade.php"], height=26)
        terminal("09-artisan-route-list", ["php artisan --version", "php artisan route:list --ansi"], height=20)
        final_paths = [
            ("/helo", "12-helo", "Hello World"),
            ("/hello", "13-hello", "Hello World"),
            ("/halo", "14-halo", "Halo, bro"),
        ]
        with live_server("10-artisan-serve") as title:
            server_window = wait_for(lambda: find_window("--name", f"^{title}$"), "Terminal server hilang")
            screenshot_window(server_window, "10-artisan-serve")
            chrome_capture(page, "/", "11-halaman-utama",
                           lambda: expect(page.get_by_role("heading", level=1)).to_have_text("Hello World Laravel"))
            results["/"] = "Hello World Laravel"
            for path, name, greeting in final_paths:
                page.get_by_role("link").filter(has=page.locator(f'code:text-is("{path}")')).click()
                expect(page.locator("body")).to_have_text(greeting)
                expect(page).to_have_url(BASE + path)
                chrome_capture(page, path, name,
                               lambda: expect(page.locator("body")).to_have_text(greeting))
                results[path] = greeting
                page.go_back(wait_until="networkidle")
            page.locator('a[href="/halo-juga"]').click()
            expect(page.get_by_role("heading", level=1)).to_have_text("halo juga, bro")
            chrome_capture(page, "/halo-juga", "16-halo-juga-blade",
                           lambda: expect(page.get_by_role("heading", level=1)).to_have_text("halo juga, bro"))
            results["/halo-juga"] = "halo juga, bro"
            page.get_by_role("link", name="Kembali ke beranda").click()
            expect(page).to_have_url(BASE + "/")
            assert page.locator(".route-card").count() == 4
            mobile = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True)
            handset = mobile.new_page()
            for path, filename in [("/", "19-beranda-mobile.png"), ("/halo-juga", "20-halo-juga-mobile.png")]:
                reply = handset.goto(BASE + path, wait_until="networkidle")
                assert reply.status == 200
                assert handset.evaluate("document.documentElement.scrollWidth <= innerWidth")
                handset.screenshot(path=str(EVIDENCE / filename), full_page=True)
            mobile.close()
        with live_server("server-restart"):
            response = page.goto(BASE + "/", wait_until="networkidle")
            assert response.status == 200
            expect(page.get_by_role("heading", level=1)).to_have_text("Hello World Laravel")
        tests = terminal("17-artisan-feature-test", ["php artisan test --colors=always"], height=19)
        try:
            remote = "https://github.com/fazdy/PBKK---C/tree/verifikasi-pertemuan-13/Tugas/Tugas%20Pertemuan%2013"
            response = page.goto(remote, wait_until="domcontentloaded", timeout=20000)
            if response is None or response.status != 200:
                raise RuntimeError("GitHub tidak menampilkan cabang verifikasi")
            expect(page.get_by_role("link", name="laravel-hello-world", exact=True)).to_be_visible(timeout=12000)
            chrome_window = wait_for(lambda: find_window("--class", "chrome"), "Browser GitHub hilang")
            screenshot_window(chrome_window, "18-github-cabang-verifikasi")
        except Exception as exc:
            print(f"Screenshot GitHub belum tersedia: {exc}", flush=True)
        browser.close()
finally:
    for path, content in sources.items():
        path.write_bytes(content)

summary = {
    "os": run(["uname", "-sm"]),
    "php": run(["php", "-r", "echo PHP_VERSION;"]),
    "composer": run(["composer", "--version", "--no-ansi"]),
    "laravel": run(["php", "artisan", "--version", "--no-ansi"]),
    "chrome": run(["google-chrome", "--version"]),
    "browser": results,
    "restart": True,
    "tests": tests,
}
(EVIDENCE / "hasil-verifikasi.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
print(f"PBKK13_RESULT {json.dumps(summary, ensure_ascii=False)}", flush=True)
