from pathlib import Path
import base64
import hashlib
import sys
import zlib

groups = {
    "lock": ["composer.lock"],
    "terminal-1": [
        "01-versi-php-composer.jpg", "02-buat-proyek-laravel.jpg",
        "03-struktur-proyek.jpg", "04-routes-web.jpg", "05-artisan-make-controller.jpg",
    ],
    "terminal-2": [
        "06-welcome-controller.jpg", "07-site-controller.jpg", "08-view-blade.jpg",
        "09-artisan-route-list.jpg", "10-artisan-serve.jpg", "17-artisan-feature-test.jpg",
        "hasil-verifikasi.json",
    ],
    "browser-1": ["11-halaman-utama.jpg", "12-helo.jpg", "13-hello.jpg"],
    "browser-2": [
        "14-halo.jpg", "15-halo-juga-sebelum-blade.jpg", "16-halo-juga-blade.jpg",
    ],
    "mobile": ["19-beranda-mobile.png", "20-halo-juga-mobile.png"],
}
for name in groups[sys.argv[1]]:
    payload = (Path("pbkk13-transfer") / name).read_bytes()
    data = base64.b64encode(zlib.compress(payload)).decode("ascii")
    print(f"PBKK13_FILE {name} {len(payload)} {hashlib.sha256(payload).hexdigest()}", flush=True)
    for start in range(0, len(data), 3600):
        print("PBKK13_DATA " + data[start:start+3600], flush=True)
    print("PBKK13_END", flush=True)
