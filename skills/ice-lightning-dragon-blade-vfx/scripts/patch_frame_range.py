import os, sys, time, subprocess, shutil
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np

WORK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK)
import render_ice_lightning_dragon_1080p60 as R

PATCH_START = 231  # 3.850s (start of Act 4)
PATCH_END   = 306  # 5.100s (well after eyelid fully opens at 4.77s)

def main():
    t0 = time.time()
    src_mp4 = R.VIDEO_ONLY
    tmp_mp4 = src_mp4.replace('.mp4', '_patched.mp4')

    print(f'Re-rendering {PATCH_END - PATCH_START} patched frames [{PATCH_START}..{PATCH_END-1}] with 4 CPU-Safe workers...')
    with ProcessPoolExecutor(max_workers=4) as ex:
        patched = dict(ex.map(R._worker_render_bytes, range(PATCH_START, PATCH_END)))
    print(f'Patched frames rendered in {time.time() - t0:.1f}s. Streaming clean 880-frame contiguous encode...')

    cap = cv2.VideoCapture(src_mp4)
    assert cap.isOpened(), 'Cannot open source VideoOnly MP4!'
    proc = subprocess.Popen([
        'ffmpeg', '-y', '-threads', '4',
        '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{R.W}x{R.H}', '-r', f'{R.FPS}', '-i', '-',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p',
        tmp_mp4
    ], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for fi in range(R.TOTAL_FRAMES):
        ok, bgr = cap.read()
        assert ok, f'Missing source frame {fi}'
        if fi in patched:
            proc.stdin.write(patched[fi])
        else:
            proc.stdin.write(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).tobytes())
    cap.release()
    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0, 'FFmpeg patch encode failed!'
    shutil.move(tmp_mp4, src_mp4)
    print(f'DONE! Seamlessly patched 880-frame VideoOnly -> {src_mp4} in {time.time() - t0:.1f}s')

if __name__ == '__main__':
    main()
