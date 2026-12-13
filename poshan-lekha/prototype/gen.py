"""Generate synthetic Anganwadi children (WHO-standard-based growth histories), planted errors,
the printable register template (PDF), the facilitator's writing sheet (PDF) and data.json for the app.
All children are synthetic."""
import json, datetime, math
import numpy as np
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

rng = np.random.default_rng(2026)
SCAN = datetime.date(2026, 12, 13)
T = "who_tables/"
def load(f, key):
    d = json.load(open(T + f))
    return {float(r[key]): (float(r["L"]), float(r["M"]), float(r["S"])) for r in d}
WHO = {
    "lhfa": {"M": load("lhfa_boys_0_5_zscores.json", "Month"), "F": load("lhfa_girls_0_5_zscores.json", "Month")},
    "wfl": {"M": load("wfl_boys_0_2_zscores.json", "Length"), "F": load("wfl_girls_0_2_zscores.json", "Length")},
    "wfh": {"M": load("wfh_boys_2_5_zscores.json", "Height"), "F": load("wfh_girls_2_5_zscores.json", "Height")},
    "wfa": {"M": load("wfa_boys_0_5_zscores.json", "Month"), "F": load("wfa_girls_0_5_zscores.json", "Month")},
}
def lms(tab, x):
    ks = sorted(tab); x = min(max(x, ks[0]), ks[-1])
    lo = max(k for k in ks if k <= x); hi = min(k for k in ks if k >= x)
    if hi == lo: return tab[lo]
    t = (x - lo) / (hi - lo); a, b = tab[lo], tab[hi]
    return tuple(a[i] + t * (b[i] - a[i]) for i in range(3))
def inv(L, M, S, z): return M * (1 + L * S * z) ** (1 / L) if L != 0 else M * math.exp(S * z)
def wtab(sex, age_mo): return WHO["wfl" if age_mo < 24 else "wfh"][sex]

def months_between(d0, d1):
    m = (d1.year - d0.year) * 12 + d1.month - d0.month
    if d1.day < d0.day: m -= 1
    return m

pages, roster = [], {}
for p in range(1, 7):
    rows = []
    decl = int(rng.integers(0, 10))
    for r in range(10):
        sex = "F" if rng.random() < 0.5 else "M"
        age = int(rng.integers(9, 57))
        dob = (SCAN - datetime.timedelta(days=int(age * 30.44 + rng.integers(2, 20))))
        age = months_between(dob, SCAN)
        zh = float(np.clip(rng.normal(-1.55, 1.1), -3.8, 1.8))  # ~35% stunting, close to NFHS-5 (35.5%) and Poshan Tracker (33.5-38.9%)
        zw = float(np.clip(rng.normal(-0.7, 0.8), -2.9, 1.5))  # ~5% wasting, close to Poshan Tracker monthly figures (5.0-5.5%)
        if r == decl: zw = float(rng.uniform(-1.75, -1.4))
        hist = []
        for k in range(4, -1, -1):
            a = age - k
            h = inv(*lms(WHO["lhfa"][sex], a), zh) + rng.normal(0, 0.25)
            z_now = zw
            if r == decl and k == 0: z_now = zw - float(rng.uniform(1.0, 1.3))
            w = inv(*lms(wtab(sex, a), h), z_now + rng.normal(0, 0.12))
            hist.append({"age": a, "h": round(h, 1), "w": round(w, 1)})
        cur = hist.pop()
        code = f"C{p}{r:02d}"
        roster[code] = {"sex": sex, "dob": dob.isoformat(), "history": hist}
        rows.append({"row": r + 1, "code": code, "sex": sex, "dob": dob.isoformat(),
                     "true": {"age": age, "h": cur["h"], "w": cur["w"]}, "decliner": r == decl})
    # planted errors
    kinds = ["transpose", "swap", "age", "slip", "shrink"]
    chosen = rng.choice(kinds, size=3 if p > 1 else 2, replace=False)
    targets = rng.choice([i for i in range(10) if i != decl], size=len(chosen), replace=False)
    for row in rows:
        row["written"] = dict(row["true"]); row["error"] = None
    for kind, ti in zip(chosen, targets):
        row = rows[int(ti)]; tr = row["true"]; w = dict(tr)
        if kind == "transpose":
            s = f"{tr['w']:.1f}"; a, b = s.split(".")
            a = a.zfill(2); w["w"] = float(f"{a[1]}{a[0]}.{b}") if a[0] != a[1] else float(f"{a}.{b}") + 3
        elif kind == "swap":
            w["h"], w["w"] = tr["w"], tr["h"]
            if w["w"] >= 100: kind = "shrink"; w = dict(tr); w["h"] = round(tr["h"] - 3.0, 1)
        elif kind == "age":
            w["age"] = tr["age"] + int(rng.choice([-4, -3, 3, 4]))
        elif kind == "slip":
            s = f"{tr['w']:.1f}"; d = s[-1]; nd = {"1": "7", "7": "1", "4": "9", "9": "4", "3": "8", "8": "3", "5": "6", "6": "5", "0": "6", "2": "7"}[d]
            w["w"] = float(s[:-1] + nd)
        elif kind == "shrink":
            w["h"] = round(tr["h"] - 3.0, 1)
        row["written"] = w; row["error"] = str(kind)
    pages.append({"page": f"P{p}", "rows": rows})

