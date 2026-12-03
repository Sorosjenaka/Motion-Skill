import os
import re

studio = r"D:\Video Experiment\shortform-9x16-studio"
t = open(os.path.join(studio, "src/config/iosOptimumTimeline.ts"), encoding="utf-8").read()
m = open(os.path.join(studio, "src/components/ios/IosLiquidModules.tsx"), encoding="utf-8").read()
r = open(os.path.join(studio, "src/components/ios/IosCameraAndKineticRig.tsx"), encoding="utf-8").read()
c = open(os.path.join(studio, "src/compositions/OptimumIosLiquidUi4Squad16x9.tsx"), encoding="utf-8").read()

paths = re.findall(r"'(assets/[^']+)'", t)
missing = [p for p in paths if not os.path.exists(os.path.join(studio, "public", p))]
assert not missing, f"Missing assets: {missing}"
print(f"Verified {len(paths)} asset paths exist on Disk D.")

keys = re.findall(r"^\s+([a-zA-Z0-9_]+):\s+'assets/ios_optimum_sunday/", t, re.M)
pose_keys = [k for k in keys if k not in ("logo3dClean", "wordmarkWhite")]
uses = []
for k in pose_keys:
    hits_m = len(re.findall(r"IOS_ASSETS\.poses\." + k + r"\b", m))
    hits_t = len(re.findall(r"IOS_ASSETS\.poses\." + k + r"\b", t))
    total = hits_m + hits_t
    uses.append((k, total))
    assert total == 1, f"Pose {k} used {total} times (must be exact 1x for 0% reuse)!"
print(f"Verified {len(uses)}/{len(uses)} unique hero poses (0% reuse): {[k for k, _ in uses]}")

forbidden = [
    "optimum_clean",
    "baster",
    "dikzy",
    "kedrick",
    "kendrick",
    "tinashe",
    "lany",
    "thanks for 1k",
    "1,007",
    "\u221e",
]
blob = (t + "\n" + m + "\n" + r + "\n" + c).lower()
bad = [w for w in forbidden if w in blob]
assert not bad, f"Forbidden words/assets found: {bad}"
print("Forbidden string & brand audit PASSED cleanly (0 hits).")
