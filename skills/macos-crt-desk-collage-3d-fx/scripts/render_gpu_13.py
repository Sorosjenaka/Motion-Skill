import os
import sys
import time
import shutil
import functools
import threading
import subprocess
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import cv2
import numpy as np
from playwright.sync_api import sync_playwright

PROJ_DIR = Path(r"D:\Video Experiment\ae_clone_13")
WEB_DIR = PROJ_DIR / "web3d"
ASSETS_DIR = PROJ_DIR / "assets"
REF_VIDEO = r"C:\Users\FATHUR\.gemini\antigravity\brain\a6f85481-b240-4163-af7a-417c3e1c288b\.user_uploaded\media_1795758214823_49f6ee9d.mp4"
ORIG_AUDIO = str(PROJ_DIR / "ref13_original_song.mp3")
OUT_VIDEO_D = r"D:\Video Experiment\GPU_Clone_13_Master_1x1_24fps.mp4"
OUT_VIDEO_W = r"c:\Users\FATHUR\Downloads\Video Experiment\GPU_Clone_13_Master_1x1_24fps.mp4"

# Prefer latest installed Chromium with hardware D3D11 WebGL2 GPU acceleration
CHROME_CANDIDATES = [
    r"C:\Users\FATHUR\AppData\Local\ms-playwright\chromium-1243\chrome-win64\chrome.exe",
    r"C:\Users\FATHUR\AppData\Local\ms-playwright\chromium-1228\chrome-win64\chrome.exe",
]
CHROME_PATH = next((p for p in CHROME_CANDIDATES if os.path.exists(p)), None)

W, H = 1080, 1080
FPS = 24.0
TOTAL_DUR = 9.875
TOTAL_FRAMES = int(round(TOTAL_DUR * FPS))  # 237 frames


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(PROJ_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, port


def open_gpu_page(pw, url: str):
    """Launch headless Chromium on HARDWARE D3D11 GPU (user explicitly authorized GPU!)."""
    launch_kwargs = {
        "headless": True,
        "args": [
            "--use-gl=angle",
            "--use-angle=d3d11",
            "--enable-webgl",
            "--enable-accelerated-2d-canvas",
            "--ignore-gpu-blocklist",
            "--disable-dev-shm-usage",
        ],
    }
    if CHROME_PATH:
        launch_kwargs["executable_path"] = CHROME_PATH
    browser = pw.chromium.launch(**launch_kwargs)
    page = browser.new_page(viewport={"width": W, "height": H})
    errors = []
    page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
    page.on("console", lambda m: errors.append(f"CONSOLE_{m.type}: {m.text}") if m.type == "error" else None)

    page.goto(url, wait_until="networkidle")
    try:
        page.wait_for_function("() => window.__APP_READY === true", timeout=15000)
    except Exception:
        print("CAPTURED PAGE ERRORS:", errors, flush=True)
        raise
    gpu_name = page.evaluate("() => window.__GPU_RENDERER")
    print(f"ACTIVE WEBGL2 GPU RENDERER: {gpu_name}", flush=True)
    return browser, page, errors


def capture_frame_bgr(page, t_sec: float) -> np.ndarray:
    page.evaluate("(t) => window.renderAtTime(t)", float(t_sec))
    png_bytes = page.screenshot(type="png")
    arr = np.frombuffer(png_bytes, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


def run_side_by_side_preview(tag: str = "v1"):
    out_dir = Path(rf"D:\Video Experiment\qc_gpu_clone_13_compare_{tag}")
    out_dir.mkdir(parents=True, exist_ok=True)
    server, port = start_server()
    url = f"http://127.0.0.1:{port}/web3d/index.html"
    cap = cv2.VideoCapture(REF_VIDEO)

    # 16 key diagnostic timestamps covering EVERY act & micro-beat of 13.mp4!
    times = [0.25, 0.85, 1.50, 2.25, 2.50, 3.00, 3.35, 3.95, 4.50, 4.85, 5.35, 5.80, 6.50, 7.00, 7.80, 8.65]
    rows = []
    t0 = time.time()
    with sync_playwright() as pw:
        browser, page, errors = open_gpu_page(pw, url)
        for ts in times:
            f_idx = int(round(ts * FPS))
            cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
            ok, ref_bgr = cap.read()
            if not ok:
                continue
            ref_r = cv2.resize(ref_bgr, (450, 450), interpolation=cv2.INTER_AREA)
            clone_bgr = capture_frame_bgr(page, ts)
            clone_r = cv2.resize(clone_bgr, (450, 450), interpolation=cv2.INTER_AREA)
            cv2.putText(ref_r, f"ORIG 13.mp4 @ {ts:.2f}s", (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 230, 255), 2, cv2.LINE_AA)
            cv2.putText(clone_r, f"GPU CLONE {tag.upper()} @ {ts:.2f}s", (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (80, 255, 120), 2, cv2.LINE_AA)
            rows.append(np.hstack([ref_r, clone_r]))
        browser.close()
        if errors:
            print("BROWSER ERRORS:", errors)
    cap.release()
    server.shutdown()

    for s_idx in range(0, len(rows), 4):
        grid = np.vstack(rows[s_idx:s_idx + 4])
        p = out_dir / f"compare_sheet_{s_idx // 4 + 1:02d}.jpg"
        cv2.imwrite(str(p), grid, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print("SAVED:", p)
    print(f"PREVIEW DONE in {time.time() - t0:.1f}s")


def render_full_master():
    server, port = start_server()
    url = f"http://127.0.0.1:{port}/web3d/index.html"
    t0 = time.time()

    cmd = [
        "ffmpeg", "-y", "-threads", "4",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", ORIG_AUDIO,
        "-map", "0:v:0", "-map", "1:a:0",
        "-t", f"{TOTAL_DUR:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart",
        OUT_VIDEO_D,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    with sync_playwright() as pw:
        browser, page, errors = open_gpu_page(pw, url)
        for fi in range(TOTAL_FRAMES):
            t_sec = fi / FPS
            bgr = capture_frame_bgr(page, t_sec)
            proc.stdin.write(bgr.tobytes())
            if fi % 40 == 0 or fi == TOTAL_FRAMES - 1:
                print(f"GPU Rendered {fi + 1}/{TOTAL_FRAMES} ({(fi + 1) / TOTAL_FRAMES * 100:.1f}%) in {time.time() - t0:.1f}s", flush=True)
        browser.close()
        if errors:
            print("BROWSER ERRORS:", errors)

    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg mux failed")
    server.shutdown()
    shutil.copy2(OUT_VIDEO_D, OUT_VIDEO_W)
    print(f"DONE! {OUT_VIDEO_D} & {OUT_VIDEO_W} rendered in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    if "--preview" in sys.argv:
        tag = sys.argv[sys.argv.index("--preview") + 1] if len(sys.argv) > sys.argv.index("--preview") + 1 else "v1"
        run_side_by_side_preview(tag)
    else:
        render_full_master()
