import os, sys, subprocess, hashlib, shutil

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:12].upper()

def run_gate(mp4_path, qc_dir, trans_start, trans_end, deliver_dir):
    os.makedirs(qc_dir, exist_ok=True)
    CF = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    base = os.path.splitext(os.path.basename(mp4_path))[0]
    # 1. 0.25s full contact sheet
    s025 = os.path.join(qc_dir, f"{base}_025s.jpg")
    subprocess.run([
        "ffmpeg", "-y", "-threads", "4", "-i", mp4_path, "-frames:v", "1",
        "-vf", "fps=4,scale=260:-2,drawtext=text='%{pts\\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.65,tile=8x11",
        "-q:v", "3", s025
    ], capture_output=True, creationflags=CF, check=True)
    # 2. 0.10s transition zoom sheet
    s010 = os.path.join(qc_dir, f"{base}_010s_trans.jpg")
    subprocess.run([
        "ffmpeg", "-y", "-threads", "4", "-ss", str(trans_start), "-to", str(trans_end), "-i", mp4_path, "-frames:v", "1",
        "-vf", "fps=10,scale=300:-2,drawtext=text='%{pts\\:hms}':x=4:y=4:fontsize=15:fontcolor=lime:box=1:boxcolor=black@0.65,tile=4x5",
        "-q:v", "3", s010
    ], capture_output=True, creationflags=CF, check=True)
    # 3. Audio loudness / peak + stream check
    r_vol = subprocess.run(["ffmpeg", "-threads", "4", "-i", mp4_path, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, creationflags=CF)
    vol_lines = [l.strip() for l in r_vol.stderr.splitlines() if "mean_volume" in l or "max_volume" in l]
    r_pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,duration", "-of", "compact=p=0", mp4_path], capture_output=True, text=True, creationflags=CF)
    # 4. Deliver byte-exact copy to D:\Video Experiment\VIDEO MOTIONS\
    dst = os.path.join(deliver_dir, os.path.basename(mp4_path))
    shutil.copy2(mp4_path, dst)
    h1, h2 = sha256_file(mp4_path), sha256_file(dst)
    assert h1 == h2, "SHA256 mismatch!"
    print(f"=== HARD GATE: {base} ===")
    print("STREAMS:", r_pr.stdout.strip().replace("\n", " | "))
    print("AUDIO:", " | ".join(vol_lines))
    print(f"DELIVERED: {dst} ({os.path.getsize(dst)/(1024*1024):.2f} MB, SHA256={h2})")
    print("SHEETS:", s025, "|", s010)

if __name__ == "__main__":
    run_gate(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), r"D:\Video Experiment\VIDEO MOTIONS")
