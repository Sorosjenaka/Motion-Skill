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

BASE_DIR = Path(r"D:\Video Experiment\optimum_bento_19")
REF_VIDEO = Path(r"C:\Users\FATHUR\.gemini\antigravity\brain\a6f85481-b240-4163-af7a-417c3e1c288b\.user_uploaded\media_1795846287316_bc05d361.mp4")
AUDIO_WAV = BASE_DIR / "audio_19_original.wav"
OUT_PRIMARY = Path(r"D:\Video Experiment\Optimum_Bento_19_GPU_5x4_30fps.mp4")
OUT_DOWNLOADS = Path(r"c:\Users\FATHUR\Downloads\Video Experiment\Optimum_Bento_19_GPU_5x4_30fps.mp4")

WIDTH = 1080
HEIGHT = 892
FPS = 30.0
DURATION = 12.333333
TOTAL_FRAMES = 370

# 12 exact diagnostic timestamps covering EVERY SINGLE ONE of the 12 shots of 19.mp4!
PREVIEW_TIMES = [
    0.40, 1.35, 2.55, 3.45,
    4.12, 4.55, 5.45, 6.22,
    6.90, 7.58, 8.35, 9.40,
    10.65, 11.90,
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
        "-frames:v", "1", "-vf", "scale=540:446:flags=lanczos",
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

        im_ref = Image.open(ref_png).convert("RGB").resize((540, 446), Image.Resampling.LANCZOS)
        im_gpu = Image.open(gpu_png).convert("RGB").resize((540, 446), Image.Resampling.LANCZOS)

        pair = Image.new("RGB", (1088, 484), (14, 14, 18))
        pair.paste(im_ref, (0, 38))
        pair.paste(im_gpu, (548, 38))
        d = ImageDraw.Draw(pair)
        d.text((12, 11), f"ORIG 19.mp4 @ t={ts:.2f}s", fill=(255, 225, 110))
        d.text((560, 11), f"OPTIMUM BENTO ({tag}) @ t={ts:.2f}s", fill=(194, 242, 52))
        pairs.append(pair)

    # Assemble into 4 clean sheets (4 pairs per sheet, last sheet 2 pairs)
    for s in range(4):
        chunk = pairs[s * 4:(s + 1) * 4]
        if not chunk:
            break
        rows = (len(chunk) + 1) // 2
        sheet = Image.new("RGB", (2176, rows * 484), (8, 8, 12))
        for k, p in enumerate(chunk):
            sheet.paste(p, ((k % 2) * 1088, (k // 2) * 484))
        sheet_path = out_dir / f"sheet_{s + 1:02d}.jpg"
        sheet.save(sheet_path, quality=92)
        print(f"[PREVIEW] Saved {sheet_path}")


def run_master(page):
    assert AUDIO_WAV.exists(), f"Missing audio: {AUDIO_WAV}"
    raw_mp4 = BASE_DIR / "Optimum_Bento_19_GPU_5x4_30fps_tmp.mp4"

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
        "-f", "image2pipe", "-vcodec", "png", "-framerate", f"{FPS:.3f}", "-i", "-",
        "-i", str(AUDIO_WAV),
        "-map", "0:v:0", "-map", "1:a:0",
        "-t", f"{DURATION:.6f}",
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
            if (f + 1) % 75 == 0 or f == TOTAL_FRAMES - 1:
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
