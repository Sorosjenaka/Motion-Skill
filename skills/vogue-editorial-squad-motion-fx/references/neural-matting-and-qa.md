# Neural Matting, Hair Cleanup & Zero-Defect QA Gate

Battle-tested rules derived directly from visual zoom audits across obsidian `#06070A`, deep crimson `#B91C1C`, dark purple, and pure Swiss paper `#F4F4F5`.

---

## 1. CPU-Safe `birefnet-general-lite` vs `birefnet-general` & Classical GrabCut

- **Never use classical GrabCut with rectangular core seeds** (`abs(xn - 0.5) < 0.24`): dark-on-dark suits (`Jultoshi/Phantom`) produce boxy grey neck/boot artifacts, and `#2E2E2E` studio backdrops leave jagged crust along kimono folds on pure white paper (`Soros`).
- **Avoid full `birefnet-general` (973 MB) on ~8 GB RAM Windows laptops**: ONNX Runtime `BFCArena` attempts an 822 MB contiguous allocation and throws `ONNXRuntimeError: BFCArena::AllocateRawInternal Failed to allocate memory`.
- **Golden Pattern (`rembg 2.0.87` + `birefnet-general-lite`)**:

```python
import onnxruntime as ort
from rembg import new_session, remove

sess_opts = ort.SessionOptions()
sess_opts.enable_cpu_mem_arena = False
sess_opts.enable_mem_pattern = False
sess_opts.intra_op_num_threads = 4
sess_opts.inter_op_num_threads = 1
session = new_session("birefnet-general-lite", sess_opts=sess_opts, providers=["CPUExecutionProvider"])
```

- Runs cleanly in ~60–100s per cutout at low peak RAM inside `ep001_diorama_preview\.venv\Scripts\python.exe`. Use `--skip name1,name2,...` when iterating on individual characters.

---

## 2. Edge Decontamination, Hair Pockets & Multi-Pose Sheet Isolation

1. **RGB Edge Decontamination (`decontaminate_edges_rgba`)**:
   - After `1–2px` morphological ellipse trim + `0.45` Gaussian AA blur + `alpha_floor` (`30–42`), copy the nearest opaque interior RGB (`solid_thresh=232`, `cv2.distanceTransformWithLabels`) outward into semi-transparent boundary pixels (`dist <= 6.5`). Eliminates 100% of dark halos over `#F4F4F5` white paper.
2. **Upscale Before Matting on Low-Res Grid Sheets (`segment_phantom_clean`)**:
   - Crop single views (`[0:356, 0:512]` / `[382:738, 512:1024]`), upscale `3x` via `cv2.INTER_LANCZOS4` + `cv2.bilateralFilter(d=9, sigmaColor=20, sigmaSpace=20)` BEFORE passing into `birefnet-general-lite`.
3. **Neighbor Pose Pre-Masking Before Matting**:
   - Multi-pose sprite sheets often have Pose 2 ponytails (`Gaya Soros.jpg`) or outstretched fingertips (`Mascot Optimum Gaya.jpg`, `crop[600:830, 652:]`) invading Pose 1's bounding box. Paint intruding regions to the border background median (`bg_col`) BEFORE calling `remove(...)`.
4. **Surgical Trapped Hair-Gap Cleanup (`clean_soros_hair_bg_pockets`)**:
   - At `1024x1024` neural input, tiny 2–3px background wedges trapped between pointed hair spikes or hairline loops can survive initial segmentation.
   - Clean specifically in outer hair-tip zones (`zone_a`, `zone_bell_pocket`, `zone_b`, `zone_c`, `zone_d`) using **strict `AND` saturation + warmness guards**:
     - Protect purple accessories (`r - b` is near zero for purple, so `zone_b` MUST require `sat < 16 & abs(warm) < 16`!).
     - Peel remaining dark edge crescents (`edge_outer & lum < 88 & sat < 36`) in non-tassel hair zones, clean broken 1px loop specks (`MORPH_OPEN`), seal tiny `< 45 px` pinholes, then re-run `decontaminate_edges_rgba`.
5. **Selective Non-Fading Crimson Color Lock in B&W (`detect_dikzy_crimson_hair_mask`)**:
   - Use RGB ratio `r / (max(g, b) + 1.0) >= 1.90` with `g < 95.0` and `b < 98.0` inside forehead bangs ROI (`yy 0.115..0.295`, `xx 0.390..0.620`), isolating largest connected component so warm peach forehead skin (`G >= 101`) never turns red while keeping the bangs richly saturated in `make_vogue_bw_hq`.
6. **Chibi Proportions & Clean Hands on AI-Generated Heroes**:
   - When generating costumed variants (e.g., Sunday European trench coat, Dikzy clean hands): explicitly specify **~1:1 chibi head-to-body ratio**, **goggles pushed high onto forehead above eyes**, and **smooth anatomically rounded chibi fingers (zero skin webbing)**. Audit every raw render via `read_file` BEFORE running neural matting.

---

## 3. Mandatory Pre-Completion Hard Gate Checklist

1. **Checkpoint 1 (Cutouts)**:
   - Run `qc_frame_crosscheck.py --cutouts-dir ... --out ...` -> confirm `"cutout_issues": []`.
   - Visually inspect 4× zoom strip (`out/qa/fix_v4_zoom_audit.png` + `neural_cutout_zoom_audit.png`) on **dark purple, crimson, and pure white paper `#F5F4F4`**.
2. **Checkpoint 2 (Key Beat Stills)**:
   - Run `npx tsc --noEmit` (`0` errors) and `npx remotion bundle src/index.ts --out-dir out/qa/vogue22_bundle`.
   - Render key Beat frames (`npx remotion still`) and visually verify headroom, label accuracy (`SUNDAY`), clean hands, and hair edges BEFORE rendering all 660 frames.
3. **Checkpoint 3 (Final Render & Integrity)**:
   - `ffprobe -count_frames`: `nb_read_frames=660`, `1920x1080`, `30/1`, `22.000000s`, matching `SHA256` on workspace & root `.mp4` copies.
   - `volumedetect`: `max_volume <= -1.0 dB` (target ~`-4.0 dB`).
   - `qc_frame_crosscheck.py --interval 0.25`: `"black_frames": []`, `"frozen_runs": []`.
   - Inspect ALL generated `qc_sheet_*.jpg` AND play the final `.mp4` directly via `read_file`.
