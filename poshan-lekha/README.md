# Poshan Lekha

**Snap the register. Catch the wrong digit.**

Poshan Lekha is an offline, open-weight check for Anganwadi growth data. A worker photographs a register page. A small model we trained ourselves reads every handwritten digit. Growth Guard then checks each value against WHO limits, the child's own history and her date of birth. The worker confirms only the two or three values that look wrong, before they are entered in Poshan Tracker.

Team Pragathi (NY27-089) · ACM-W India NariYukti 2027 · theme: *Small Models, Big Impact*
Hafsa Nayeem (lead) · Nali Venkata Sowmya · Rumiza M Sutar · Mentor: Dr. P R Anisha · Stanley College of Engineering and Technology for Women, Hyderabad

> All children in this repository are **synthetic**. No real child data is used or stored.

## Try it in 10 seconds
Open `dist/PoshanLekha_Demo.html` in Chrome. It works offline and needs no install.
- **Tab 1, Snap & verify:** choose a page, then click **Load sample photo**, or upload a photo of a filled page.
- **Tab 2, Type by hand:** the manual typing race; typed values get the same checks.
- **Tab 3, Results & proof:** five checking policies compared, plus model size and accuracy before and after int8.
- **Tab 4, See inside:** corner marks, the straightened page, the 28×28 model inputs, the rules that fired, the decision map, and the three output groups.

## Repository layout
| Folder | Contents |
|---|---|
| `dist/` | Built single-file prototype (`PoshanLekha_Demo.html`) |
| `prototype/` | Source: model training, fine-tuning, synthetic data, sample photos, app source |
| `print/` | `Register_Template.pdf` (print and fill) and `Writing_Sheet.pdf` (what to write; team only) |
| `presentation/` | Round 2 deck (PPTX and PDF), slide-by-slide script, technical walkthrough video |
| `research/` | Round 2 research audit with sources |
| `tests/` | Playwright scripts that run the app headless and evaluate the sample photos |

## How it works
| Step | What happens | Tech | AI? |
|---|---|---|---|
| Capture | Photo of a printed register page (4 corner marks) | phone or laptop camera | – |
| Align | Find the corner marks, compute a homography, cut out 90 digit boxes | JS geometry (same maths as OpenCV `findHomography`) | – |
| Read | Each box → 28×28 → network 784-128-10 → digit and confidence | own model, 101,770 params, int8, about 100 KB | **yes** |
| Check | Age vs date of birth, WHO z-scores (LMS), change since last month, swapped or confusable digits | Growth Guard rules | – |
| Decide | Ask only if implausible, or if the reading is unsure and history doesn't confirm it; at most 3 cards | fusion score | – |
| Output | Refer (SAM/MAM) · Re-check · Ready to enter, in Poshan Tracker's order; CSV export | – | – |

## Measured results (13 Dec 2026)
- **Digit model:** 101,770 parameters. 398 KB (float32) → 100 KB (int8). Accuracy 97.0% → 97.0% on 1,500 held-out MNIST digits.
- **30 sample photos** (6 pages × 5 handwriting sets): 885 values, 154 errors.

| Policy | Values asked | Errors caught |
|---|---|---|
| Confidence only (<90%) | 109 | 45 / 154 |
| Child-history rules | 124 | 119 / 154 |
| **Poshan Lekha (fused)** | **137** | **120 / 154** |

Honest finding: the child's own history does most of the work. What we miss are small (about 0.5 kg or cm) confident misreads. The sample photos use real handwritten MNIST digits the model never trained on; they are not field data.

## Rebuild everything
```bash
pip install -r requirements.txt
cd prototype
npm install                      # MNIST digits (and Playwright for tests)
python3 gen.py                   # synthetic children, Register_Template.pdf, Writing_Sheet.pdf, data.json
python3 train.py                 # trains and quantises the digit model -> model_int8.json, model_float.npz
python3 samples.py               # sample photos -> samples.json (add a seed for more: python3 samples.py 11)
python3 build_app.py             # builds PoshanLekha_Demo.html (copy it to ../dist/)
```

## Fine-tune on real handwriting
1. Print `print/Register_Template.pdf` and fill pages from `print/Writing_Sheet.pdf`. Use a different writer for each page.
2. Scan each page in the app and click **Export labelled cells**. You get `crops_P1.json` and so on.
3. Put the files in `prototype/` and run `python3 finetune.py crops_P1.json crops_P2.json crops_P3.json --test-page P3`.
4. Run `python3 build_app.py` to rebuild.

## Synthetic data: why, and what is real
- **Why synthetic:** India's DPDP Act 2023, Section 9, requires verifiable parental consent before processing a child's personal data. There is also no public child-level Poshan Tracker data.
- **What is real:** human handwriting (MNIST now, our own next), register columns based on MWCD's SAM identification and tracking format (letter of 14 Sep 2020), and the WHO Child Growth Standards.
- **Calibration:** the synthetic children are calibrated to about 34% stunting and 5% wasting (NFHS-5: 35.5% stunting; Poshan Tracker: about 5% wasting).
- **The template is ours.** It is not an official register, and layouts vary by state.

## Roadmap
- **20 Dec:** 15–20 real writers and fine-tuning.
- **5 Jan:** Android app (Kotlin + LiteRT, int8), with encrypted storage.
- **15 Jan:** field visit to nearby Hyderabad Anganwadis for blank register formats and worker feedback.
- **29 Jan finale:** on-phone demo, a Poshan Tracker entry-screen mock-up, and an open release.

## Limits
- It cannot fix biased scales or deliberate falsification.
- It has not been field-tested yet.
- There is no Poshan Tracker integration, because there is no public API. We export a list in its order.

See `CONTRIBUTING.md` to add changes.
