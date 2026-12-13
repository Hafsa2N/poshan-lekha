# Poshan Lekha: Round 2 script (slide by slide)

- **Team:** Pragathi (NY27-089).
- **Target:** about 10 min, then questions.
- **Speakers:** **H** = Hafsa, **S** = Sowmya, **R** = Rumiza. All three speak and all three answer questions.
- **Quick slides:** those marked ⚡ get about 15 s.
- **Backup (slides 20–23):** open only if asked.

---

### Slide 1 · Title, with the HOOK (45 s): H
*Hold your filled register page up to the camera.*
> "This is a register page from an Anganwadi weighing day, modelled on the Ministry's own format. On it, one number, 9.1 or 9.7, decides whether a little girl is marked malnourished.
> And that number doesn't stay on this page. It decides her referral and her extra food. It counts towards the worker's monthly incentive. It ranks her district on a dashboard. It becomes India's nutrition figure in Parliament.
> Everything above works. But all of it trusts this page, and today nothing checks it.
> We are Team Pragathi. Poshan Lekha reads this page with a small open model on the worker's phone, checks every number against the child's own history, and asks her to confirm only the two or three that look wrong, before they become official. Small model, big impact."

### Slide 2 · Weighing day (25 s): H
> "Every month, at 14 lakh centres, a worker weighs and measures every child. In May 2026 that was 6.3 crore children. Those two numbers decide whether a child is malnourished."

### Slide 3 · Six steps (30 s): H
> "Officially, she types values straight into the app. Field reports show many write on paper first and type later, often at night, sometimes with a relative typing. Then Poshan Tracker classifies, reports and triggers referral and rations, and those steps work. But steps 1 to 3 are where errors enter, and nothing checks them. Incentives reward measuring every child, and coverage went from 25% to 97%. Nothing rewards measuring right."

### Slide 4 · What's on the paper ⚡ (20 s): H
> "These are the Ministry's register columns. A dropped decimal, swapped columns, a miscounted age: one study found 70% of workers struggled to work out age."

### Slide 5 · Why synthetic (30 s): R
> "Why synthetic? In India, a child's data needs verifiable parental consent first; that's Section 9 of the Data Protection Act. There's no public child-level Poshan Tracker data, and field work needs ethics approval. So only the children are synthetic. The handwriting, the Ministry's columns, the WHO standards and India's prevalence (34% stunted, 5% wasted) are real. Next we collect real handwriting and blank registers from nearby centres."

### Slide 6 · Error map ⚡ (20 s): H
> "We catch writing, typing and age errors. Technique only partly: we never see the measurement, so only a big jump from last month gets a re-measure. Biased scales we can't fix per child, and we never police workers."

### Slide 7 · Why it matters (25 s): H
> "The only peer-reviewed comparison found wasting 12 points lower in Poshan Tracker than in the national survey, with weights higher in every state. A '1' read as a '7' moves a child from MAM to normal. No referral, no food."

### Slide 8 · One number, many decisions: BIG IMPACT (35 s): H
> "This is why a small model has a big impact. One weight feeds everything above it. For the child: status, referral, rations. For the worker: her incentive is linked to growth monitoring. For the district: dashboards and reviews. For the nation: figures in Parliament and nutrition targets. Right or wrong, every number flows up. Fixing it at the source, on her phone, before submit, is the cheapest leverage in the system."

### Slide 9 · What exists and the gap (25 s): H
> "Poshan Tracker already classifies, charts, works offline and supports 24 languages. We rebuild none of it. What we found nowhere documented is checking a new number against the child's own history at the moment of entry. The lead researcher on this data recommends exactly that."

### Slide 10 · Solution (30 s): S
> "Snap the page, verify before submit. She takes one photo instead of retyping 90 children. A small model reads each digit. Growth Guard compares each value with WHO limits, her history and her date of birth. Only two or three risky values become cards. A real drop into MAM is never hidden. She always decides, and nothing is submitted automatically."

### Slide 11 · Key idea (30 s): R
> "We combine how sure the model is with how plausible the value is for this child. On 30 test photos with 154 errors: confidence alone caught 45, the child's history caught 119, and together we caught 120 while asking about only 15% of values. Our honest finding is that the child's history does most of the work. That's our contribution."

### Slide 12 · Step by step ⚡ (20 s): H
> "Corner marks and a homography cut 90 boxes. Our small network reads each digit; that's the only AI step. Growth Guard is rules: WHO z-scores, history and age, all explainable. The output comes in three groups in Poshan Tracker's order."

### Slide 13 · Model build (30 s): H
> "We trained our own network, about 100,000 parameters, on 8,500 real handwritten digits. It's 97% accurate on digits it never saw. Quantised to int8, it goes from 398 KB to 100 KB with no accuracy loss. To fine-tune, the app exports labelled cells from our pages, we retrain, and we test on a writer it never saw."

