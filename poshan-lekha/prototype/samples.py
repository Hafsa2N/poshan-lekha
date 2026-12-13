"""Make phone-photo-like sample images of filled register pages (fallback for the live demo).
Digits are real handwritten MNIST digits from the HELD-OUT split (never used in training)."""
import json, subprocess, base64, os
import numpy as np, cv2
rng = np.random.default_rng(7)
X, y = [], []
for d in range(10):
    arr = np.array(json.load(open(f"node_modules/mnist/src/digits/{d}.json"))["data"], np.float32).reshape(-1, 28, 28)
    for a in arr: X.append(a); y.append(d)
X = np.array(X); y = np.array(y)
idx = rng.permutation(len(X)); X, y = X[idx], y[idx]
Xte, yte = X[:1500], y[:1500]
pool = {d: list(Xte[yte == d]) for d in range(10)}
import sys
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 99
r2 = np.random.default_rng(SEED)

D = json.load(open("data.json")); G = D["geom"]
os.makedirs("samples", exist_ok=True)
subprocess.run(["pdftoppm", "-r", "110", "-png", "Register_Template.pdf", "samples/tpl"], check=True)
files = sorted(f for f in os.listdir("samples") if f.startswith("tpl"))
PX = 110 / 25.4
out = {}
for pi, (pg, fn) in enumerate(zip(D["pages"], files)):
    img = cv2.imread("samples/" + fn).astype(np.float32)
    for ri, row in enumerate(pg["rows"]):
        if pg["page"] == "P1" and ri == 9: continue
        W = row["written"]
        strs = {"age": str(W["age"]).rjust(2), "h": f"{W['h']:.1f}".replace(".", "").rjust(4), "w": f"{W['w']:.1f}".replace(".", "").rjust(3)}
        for f, s in strs.items():
            for k, ch in enumerate(s):
                if ch == " ": continue
                x, yb, bw, bh = G["rows"][ri][f][k]
                dig = pool[int(ch)][r2.integers(0, len(pool[int(ch)]))]
                sz = int(bh * PX * r2.uniform(0.75, 0.9))
                g = cv2.resize(dig, (sz, sz), interpolation=cv2.INTER_LINEAR)
                cx = int((x + bw / 2) * PX + r2.normal(0, 1.2)); cy = int((yb + bh / 2) * PX + r2.normal(0, 1.2))
                x0, y0 = cx - sz // 2, cy - sz // 2
                ink = np.array([110, 40, 25], np.float32)  # BGR dark blue pen
                reg = img[y0:y0 + sz, x0:x0 + sz]
                a = g[..., None] * 0.9
                img[y0:y0 + sz, x0:x0 + sz] = reg * (1 - a) + ink * a
    h, w = img.shape[:2]
    # phone-photo look: perspective, shading, blur, noise, background
    pad = 80
    canvas = np.full((h + 2 * pad, w + 2 * pad, 3), (95, 120, 140), np.float32)
    canvas[pad:pad + h, pad:pad + w] = img
    H, Wd = canvas.shape[:2]
    src = np.float32([[0, 0], [Wd, 0], [0, H], [Wd, H]])
    j = lambda: r2.uniform(-35, 35)
    dst = np.float32([[j(), j()], [Wd + j(), j()], [j(), H + j()], [Wd + j(), H + j()]])
    M = cv2.getPerspectiveTransform(src, dst)
    canvas = cv2.warpPerspective(canvas, M, (Wd, H), borderValue=(80, 100, 120))
    yy, xx = np.mgrid[0:H, 0:Wd]
    shade = 0.78 + 0.22 * (xx / Wd) * (0.6 + 0.4 * yy / H)
    canvas = canvas * shade[..., None]
    canvas = cv2.GaussianBlur(canvas, (3, 3), 0.8) + r2.normal(0, 4, canvas.shape)
    canvas = np.clip(canvas, 0, 255).astype(np.uint8)
    path = f"samples/{pg['page']}_photo.jpg"
    cv2.imwrite(path, canvas, [cv2.IMWRITE_JPEG_QUALITY, 82])
    out[pg["page"]] = "data:image/jpeg;base64," + base64.b64encode(open(path, "rb").read()).decode()
json.dump(out, open("samples.json" if SEED == 99 else f"samples_{SEED}.json", "w"))
print({k: len(v) // 1024 for k, v in out.items()})
