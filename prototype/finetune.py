"""Fine-tune the digit reader on OUR handwriting, then re-quantise to int8.
Input: one or more crops_*.json files exported from the app ("Export labelled cells").
Each crop = the exact 28x28 model input + the label from the writing sheet + page.
Usage: python3 finetune.py crops_P1.json crops_P2.json ... --test-page P3
Keeps 'replay' MNIST samples so the model doesn't forget other handwriting."""
import json, sys, base64
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith("--")]
test_page = sys.argv[sys.argv.index("--test-page") + 1] if "--test-page" in sys.argv else None
crops = []
for fn in args:
    if fn == test_page: continue
    crops += json.load(open(fn))
X = np.array([c["x"] for c in crops], np.float32); y = np.array([c["y"] for c in crops]); pg = np.array([c["page"] for c in crops])
te = pg == test_page if test_page else np.random.default_rng(0).random(len(y)) < 0.3
Xtr, ytr, Xte, yte = X[~te], y[~te], X[te], y[te]
m = np.load("model_float.npz"); W1, b1, W2, b2 = [m[k].astype(np.float32) for k in ("W1", "b1", "W2", "b2")]

def fwd(X, W1, b1, W2, b2):
    h = np.maximum(0, X @ W1 + b1); return h, h @ W2 + b2
def acc(X, y, *w): return float((fwd(X, *w)[1].argmax(1) == y).mean()) if len(y) else float("nan")
def q(W): s = np.abs(W).max() / 127.0; return np.clip(np.round(W / s), -127, 127).astype(np.int8), float(s)

before = acc(Xte, yte, W1, b1, W2, b2)
# replay: MNIST digits so the model keeps general handwriting
R = []; RY = []
for d in range(10):
    arr = np.array(json.load(open(f"node_modules/mnist/src/digits/{d}.json"))["data"], np.float32).reshape(-1, 784)[:150]
    R.append(arr); RY += [d] * len(arr)
R = np.vstack(R); RY = np.array(RY)
Xall = np.vstack([np.repeat(Xtr, 4, 0), R]); yall = np.concatenate([np.repeat(ytr, 4), RY])
rng = np.random.default_rng(1); lr = 0.01
for ep in range(15):
    idx = rng.permutation(len(yall))
    for s in range(0, len(idx), 64):
        b = idx[s:s + 64]; xb, yb = Xall[b], yall[b]
        h, o = fwd(xb, W1, b1, W2, b2)
        p = np.exp(o - o.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
        p[np.arange(len(yb)), yb] -= 1; p /= len(yb)
        gW2 = h.T @ p; gb2 = p.sum(0); dh = (p @ W2.T) * (h > 0); gW1 = xb.T @ dh; gb1 = dh.sum(0)
        W1 -= lr * gW1; b1 -= lr * gb1; W2 -= lr * gW2; b2 -= lr * gb2
after = acc(Xte, yte, W1, b1, W2, b2)
W1q, s1 = q(W1); W2q, s2 = q(W2)
after_q = acc(Xte, yte, W1q * s1, b1, W2q * s2, b2)
rep = json.load(open("model_report.json"))
rep.update({"finetune_train_cells": int(len(ytr)), "finetune_test_cells": int(len(yte)), "finetune_test_page": test_page,
            "own_handwriting_acc_before": round(before, 4), "own_handwriting_acc_after": round(after, 4), "own_handwriting_acc_after_int8": round(after_q, 4)})
print(json.dumps({k: rep[k] for k in rep if k.startswith(("finetune", "own"))}, indent=1))
json.dump({"W1": base64.b64encode(W1q.tobytes()).decode(), "s1": s1, "b1": [round(float(v), 6) for v in b1],
           "W2": base64.b64encode(W2q.tobytes()).decode(), "s2": s2, "b2": [round(float(v), 6) for v in b2],
           "shape": [784, 128, 10], "report": rep}, open("model_int8.json", "w"))
np.savez("model_float.npz", W1=W1, b1=b1, W2=W2, b2=b2)
print("Saved fine-tuned model_int8.json. Rebuild the app: python3 build_app.py")