### Slide 14 · Prototype → LIVE DEMO (2 min): S drives, R narrates
1. **Snap (35 s).** Photograph your filled page P1 and upload it in tab 1. "Read in under a second. Three cards. One referral alert."
2. **Break it (45 s).** "Please pick a mistake for row 10: swap two digits, put weight in the height boxes, or change the age." Write it, snap, upload. "Caught, with a fix."
3. **Never hide real decline (10 s).** "Red card: a real drop into MAM. 'Confirm & refer'."
4. **Inside (30 s).** Tab 4: "The 28×28 images the model saw, its confidence, the rules that fired, the three groups."
- **Fallback:** Load sample photo → play `PoshanLekha_Technical_Walkthrough.mp4` → continue on the slides.

### Slide 15 · Theme ⚡ (15 s): H
> "Small: 100 KB, offline, any phone. Big: it guards the numbers every decision depends on. Open-source engineering: open data, trained, quantised, fine-tuned, released. Multimodal: handwriting images plus growth numbers."

### Slide 16 · What we've built (30 s): S
> "In this round we researched government data, audits and studies. We designed a template on the Ministry's columns and synthetic children matched to India's prevalence. We trained and quantised our own model, built the offline prototype end to end, and tested it on 30 photos. The fine-tuning loop is ready for real handwriting."

### Slide 17 · Roadmap (25 s): S
> "By 20 December: 15 to 20 real writers and fine-tuning. By 5 January: an Android app with the same model. By 15 January: visits to nearby Anganwadis in Hyderabad for blank register formats, a weighing-day observation and worker feedback, with no child data without consent. At the finale: a worker-facing Android app, a Poshan Tracker entry-screen mock-up, and an open release."

### Slide 18 · Impact, limits, deployment ⚡ (20 s): S
> "Less typing, fewer hidden malnourished children, cleaner data at every level. Limits: biased scales, falsification, no field test yet. Deployment: a companion app, then a Hyderabad pilot with a CDPO, then an open module for Poshan Tracker with the Ministry and NeGD."

### Slide 19 · Close (15 s): H
> "Everything in the system already works, except the check on the two numbers it all rests on. Poshan Lekha adds that check, on her phone, before submit. Thank you."

---

## Where each judging criterion is answered
| Official criterion | Where we prove it |
|---|---|
| Innovation & Originality | Slide 9 (gap vs Poshan Tracker, Wadhwani, IIIT-H), slide 11 (history-aware checks at entry), backup 21 (what we cut and why) |
| Technical Feasibility | Slides 12–14 (stack, own model, int8 numbers), live demo |
| Relevance to Theme | Slide 8 (big impact), slide 13 (small model: 100 KB), slide 15 (all four themes) |
| Impact & Sustainability | Slides 7–8 (scale and downstream decisions), slide 18 (deployment, near-zero cost per scan) |
| Presentation & Demonstration | Hook, live "break it" demo, walkthrough video as fallback |
| Implementation & Team Collaboration | Slide 16 (built so far), slide 17 (roadmap), slide 19 (roles); all three speak and answer |

## Likely questions
| Question | Who | Answer |
|---|---|---|
| Why synthetic, not real? | R | A child's data needs verifiable parental consent (DPDP Act, s.9). There's no public child-level data, and field work needs ethics approval. Only the children are synthetic. Real handwriting comes in December, and blank registers from nearby centres in January. |
| Is this the real register? | H | It's our template on the columns of the Ministry's 2020 SAM-tracking format. Layouts vary; we'll collect blank formats and adapt. |
| Where's the handwriting from? | H | Live: ours. Sample photos: held-out MNIST digits the model never trained on. |
| Integrated with Poshan Tracker? | S | Not today: there's no public API. We export a verified list in its order. Finale: an entry-screen mock-up. Real integration needs the Ministry and NeGD. |
| What's the "big impact"? | H | Every decision above her (referral, incentive, district reviews, national figures) uses these numbers. Fixing them at the source improves all of them, at near-zero cost. |
| How do they enter data today? | H | Officially, straight into Poshan Tracker. Field reports show paper first, then typing, sometimes by relatives. We check photos and typed values alike. |
| Why "partly" for technique? | R | We never see the measurement. Only big jumps against last month get a re-measure. |
| Isn't this just range checks? | R | Range checks pass 12.4 → 21.4. History checks caught 119 of 154 errors, against 45 for confidence alone. |
| Why not GPT or a big VLM? | H | Data stays on the phone, it works offline, and there's zero cost per scan. Gemma 4 with LoRA is phase 2, for any layout. |
| Why HTML? | S | It's an offline prototype that runs on any device with no install. The same int8 weights move to Android LiteRT. |
| What if many values are wrong? | R | Backup slide 20: one page card plus at most 3 value cards. The rest stay unverified, never submitted silently. |
| Show your results in detail. | R | Backup slide 23, and tab 3 in the app. |
