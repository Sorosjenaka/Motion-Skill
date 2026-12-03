import argparse
import hashlib
import http.server
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

BASE_DIR = Path(r"D:\Video Experiment\optimum_arcade_18")
REF_VIDEO = Path(r"C:\Users\FATHUR\.gemini\antigravity\brain\a6f85481-b240-4163-af7a-417c3e1c288b\.user_uploaded\media_1795834871849_d495f10c.mp4")
AUDIO_WAV = BASE_DIR / "audio_18_original.wav"
OUT_PRIMARY = Path(r"D:\Video Experiment\Optimum_Arcade_18_GPU_9x16_30fps.mp4")
OUT_DOWNLOADS = Path(r"c:\Users\FATHUR\Downloads\Video Experiment\Optimum_Arcade_18_GPU_9x16_30fps.mp4")

WIDTH = 1080
HEIGHT = 1920
FPS = 30.0
DURATION = 22.10
TOTAL_FRAMES = int(round(DURATION * FPS))  # 663 frames exact!

# 16 key diagnostic timestamps covering EVERY SINGLE ONE of the 8 micro-worlds!
PREVIEW_TIMES = [
    0.55, 1.15, 1.72, 2.28,
    2.74, 3.14, 4.45, 5.48,
    6.02, 6.55, 7.25, 8.95,
    10.66, 13.55, 16.50, 19.80,
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, format, *args):
        pass


def start_server():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def extract_ref_frame(ts, out_png):
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
        "-ss", f"{ts:.3f}", "-i", str(REF_VIDEO),
        "-frames:v", "1", "-vf", "scale=450:800:flags=lanczos",
        str(out_png),
    ]
    subprocess.run(cmd, check=True)


def run_preview(page, tag):
    out_dir = BASE_DIR / f"qc_preview_{tag}"
    out_dir.mkdir(parents=True, exist_ok=True)
    pairs = []
    for idx, ts in enumerate(PREVIEW_TIMES):
        page.evaluate(f"window.renderAtTime({ts:.4f})")
        gpu_png = out_dir / f"gpu_{idx:02d}_{ts:.2f}s.png"
        ref_png = out_dir / f"ref_{idx:02d}_{ts:.2f}s.png"
        page.locator("#gl").screenshot(path=str(gpu_png))
        extract_ref_frame(ts, ref_png)

        im_ref = Image.open(ref_png).convert("RGB").resize((450, 800), Image.Resampling.LANCZOS)
        im_gpu = Image.open(gpu_png).convert("RGB").resize((450, 800), Image.Resampling.LANCZOS)

        pair = Image.new("RGB", (908, 838), (14, 14, 18))
        pair.paste(im_ref, (0, 38))
        pair.paste(im_gpu, (458, 38))
        d = ImageDraw.Draw(pair)
        d.text((12, 11), f"ORIG 18.mp4 @ t={ts:.2f}s", fill=(255, 225, 110))
        d.text((470, 11), f"OPTIMUM 9:16 ({tag}) @ t={ts:.2f}s", fill=(100, 245, 255))
        pairs.append(pair)

    for s in range(4):
        sheet = Image.new("RGB", (1816, 1676), (8, 8, 12))
        for k in range(4):
            p = pairs[s * 4 + k]
            gx = (k % 2) * 908
            gy = (k // 2) * 838
            sheet.paste(p, (gx, gy))
        sheet_path = out_dir / f"sheet_{s + 1:02d}.jpg"
        sheet.save(sheet_path, quality=92)
        print(f"[PREVIEW] Saved {sheet_path}")


def run_master(page):
    assert AUDIO_WAV.exists(), f"Missing audio: {AUDIO_WAV}"
    raw_mp4 = BASE_DIR / "Optimum_Arcade_18_GPU_9x16_30fps_tmp.mp4"

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
        "-f", "image2pipe", "-vcodec", "png", "-framerate", f"{FPS:.3f}", "-i", "-",
        "-i", str(AUDIO_WAV),
        "-map", "0:v:0", "-map", "1:a:0",
        "-t", f"{DURATION:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart",
        str(raw_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    loc = page.locator("#gl")

    try:
        for f in range(TOTAL_FRAMES):
            ts = f / FPS
            page.evaluate(f"window.renderAtTime({ts:.6f})")
            png_bytes = loc.screenshot(type="png")
            proc.stdin.write(png_bytes)
            if (f + 1) % 100 == 0 or f == TOTAL_FRAMES - 1:
                elapsed = time.time() - t0
                fps_eff = (f + 1) / max(elapsed, 0.001)
                eta = (TOTAL_FRAMES - (f + 1)) / max(fps_eff, 0.001)
                print(
                    f"[RENDER] {f + 1}/{TOTAL_FRAMES} ({(f + 1) * 100.0 / TOTAL_FRAMES:.1f}%) "
                    f"| {fps_eff:.2f} fps | elapsed {elapsed:.1f}s | ETA {eta:.1f}s",
                    flush=True,
                )
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")

    shutil.copy2(raw_mp4, OUT_PRIMARY)
    OUT_DOWNLOADS.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(raw_mp4, OUT_DOWNLOADS)
    raw_mp4.unlink(missing_ok=True)

    h1 = hashlib.sha256(OUT_PRIMARY.read_bytes()).hexdigest()
    h2 = hashlib.sha256(OUT_DOWNLOADS.read_bytes()).hexdigest()
    print(f"[DONE] Primary:   {OUT_PRIMARY} ({OUT_PRIMARY.stat().st_size:,} bytes) SHA256={h1[:16]}...")
    print(f"[DONE] Downloads: {OUT_DOWNLOADS} ({OUT_DOWNLOADS.stat().st_size:,} bytes) SHA256={h2[:16]}...")
    print(f"[DONE] SHA256_MATCH={h1 == h2}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", type=str, default=None, help="Preview tag (e.g. v1)")
    args = ap.parse_args()

    httpd, port = start_server()
    url = f"http://127.0.0.1:{port}/web3d/index.html"
    print(f"[SERVER] Serving {BASE_DIR} at {url}", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=d3d11",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--no-sandbox",
            ],
        )
        context = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
        page = context.new_page()
        page.on("pageerror", lambda err: print(f"[PAGEERROR] {err}", file=sys.stderr))
        page.on("console", lambda msg: print(f"[CONSOLE {msg.type}] {msg.text}") if msg.type == "error" else None)

        page.goto(url, wait_until="networkidle", timeout=60000)
        page.wait_for_function("() => window.__APP_READY === true || !!window.__APP_ERROR", timeout=60000)
        app_err = page.evaluate("window.__APP_ERROR || null")
        if app_err:
            raise RuntimeError(f"Scene init error: {app_err}")

        gpu_name = page.evaluate("window.__GPU_RENDERER || 'unknown'")
        print(f"[GPU] Active WebGL2 Renderer: {gpu_name}", flush=True)

        if args.preview:
            run_preview(page, args.preview)
        else:
            run_master(page)

        browser.close()
    httpd.shutdown()


if __name__ == "__main__":
    main()