# ---------- geometry (mm, top-left origin, A4 landscape) ----------
MK = 12.0
MARKERS = [(15, 15), (282, 15), (15, 195), (282, 195)]  # centres: TL, TR, BL, BR
BW, BH = 9.0, 10.0
ROW0, RH = 52.0, 13.5
FIELDS = {"age": [110, 120], "h": [140, 150, 160, 176], "w": [198, 208, 224]}  # box left edges; last box = decimal
geom = {"markers": MARKERS, "box": [BW, BH], "rows": []}
for r in range(10):
    y = ROW0 + r * RH + 1.75
    geom["rows"].append({f: [[x, y, BW, BH] for x in xs] for f, xs in FIELDS.items()})

def draw_template(c, page, live_row=None):
    W, H = landscape(A4)
    Y = lambda y: H - y * mm
    for (cx, cy) in MARKERS:
        c.setFillGray(0); c.rect((cx - MK / 2) * mm, Y(cy + MK / 2), MK * mm, MK * mm, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 13); c.drawString(28 * mm, Y(22), "Growth Register (demo)  -  Anganwadi Centre: DEMO-001  -  Month: Dec 2026")
    c.setFont("Helvetica", 9); c.drawString(28 * mm, Y(29), f"Page {page['page']}   -   SYNTHETIC CHILDREN FOR DEMONSTRATION ONLY   -   Poshan Lekha, Team Pragathi")
    c.drawRightString(270 * mm, Y(22), "Write one digit per box")
    c.setFont("Helvetica-Bold", 9)
    heads = [(28, "S.No"), (40, "Child code"), (66, "Sex"), (78, "Date of birth"), (110, "Age (months)"), (140, "Height / length (cm)"), (198, "Weight (kg)")]
    for x, t in heads: c.drawString(x * mm, Y(47), t)
    c.setLineWidth(0.4); c.setStrokeGray(0.55)
    for r, row in enumerate(page["rows"]):
        y = ROW0 + r * RH
        c.line(26 * mm, Y(y + RH), 272 * mm, Y(y + RH))
        c.setFont("Helvetica", 10.5); c.setFillGray(0)
        c.drawString(29 * mm, Y(y + 8.5), str(row["row"])); c.drawString(40 * mm, Y(y + 8.5), row["code"])
        c.drawString(67 * mm, Y(y + 8.5), row["sex"]); c.drawString(78 * mm, Y(y + 8.5), datetime.date.fromisoformat(row["dob"]).strftime("%d-%m-%Y"))
        c.setStrokeGray(0.35); c.setLineWidth(0.6)
        for f, xs in FIELDS.items():
            for i, x in enumerate(xs):
                c.rect(x * mm, Y(y + 1.75 + BH), BW * mm, BH * mm, fill=0, stroke=1)
            if f in ("h", "w"):
                dx = xs[-2] + BW + (xs[-1] - xs[-2] - BW) / 2
                c.circle(dx * mm, Y(y + 1.75 + BH - 1.5), 0.7 * mm, fill=1, stroke=0)
        c.setStrokeGray(0.55); c.setLineWidth(0.4)
        if live_row is not None and r == live_row:
            c.setFont("Helvetica-Oblique", 8); c.drawString(236 * mm, Y(y + 8.5), "<- live demo row")

