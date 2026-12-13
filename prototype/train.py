"""Train the Poshan Lekha digit reader: a ~100k-parameter neural network (784-128-10),
then quantise weights to int8 and report size/accuracy before and after.
Data: MNIST subset shipped in the npm `mnist` package (10k real handwritten digits)."""
import json, base64, time, sys
import numpy as np, cv2
from sklearn.neural_network import MLPClassifier

rng = np.random.default_rng(7)

def prep(ink):
    """ink: 2-D float array, 1 = ink. Returns 784 vector in MNIST style.
    MUST match prep() in app.js."""
    m = ink > 0.25
    if m.sum() < 3:
        return np.zeros(784, np.float32)
    ys, xs = np.where(m)
    crop = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape
    s = 20.0 / max(h, w)
    nh, nw = max(1, round(h * s)), max(1, round(w * s))
    crop = cv2.resize(crop.astype(np.float32), (nw, nh), interpolation=cv2.INTER_AREA)
    out = np.zeros((28, 28), np.float32)
    tot = crop.sum()
    cy = (crop.sum(1) * np.arange(nh)).sum() / tot
    cx = (crop.sum(0) * np.arange(nw)).sum() / tot
    oy, ox = int(round(14 - cy)), int(round(14 - cx))
    for yy in range(nh):
        ty = yy + oy
        if 0 <= ty < 28:
            for xx in range(nw):
                tx = xx + ox
                if 0 <= tx < 28:
                    out[ty, tx] = crop[yy, xx]
    mx = out.max()
    return (out / mx if mx > 0 else out).reshape(-1)

def augment(img):
    img = cv2.resize(img, (56, 56), interpolation=cv2.INTER_LINEAR)
    ang = rng.uniform(-14, 14); sc = rng.uniform(0.8, 1.15)
    M = cv2.getRotationMatrix2D((28, 28), ang, sc)
    M[:, 2] += rng.uniform(-3, 3, 2)
    img = cv2.warpAffine(img, M, (56, 56))
    k = rng.integers(0, 3)
    if k == 1: img = cv2.dilate(img, np.ones((3, 3), np.uint8))
    if k == 2: img = cv2.erode(img, np.ones((2, 2), np.uint8))
    if rng.random() < 0.5: img = cv2.GaussianBlur(img, (3, 3), 0)
    img = np.clip(img + rng.normal(0, 0.05, img.shape), 0, 1)
    return img

X, y = [], []
for d in range(10):
    arr = np.array(json.load(open(f"node_modules/mnist/src/digits/{d}.json"))["data"], np.float32).reshape(-1, 28, 28)
    for a in arr:
        X.append(a); y.append(d)
X = np.array(X); y = np.array(y)
idx = rng.permutation(len(X)); X, y = X[idx], y[idx]
ntest = 1500
Xte_raw, yte = X[:ntest], y[:ntest]
Xtr_raw, ytr = X[ntest:], y[ntest:]

t0 = time.time()
Xtr, Ytr = [], []
for a, l in zip(Xtr_raw, ytr):
    Xtr.append(prep(a)); Ytr.append(l)
    for _ in range(3):
        Xtr.append(prep(augment(a))); Ytr.append(l)
Xtr = np.array(Xtr); Ytr = np.array(Ytr)
Xte = np.array([prep(a) for a in Xte_raw])
Xte_aug = np.array([prep(augment(a)) for a in Xte_raw])
print("data", Xtr.shape, f"{time.time()-t0:.0f}s")

clf = MLPClassifier(hidden_layer_sizes=(128,), activation="relu", alpha=1e-4, batch_size=128,
                    learning_rate_init=1e-3, max_iter=40, early_stopping=True, n_iter_no_change=5, random_state=1)
t0 = time.time(); clf.fit(Xtr, Ytr); print(f"train {time.time()-t0:.0f}s, epochs {clf.n_iter_}")

W1, W2 = clf.coefs_; b1, b2 = clf.intercepts_
nparams = W1.size + W2.size + b1.size + b2.size

def fwd(X, W1, b1, W2, b2):
    h = np.maximum(0, X @ W1 + b1); return (h @ W2 + b2).argmax(1)

def q(W):
    s = np.abs(W).max() / 127.0
    return np.clip(np.round(W / s), -127, 127).astype(np.int8), float(s)

W1q, s1 = q(W1); W2q, s2 = q(W2)
acc_f = (fwd(Xte, W1, b1, W2, b2) == yte).mean()
acc_q = (fwd(Xte, W1q * s1, b1, W2q * s2, b2) == yte).mean()
accA_f = (fwd(Xte_aug, W1, b1, W2, b2) == yte).mean()
accA_q = (fwd(Xte_aug, W1q * s1, b1, W2q * s2, b2) == yte).mean()
size_f = nparams * 4; size_q = W1q.size + W2q.size + (b1.size + b2.size) * 4 + 8
report = {
    "params": int(nparams), "float32_bytes": int(size_f), "int8_bytes": int(size_q),
    "test_n": int(ntest), "acc_float32": round(float(acc_f), 4), "acc_int8": round(float(acc_q), 4),
    "acc_float32_distorted": round(float(accA_f), 4), "acc_int8_distorted": round(float(accA_q), 4),
    "data": "MNIST subset (npm 'mnist' package, 10k digits), held-out 1500",
}
print(json.dumps(report, indent=1))
model = {"W1": base64.b64encode(W1q.tobytes()).decode(), "s1": s1, "b1": [round(float(v), 6) for v in b1],
         "W2": base64.b64encode(W2q.tobytes()).decode(), "s2": s2, "b2": [round(float(v), 6) for v in b2],
         "shape": [784, 128, 10], "report": report}
json.dump(model, open("model_int8.json", "w"))
json.dump(report, open("model_report.json", "w"), indent=1)
np.savez("model_float.npz", W1=W1, b1=b1, W2=W2, b2=b2)
