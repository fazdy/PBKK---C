from pathlib import Path
import base64
import hashlib
import sys
import zlib

groups = {
    "app": [
        "08-view-blade.jpg", "09-artisan-route-list.jpg", "11-halaman-utama.jpg",
        "12-helo.jpg", "13-hello.jpg", "14-halo.jpg", "15-halo-juga-sebelum-blade.jpg",
        "16-halo-juga-blade.jpg",
    ],
    "github": ["18-github-main.jpg"],
}
for name in groups[sys.argv[1]]:
    payload = (Path("pbkk13-transfer") / name).read_bytes()
    data = base64.b64encode(zlib.compress(payload)).decode("ascii")
    print(f"PBKK13_FILE {name} {len(payload)} {hashlib.sha256(payload).hexdigest()}", flush=True)
    for start in range(0, len(data), 3600):
        print("PBKK13_DATA " + data[start:start+3600], flush=True)
    print("PBKK13_END", flush=True)