c = canvas.Canvas("Register_Template.pdf", pagesize=landscape(A4))
for pg in pages:
    draw_template(c, pg, live_row=9 if pg["page"] == "P1" else None); c.showPage()
c.save()

# facilitator writing sheet
c = canvas.Canvas("Writing_Sheet.pdf", pagesize=A4)
W, H = A4
for pg in pages:
    c.setFont("Helvetica-Bold", 14); c.drawString(20 * mm, H - 20 * mm, f"Writing sheet - page {pg['page']} (copy these values exactly into the boxes)")
    c.setFont("Helvetica", 9); c.drawString(20 * mm, H - 27 * mm, "Red rows contain a planted error - write the value shown, NOT the true value. Synthetic children only.")
    y = H - 40 * mm
    c.setFont("Helvetica-Bold", 10)
    for x, t in [(20, "Row"), (32, "Code"), (52, "Age"), (70, "Height"), (95, "Weight"), (122, "Planted error (true value)")]: c.drawString(x * mm, y, t)
    y -= 8 * mm
    for row in pg["rows"]:
        wr, tr = row["written"], row["true"]
        live = pg["page"] == "P1" and row["row"] == 10
        c.setFillColorRGB(0.8, 0.1, 0.05) if row["error"] else c.setFillGray(0)
        c.setFont("Helvetica-Bold" if row["error"] else "Helvetica", 11)
        c.drawString(20 * mm, y, str(row["row"])); c.drawString(32 * mm, y, row["code"])
        if live:
            c.drawString(52 * mm, y, "(leave blank - written live in front of judges)")
        else:
            c.drawString(52 * mm, y, str(wr["age"])); c.drawString(70 * mm, y, f"{wr['h']:.1f}"); c.drawString(95 * mm, y, f"{wr['w']:.1f}")
            if row["error"]:
                c.setFont("Helvetica", 9); c.drawString(122 * mm, y, f"{row['error']}  (true: age {tr['age']}, h {tr['h']:.1f}, w {tr['w']:.1f})")
            elif row["decliner"]:
                c.setFillColorRGB(0.1, 0.4, 0.7); c.setFont("Helvetica", 9); c.drawString(122 * mm, y, "real decline (not an error) - should get 'Confirm & refer'")
        y -= 9 * mm
    c.setFillGray(0)
    if pg["page"] == "P1":
        r10 = pg["rows"][9]["true"]
        c.setFont("Helvetica", 9); c.drawString(20 * mm, y - 4 * mm, f"Live row 10 true values: age {r10['age']}, height {r10['h']:.1f}, weight {r10['w']:.1f}. Judge picks a mistake; write it; scan.")
    c.showPage()
c.save()

json.dump({"scan_date": SCAN.isoformat(), "roster": roster, "pages": pages, "geom": geom}, open("data.json", "w"))
who_out = {}
for ind, d in WHO.items():
    who_out[ind] = {sx: [[k, *v] for k, v in sorted(t.items())] for sx, t in d.items()}
json.dump(who_out, open("who.json", "w"))
allz=[]
zs_h=[];zs_w=[]
rng2=np.random.default_rng(1)
for _ in range(20000):
    zs_h.append(np.clip(rng2.normal(-1.55,1.1),-3.8,1.8)); zs_w.append(np.clip(rng2.normal(-0.7,0.8),-2.9,1.5))
prev={"stunting_pct":round(float(np.mean(np.array(zs_h)<-2))*100,1),"wasting_pct":round(float(np.mean(np.array(zs_w)<-2))*100,1)}
json.dump(prev,open("synthetic_prevalence.json","w")); print("prevalence", prev)
print("pages", len(pages), "errors", sum(1 for p in pages for r in p["rows"] if r["error"]))
for r in pages[0]["rows"]: print(r["code"], r["true"], r["written"], r["error"], r["decliner"])
