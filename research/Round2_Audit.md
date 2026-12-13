# Rebuild Poshan Lekha as a verify-before-submit layer

**Executive summary and verdict.** Poshan Lekha targets a real, under-served problem, but its AI sits at the wrong layer. As written in Round 1, it re-implements features Poshan Tracker already has: WHO classification, growth charts, offline entry and 24 languages. These are bolted onto an on-device VLM stack that has not been shown to work on 4 GB phones, has no documented accuracy on handwritten Kannada, and depends (through the Qwen2.5-VL-3B teacher) on a model licensed for non-commercial research only. **The strongest defensible version, and our recommendation, is Direction B: "verify before submit".** It is an offline layer that takes a child's new weight and height, either read from a photographed register page by a small, fine-tuned, quantised on-device recogniser or typed in. It combines the reading's model confidence with WHO biological-plausibility limits and the child's own growth history. The worker is asked to re-check only the few values that are probably wrong or would change the child's SAM/MAM/normal status, and nothing is ever submitted automatically. The coordinator's working hypothesis survives testing against the notes, with three amendments:

- **It does not fix systematic bias.** The tool targets random recording errors, transcription errors and gross measurement errors. It cannot fix the systematic weight inflation that the only peer-reviewed comparison attributes to spring scales and reporting incentives.
- **Its novelty must be stated carefully.** It depends on Poshan Tracker having no trajectory-aware entry checks. Public documents show none, but a consultant blog claims some exist, so the claim must be "not publicly documented".
- **The photo path carries the theme fit.** Verifying typed entries alone is statistics, not small-model engineering, so the "Small Models, Big Impact" fit rests on the photo path.

The credible contribution is narrow and testable: plausibility-aware selective confirmation, measured by errors caught per confirmation and by the classification-flip rate, released with an open, clearly labelled synthetic Anganwadi growth-register benchmark. Cut voice confirmation, the Isolation Forest on NFHS-5, the scale-photo detector as a core module, and every claim that a VLM runs on a 4 GB phone. For Sunday 13 December, the team can honestly show:

- a laptop pipeline evaluated on 15–20 register pages it writes tonight, with known ground truth and injected errors;
- measured before/after numbers for fine-tuning and int8 quantisation;
- a recorded backup demo;
- corrected Round 1 citations.

It cannot honestly show field accuracy, worker endorsement or a Poshan Tracker integration, and it should say so.

| Question | Short verdict |
|---|---|
| Is the problem real? | Yes. Monthly height and weight drive SAM/MAM classification, and Poshan Tracker weights run systematically higher than NFHS-5 in every state [RF]. Persistence of paper registers and double entry is documented, but mostly through reportage [AN]. |
| Does the solution already exist? | Not as one system. Every component has close prior art (Munim 2026, Burstein 2025, growthcleanr, IIIT-H RCTS, Poshan Tracker's own calculator) [RF/VF]. |
| Is the R1 design a re-skin? | Partly. WHO z-scores, "newly wasted" flags, growth charts, offline entry and a multilingual UI all duplicate Poshan Tracker [VF]. |
| Recommended direction | B: verify-before-submit, with photo and typed inputs, plausibility-aware confirmation, and an open synthetic benchmark plus flip-rate metric [DD]. |
| Cut or demote | Voice/IndicConformer, Isolation Forest on NFHS-5, Qwen2.5-VL-3B, SmolVLM for Indic handwriting, scale-photo YOLO as a core module, 4 GB VLM claims, LLM explanations [DD]. |
| Must show on 13 Dec | Working pipeline on team-written pages, measured numbers with counts, honest limits, a licence-clean model table, and all three members speaking [DD]. |
| Biggest judge risks | "Isn't this just range checks?", "How does it reach Poshan Tracker without an API?", and "Have you spoken to a worker?" [INF] |

**Evidence labels used throughout.** **[VF] Verified fact**: a primary official source (PIB, a Parliament answer, a CAG audit, the official hackathon site, a licence file, a model card) or a directly observable record. **[RF] Research finding**: a peer-reviewed paper, preprint or structured study; preprints are flagged. **[AN] Anecdotal**: journalism, worker or union testimony, blogs, unnamed officials. **[INF] Inference**: our reasoning from cited evidence. **[HYP] Hypothesis**: a testable claim that needs an experiment or field validation before it can be stated as fact. **[DD] Design decision**: a choice we recommend, not a claim about the world. Dates are the publication or retrieval dates recorded in the research notes; all research was done on or before 12 Dec 2026. Where sources conflict, both are given.

---

## 1. Fifty-five teams compete for twenty finale slots under six unweighted criteria

### 1.1 What is officially published

The official page describes ACM-W India's 11th NariYukti national hackathon, "Unleash the Weights : Open-Source AI Hackathon", with a 24-hour finale on **29–30 January 2027 at Infosys Hubballi**, co-hosted with KLE Technological University [VF] ([official site, live fetch 12 Dec 2026](https://event.india.acm.org/hackathon/home/)). It publishes **six evaluation criteria with no weights or percentages**: Innovation & Originality, Technical Feasibility, Relevance to Theme, Impact & Sustainability, Presentation & Demonstration, and Implementation & Team Collaboration [VF] ([official site](https://event.india.acm.org/hackathon/home/)).

Round 2 rules, quoted from the site [VF]:
- "every chosen team must have all three members in attendance, each carrying their college ID … and with their cameras turned on";
- "Comprehensive details regarding the presentation will be sent via email";
- "The top 20 selected teams will then advance to the final round".

The page lists **55** Round 1 qualifiers even though it says "top 50" [VF], so roughly **36% advance** [INF]. Round 2 results are due **2 January 2027** [VF]. The prize pool is ₹96,000 with no breakdown, and finale participants get accommodation, food and up to ₹6,000 in travel [VF] ([official site](https://event.india.acm.org/hackathon/home/)).

The organisers' Round 2 email, as relayed by the team, adds seven panel points: problem understanding, originality and design, technical depth including use of open-source AI, feasibility and progress (a working prototype or demo adds value), clarity, participation of all members, and answers to questions. It also sets the format: about 20 minutes per team, an 8–10 minute presentation including the demo, then questions [VF, organisers' email as relayed; no public link]. Follow the email wherever it differs from the site.

### 1.2 What is not published, and the finale uncertainty

The four theme cards are **cut off mid-sentence on the page itself**. The team's chosen card reads, in full, "Small Models, Big Impact: Experiment with model adaptation, fine-tuning, quantization and optimization. Learn" [VF] ([official site](https://event.india.acm.org/hackathon/home/)).

The page publishes no rule on allowed models, licences or proprietary APIs, and no definition of "open weights". The words "licence", "API", "Hugging Face" and "GitHub" do not appear on it [VF] ([official site, targeted fetch 12 Dec 2026](https://event.india.acm.org/hackathon/home/)). The nearest external yardstick is the OSI Open Source AI Definition. It requires terms granting "the freedom to use, study, modify and share" and judged that Llama 2 does not pass [VF] ([OSI FAQ](https://opensource.org/ai/faq)). The practical rule [INF]: say "open source" only for Apache-2.0/MIT weights, and "open-weight" for models under custom licences.

The 11th-edition page does not say whether finalists keep their own project. The **10th edition stated "The problem statements will be provided on the day of the finale"** [VF] ([10th-edition page, retrieved 18 Oct 2026](https://event.india.acm.org/hackathon/)). A 9th-edition finalist reports choosing from six problem statements [AN] ([DU CPS Lab](https://cps.iic.du.ac.in/?p=9718)). The page also contradicts itself in places [VF]:
- team size is given both as "2-3 members" and as "three women students";
- it says "top 50" but lists 55 teams;
- the award ceremony is listed on 20 January 2027, before the finale;
- an "Infosys–Poornima" line is carried over from the 10th edition.

### 1.3 What judges will likely expect as evidence, per criterion

No NariYukti scoresheet or judge commentary has been published. The closest proxies are Infosys's own 2025 hackathon rubric and Smart India Hackathon's. Infosys's 2025 "Technology for Good" hackathon judged innovation, technical implementation, social impact, scalability and feasibility, user experience and presentation. It **required public open-source repositories, a demo video and a deck** [VF] ([Infosys playbook](https://www.infosys.com/infy-global-hackthon/hackathon-playbook.pdf)). SIH lists "novelty… complexity… feasibility… sustainability, scale of impact, user experience and potential for future work progression" [VF] ([SIH SPOC guidelines](https://sih.gov.in/letters/Guidelines-College-SPOC.pdf)).

| Website criterion | Email panel point | Evidence a strict judge will look for [INF] | What Poshan Lekha must show on 13 Dec [DD] |
|---|---|---|---|
| Impact & Sustainability (+ Relevance) | Problem understanding | A named user and setting, correctly cited scale, the consequence of the problem, and a post-hackathon path (the site's expected outcomes mention "incubation or further development") | A worker's weighing-day workflow; the PT–NFHS divergence cited correctly with caveats; how a wrong digit changes a referral; an honest list of what the tool cannot fix |
| Innovation & Originality | Originality & design | Awareness of prior art and a specific, falsifiable difference from it | A closest-prior-art slide (Poshan Tracker, Munim, Burstein, growthcleanr, IIIT-H RCTS, Wadhwani) and a one-sentence contribution claim |
| Technical Feasibility + Relevance to Theme | Technical depth incl. open-source AI | Named open-weight models with licence, size and runtime; real adaptation work (fine-tune, quantise) with before/after numbers | A model and licence table; CNN fine-tuning on own handwriting, int8 export, size, accuracy and latency before and after; why open weights matter here |
| Technical Feasibility + Implementation | Feasibility & progress | A working demo; visible progress since R1; a public repository with commit history | A live demo plus a recorded fallback; a repo link; a "what we cut since R1 and why" slide |
| Presentation & Demonstration | Clarity | One story within 8–10 minutes; no jargon without payoff | The run sheet in Section 12 |
| Implementation & Team Collaboration | Participation of all members | Each member presents and answers in her own area | The role split in Section 12.4 |
| (none) | Answers to questions | Precise, honest, numbers-backed answers; admits unknowns | The question bank in Section 11.3 |

**What distinguishes a competitive submission here** [INF]:
- it names the theme and shows hands-on model work that matches the card's words (adaptation, fine-tuning, quantisation, optimisation) with measured numbers;
- it uses licence-clean open weights and can say why they beat an API;
- it shows a working demo with a fallback;
- it states its limitations and evaluation plan;
- every member speaks;
- it can show the pipeline will transfer if the finale hands out a new problem statement.

Since "Relevance to Theme" is now a single technology theme rather than a domain list, it is likely to separate teams more than it did in earlier editions [INF] ([10th-edition page, retrieved 18 Oct 2026](https://event.india.acm.org/hackathon/)).

---

## 2. A worker who records about 90 children's growth each month is accountable for numbers nobody checks

### 2.1 Who the Anganwadi worker is

The Anganwadi worker (AWW) is a local woman who holds a statutory but "honorary" post. She runs one of **14.03 lakh centres** that together serve about **8.98 crore registered beneficiaries** [VF] ([PIB, 23 Mar 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2243842)). A main centre has one AWW and one helper; a mini-centre has no helper [VF] ([LS SQ 68, 29 Nov 2024](https://eparlib.sansad.in/bitstream/123456789/2983674/1/AS68_3JjQcJ.pdf)).

**Pay.** The central honorarium has been **₹4,500/month for workers and ₹2,250 for helpers since October 2018**, plus a ₹500/₹250 performance-linked incentive [VF] ([PIB, 24 Jul 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2288798)). State top-ups vary widely, for example ₹11,000–13,000 in Karnataka [AN] ([South First, Aug 2025](https://thesouthfirst.com/news/in-karnataka-anganwadis-facial-recognition-tech-is-disrupting-ration-delivery-to-pregnant-women-mothers)). A Rajya Sabha committee called the central rates "below central minimum wages" [VF] ([ThePrint, 22 Jun 2026](https://theprint.in/india/governance/over-2-13-lakh-anganwadi-posts-vacant-5000-centres-did-not-open-for-a-day-in-6-months-house-panel/2966967/)).

**Vacancies and headcount.** The same committee reported 82,065 worker and 1,31,244 helper vacancies [VF] ([ThePrint](https://theprint.in/india/governance/over-2-13-lakh-anganwadi-posts-vacant-5000-centres-did-not-open-for-a-day-in-6-months-house-panel/2966967/)). That implies roughly **13.2 lakh workers in position**. This is our estimate, not an official figure [INF]. The World Bank's round number is "1.4 million frontline Anganwadi Workers" [VF] ([World Bank, 19 Sep 2024](https://www.worldbank.org/en/country/india/brief/transforming-india-s-nationwide-nutrition-program)).

**Qualifications.** The minimum qualification was Class 10, with an entry age of 18–35 [VF] ([Careers360 on a RS reply, Jul 2022](https://news.careers360.com/anganwadi-recruitment-2022-no-proposal-increase-salary-of-workers-under-consideration-government-eligibility-criteria)). Reports that the 2022 Poshan 2.0 guidelines raise this to Class 12 could not be confirmed [HYP].

**Age and education.** The workforce is ageing and long-tenured. In Madhya Pradesh, 32.7% of 554 workers were over 44 and 47.1% had studied below Class 11 [RF] ([Jain et al. 2020, Table 1](https://bmchealthservres.biomedcentral.com/articles/10.1186/s12913-020-05857-4/tables/1)). In urban Faridabad, 76% of 46 workers were over 40 [RF] ([Kumari & Garg 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12378612/)). The design consequence is that many users joined before smartphones, so big numeric keypads, few words and no new habits matter more than voice or chat [INF].

### 2.2 A reconstructed working day

The best time-use data predate Poshan Tracker. Self-reports from 554 Madhya Pradesh workers in 2018–19 averaged **359 minutes of work**:
- pre-school education took the largest share, 95 minutes;
- **paper registers took 51 minutes a day against a 30-minute government expectation**, and 83% of workers exceeded it;
- home visits got 32 minutes against an expected 60;
- growth monitoring had a **median of 0 minutes**, because it happens on specific weighing days [RF] ([Jain et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7722292/)).

GPS observation of 12 workers in Andhra Pradesh in 2015 found a median of 6 h 50 min on the job. Staff blamed "too much documentation" [RF] ([Singh et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5879838)). No post-2021 time-motion study covering Poshan Tracker and FRS was found, which is a priority gap. The table below is therefore a synthesis, and each cell carries its evidence level.

| Time (6-h centre) | What she does | Why | Information needed | Tools | Documented difficulties | Consequence of delay or error |
|---|---|---|---|---|---|---|
| ~9:00–9:30 | Opens the centre; geo-tagged opening and attendance in Poshan Tracker; attendance photo to supervisor WhatsApp | Tracker records opening and daily attendance [VF] ([PIB, 5 Dec 2025](https://pib.gov.in/PressReleasePage.aspx?PRID=2199403)) | Roster, date | Smartphone, Poshan Tracker, WhatsApp | GPS placing her 170 m away, daily app reinstalls [AN] ([ThePrint/BehanBox, 19 May 2025](https://theprint.in/ground-reports/tamil-nadus-anganwadi-workers-are-drowning-in-data-duties-apps-otps-digital-surveillance/2630552/)) | Centre counted "not open"; incentive cut if attendance falls below 21 days [AN] (same source) |
| ~9:30–11:30 | Pre-school (Aadharshila), often with the helper | Mandate for ages 3–6 [VF] ([LS SQ 68](https://eparlib.sansad.in/bitstream/123456789/2983674/1/AS68_3JjQcJ.pdf)) | Activity plan | ₹3,000/year PSE kit, app videos [VF] | Displaced by data work: "I never get to see the children" [AN] ([Scroll, 28 May 2026](https://scroll.in/article/1092864/scroll_in)) | Weaker school readiness [INF] |
| ~11:30–12:30 | Hot cooked meal; liveness check for 3–6s | Supplementary nutrition entitlement [VF] | Attendance, stock | Kitchen (shed at ~9.3 of 14 lakh centres) [VF] ([Careers360/PTI, Jul 2025](https://news.careers360.com/10868-anganwadi-centres-functioned-less-20-pc-of-working-days-in-june-2025-govt/amp)) | Infrastructure gaps [VF] | Meals not logged show as under 21 days of nutrition [INF] |
| THR day(s) | Take-home ration with Aadhaar, OTP and face match | FRS mandatory for THR from 1 Jul 2025 [VF] ([LS AU1011, 25 Jul 2025](https://eparlib.sansad.in/bitstream/123456789/2997507/1/AU1011_TdPsxb.pdf)) | Aadhaar, linked phone, photo | Phone camera, network | 15–20+ minutes per person vs about 5 with a booklet [AN] ([South First](https://thesouthfirst.com/news/in-karnataka-anganwadis-facial-recognition-tech-is-disrupting-ration-delivery-to-pregnant-women-mothers)) | Ration denied; notices to the worker [AN] |
| **Weighing day(s)** | **Weight and height/length of every 0–6 child; record on paper and/or in the app** | **Mandatory monthly** [VF] ([LS SQ 272, 13 Dec 2024](https://eparlib.sansad.in/bitstream/123456789/2985947/1/AS272_rLlIOQ.pdf)); 80% coverage tied to incentive [AN] | **Accurate DOB, sex, both measurements, previous values** | **Infantometer, stadiometer, infant scale, mother-child scale** [VF] ([PIB, 7 Aug 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2296055)) | **Missing or uncalibrated devices, spring scales, two-person length boards, about 90 under-6 children per centre** [VF/RF/AN] | **Misclassification, so SAM/MAM children are not referred** [INF] |
| Afternoon | Home visits (23-visit schedule), SAM/MAM follow-up | Counselling; 2023 malnutrition protocol [VF] | Due list | App scheduler, MCP card | Under-done: 32 vs 60 minutes [RF] | Below the 60% visit target, so incentive at risk [AN] |
| 3–4 pm, Mon–Fri | Virtual training classroom | Poshan Bhi Padhai Bhi, app modules [VF] ([PIB, 7 Aug 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2296047)) | — | Phone, data | Competes with home visits [INF] | — |
| Evening | Backlog entry and sync wherever there is signal; paper copies kept | Offline entries must sync within 5 days [VF] ([PIB, 7 Aug 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2296047)) | The day's records | Phone, registers | Online until about 10 pm; relatives doing entry from hilltops [AN] ([ThePrint/BehanBox](https://theprint.in/ground-reports/tamil-nadus-anganwadi-workers-are-drowning-in-data-duties-apps-otps-digital-surveillance/2630552/); [Scroll](https://scroll.in/article/1092864/scroll_in)) | Paper/app mismatches found in audits [VF] |

The insight for design is that **growth data are produced in monthly bursts under time pressure, often written on paper first and transcribed later, sometimes by someone else**. The weighing day, not the average day, is the moment to design for [INF].

Monthly height measurement for every 0–6 child roughly doubles anthropometric workload. An older Bihar norm weighed pre-school children only quarterly [RF] ([John et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7688170)), which the 2024 monthly rule supersedes [INF].

### 2.3 Registers and double entry: official retirement, persistent practice

Officially, Poshan Tracker "replaced 11 manual registers" [VF] ([PIB, 8 Jul 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2282421)), and states "have been advised to discontinue physical registers". No compliance count is given [VF] ([LS AU1068, 5 Dec 2025](https://eparlib.sansad.in/bitstream/123456789/3019408/1/AU1068_6fUrOa.pdf)).

The field picture differs:
- A book excerpt citing the Poshan Tracker website says workers keep **nine** registers and **only 66 of 780 districts have dropped all of them** [AN] ([Scroll, 28 May 2026](https://scroll.in/article/1092864/scroll_in)). It is a secondary figure that conflicts with the official "11".
- Tamil Nadu workers describe 16 registers and two apps [AN] ([ThePrint/BehanBox](https://theprint.in/ground-reports/tamil-nadus-anganwadi-workers-are-drowning-in-data-duties-apps-otps-digital-surveillance/2630552/)).
- A Bodoland worker said, "I have to record the same information twice—once in the register and then again on the app" [AN] ([IDR, 3 Sep 2025](https://idronline.org/ground-up-stories/the-slow-digital-shift-in-bodolands-anganwadi-centres/)).
- In Chhattisgarh a worker's husband transcribes her handwritten records into the app from a hilltop with signal, and four other workers said their sons do the entry [AN] ([Scroll](https://scroll.in/article/1092864/scroll_in)).
- Studies found double entry under the predecessor systems too: 51 minutes a day on paper against 13 on the app [RF] ([Jain et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7722292/)), and parallel paper systems in a Bihar trial [RF] ([Carmichael et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6875677)).
- The CAG found MIS enrolment exceeding centre records in 11 of 13 Madhya Pradesh districts, by 1.06× to 6.58× [VF] ([CAG MP Report 2 of 2026](https://cag.gov.in/webroot/uploads/download_audit_report/2026/MP-Report-No.-2-of-2026-English-06a61c242e0da69.34500633.pdf)).

**Why paper persists** [INF]:
- auditors still inspect paper registers;
- connectivity fails, and the offline window is only 5 days;
- paper protects a worker against accusations (one Tamil Nadu worker was accused of forgery over an FRS skip [AN]).

Any design that touches paper must respect the government's direction to retire registers, and must not make paper more permanent.

### 2.4 Growth monitoring practice and where errors enter

Every centre is supposed to hold four growth-monitoring devices [VF] ([PIB, 7 Aug 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2296055)), but audits find gaps:
- Of 99 Gujarat centres visited, 22 lacked infantometers, 20 lacked stadiometers and 12 lacked baby scales [VF] ([CAG Gujarat, Ch. III](https://cag.gov.in/uploads/download_audit_report/2024/Chapter-III-067f8acbac372b1.15059435.pdf)).
- Most centres used spring scales during 2022–23, while NFHS-5 used SECA digital scales [RF] ([Jaacks et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC467062)).
- Technique is weak. In Bankura, preparing and weighing the child "were not done properly in all cases" [RF] ([Med J DY Patil Vidyapeeth 2022](https://doaj.org/article/9a4de0997b7841e6a7dfd6d7e12da9b8)).
- In rural Varanasi, about 10% of workers plotted test growth charts correctly at baseline, rising to 41% after training [RF] ([Prabha et al. 2019](https://imsear.searo.who.int/items/dc64b548-6c4e-40ab-8085-69ac4c665cb2)).

Coverage is high. About 6.3 crore children aged 0–5, roughly 94% of those registered, were growth-monitored in May 2026 [VF] ([PIB, 8 Jul 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2282421)).

Accuracy is the question. The only peer-reviewed comparison is Jaacks, Awasthi & Kalra, *Lancet Regional Health – Southeast Asia* 2024;25:100381, a commentary [RF] ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC467062); [DOI](https://doi.org/10.1016/j.lansea.2024.100381)). It restricted NFHS-5 to children weighed at an Anganwadi centre. Against that sample, Poshan Tracker showed **wasting 12.16 percentage points lower, underweight 13.72 pp lower and stunting 1.86 pp lower**, and **child weight was systematically higher in Poshan Tracker in every state** [RF]. The authors' own caveats are spring versus digital scales, different survey years, and reporting bias, since workers measure an outcome they are accountable for [RF] (same source).

NFHS-5 has its own noise. The SD of WHZ was 1.50, height digit preference 14.36% and implausible WHZ 4.20% [RF] ([Dwivedi et al., Nutrients, 23 Feb 2026](https://www.mdpi.com/2072-6643/18/4/709)). The fair framing is therefore a **large, unexplained, weight-specific divergence**, not "Poshan Tracker is wrong by 12 points" [INF].

Internal oddities exist. Hapur reported 50.58% stunting alongside 0.80% wasting [VF] ([LS SQ 272](https://eparlib.sansad.in/bitstream/123456789/2985947/1/AS272_rLlIOQ.pdf)). Indore records showed zero SAM/MAM, which the directorate attributed to measurements not being recorded properly [AN] ([Free Press Journal, 12 May 2023](https://www.freepressjournal.in/amp/indore/indore-data-shows-zero-case-of-child-malnourishment-directorate-calls-it-impractical-and-orders-to-use-poshan-tracker-app)).

The 2023 joint protocol classifies children below −2 SD as moderate and below −3 SD as severe. It sends appetite-test failures to one of 1,112 Nutrition Rehabilitation Centres and keeps passes in the community [VF] ([Deccan Herald, 10 Oct 2023](https://www.deccanherald.com/india/centre-launches-nationwide-protocol-for-management-of-malnourished-children-2720841)). Critics call this approach "wait and watch" [AN] ([The Wire, 19 Oct 2023](https://cms.thewire.in/politics/poshan-abhiyan-malnutrition-india)). No data on referral completion were found.

The table below is the most important honesty check for the whole project. It maps each error source to whether a verify-before-submit layer can catch it.

| Error source | Example | Evidence | Can verify-before-submit catch it? |
|---|---|---|---|
| Equipment bias (spring scale, no calibration) | All weights read +0.3–0.5 kg | Weight systematically higher in Poshan Tracker [RF]; spring scales [RF] | **No.** A consistent bias looks plausible against the child's history. It is detectable only from centre-level aggregates, which needs unit-level data [INF] |
| Technique (clothing, movement, length vs height) | Random ± error; length/height confusion at 24 months | Bankura observation [RF]; NFHS digit preference [RF] | **Partly.** Large deviations from the child's trajectory trigger a re-measure prompt [HYP] |
| Rounding and heaping | Values ending .0/.5 | NFHS-5 height digit preference 14.36% [RF]; unmeasured in Poshan Tracker | Page-level indicator only, not per-entry correction [INF] |
| Recording on paper | Decimal dropped (12.4→124), height/weight columns swapped, wrong row | Not quantified for Anganwadi data; EHR error simulations include similar errors [RF] ([Woolley et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC6980495)) | **Yes. Core target** [HYP, to be measured] |
| Transcription from paper to app, often by relatives | 7 typed as 1; row shift | Double entry and family transcription [AN] | **Yes. Core target** [HYP] |
| Age/DOB error | Wrong birth month | "A one-month [age] error can noticeably bias HAZ" [RF] ([Dwivedi 2026](https://www.mdpi.com/2072-6643/18/4/709)) | **Partly.** Implausible HAZ jumps and DOB edits get flagged [INF] |
| Pressured or deliberate reporting | Inflated weights; roster manipulation | Reporting-bias caveat [RF]; workers told to replace women who fail FRS [AN] ([Decode, Mar/Jul 2026](https://www.decodeinternet.in/amp/decode/ai-facial-recognition-is-denying-food-to-pregnant-women-across-india-30878)) | **No**, and the tool must not be framed as surveillance [INF] |

### 2.5 Digital and FRS burden

Smartphones are bought by states on a cost-sharing basis, and internet is paid at ₹2,000 a year [VF] ([LS AU1068](https://eparlib.sansad.in/bitstream/123456789/3019408/1/AU1068_6fUrOa.pdf)). The field record shows a different reality [AN]:
- About 80,000 phones were returned in Maharashtra in 2021 ([The Swaddle](https://theswaddle.com/anganwadi-workers-return-80000-faulty-phones-given-for-data-collection)).
- None of seven Chhattisgarh workers could show a working department phone ([Scroll](https://scroll.in/article/1092864/scroll_in)).
- Older Andhra workers pay an outsider about ₹1,000 a month to do app work ([TNM, 15 Jun 2026](https://www.thenewsminute.com/andhra-pradesh/in-andhras-tribal-anganwadis-digital-apps-are-adding-to-workers-burdens)).

FRS has been mandatory for take-home rations since 1 July 2025 [VF] ([LS AU1011](https://eparlib.sansad.in/bitstream/123456789/2997507/1/AU1011_TdPsxb.pdf)). Field reports describe 15–20+ minutes per beneficiary [AN] ([Down To Earth, 1 Jul 2025](https://www.downtoearth.org.in/food/mandatory-facial-recognition-for-womens-nutrition-scheme-sparks-fears-of-exclusion-and-tech-failures)). The government says the e-KYC OTP is needed "ONCE in the entire life cycle of a beneficiary" [VF] ([PIB, 7 Aug 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2296047)). These accounts conflict, and the practice may have changed after the 2025 reporting.

Opposition to FRS is organised:
- the Karnataka workers' union (KSAWU) reported more than 400 notices issued to workers over FRS failures [AN] ([South First, Aug 2025](https://thesouthfirst.com/news/in-karnataka-anganwadis-facial-recognition-tech-is-disrupting-ration-delivery-to-pregnant-women-mothers));
- a petition under the DPDP Act 2023 was pending in the Karnataka High Court as of mid-2026 [VF] ([LiveLaw, 24 Apr 2026](https://www.livelaw.in/amp/high-court/karnataka-high-court/karnataka-high-court-anganwadi-workers-mandatory-facial-recognition-take-home-ration-poshan-20-531594));
- AIFAWH called a nationwide strike on 9 July 2025 [AN] ([Down To Earth, 1 Jul 2025](https://www.downtoearth.org.in/food/mandatory-facial-recognition-for-womens-nutrition-scheme-sparks-fears-of-exclusion-and-tech-failures)).

**The lesson for Poshan Lekha is blunt: another mandatory step, photo or app will be resisted.** Any added confirmation must save more effort than it costs, and that is why confirmations per page is a headline metric below [INF].

### 2.6 Coordination with ASHA and ANM

The AWW (Ministry of Women and Child Development) and the ASHA and ANM (Ministry of Health and Family Welfare) serve the same mothers through parallel hierarchies:
- In Uttar Pradesh, ASHA and AWW registers matched on a **median of 2 of 9** village indicators [RF] ([Glandon 2019](https://core.ac.uk/download/424786363.pdf)).
- Only 6% of Bihar frontline workers reported joint visits [RF] ([Carmichael et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6875677)).
- In Gujarat, 108.31 lakh pregnant and lactating women were registered with health against 61.66 lakh with ICDS [VF] ([ThePrint/PTI, 28 Mar 2025](https://theprint.in/india/cag-report-on-gujarats-icds-scheme-flags-low-weight-of-infants-low-anganwadi-numbers/2569848)).

SAM referral crosses the ministry boundary [VF], and no closed-loop feedback to the AWW was documented [INF]. Poshan Tracker's integration with RCH is listed in a 2024 government deck [VF] ([NCeG deck, Sep 2024](https://nceg.gov.in/assets/pdf/eGovAwardsFinal_3Sept2024.pdf)). Yet the lead academic critic recommended building it in April 2026 [RF/opinion] ([Tribune, 23 Apr 2026](https://www.tribuneindia.com/news/comment/why-poshan-trackers-promise-needs-better-execution/)), so its real depth is unclear.

### 2.7 Training and supervision

Training numbers are high: 10.36 lakh workers were trained in Round 1 of Poshan Bhi Padhai Bhi [VF] ([PIB, 23 Mar 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2243842)), and 8.96 lakh on Poshan Tracker [VF] ([PIB, 5 Dec 2025](https://pib.gov.in/PressReleasePage.aspx?PRID=2199403)).

Supervision is thin. In Madhya Pradesh the CAG found **no refresher training for any worker since 2020**, and vacancies of 17% among supervisors, 40% among CDPOs and 55% among DPOs [VF] ([CAG MP 2026](https://cag.gov.in/webroot/uploads/download_audit_report/2026/MP-Report-No.-2-of-2026-English-06a61c242e0da69.34500633.pdf)). One West Bengal supervisor may oversee 92 centres against a norm of 25 [AN] ([Scroll](https://scroll.in/article/1092864/scroll_in)). Supervision now often means tracking upload percentages in WhatsApp groups [AN] ([TNM](https://www.thenewsminute.com/andhra-pradesh/in-andhras-tribal-anganwadis-digital-apps-are-adding-to-workers-burdens)). Bihar research found that supportive supervisors improved performance while punitive ones demotivated workers [RF] ([John et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7688170)).

The pattern [INF]: the control system checks that **a real beneficiary received a service** (Aadhaar, FRS, geo-tags, photos). It does not check that **a measurement is accurate**, and training has gone into content more than into measurement craft.

### 2.8 What is documented, what is anecdotal, and what must be validated

| Claim the pitch relies on | Evidence level | Status |
|---|---|---|
| Monthly height/weight of all 0–6 children is mandatory and auto-classified against WHO standards | [VF] | Safe to state |
| Poshan Tracker weights are systematically higher than NFHS-5, and wasting is 12.16 pp lower in the matched comparison | [RF] (commentary) | Safe, with caveats |
| Paper registers persist and double entry is common | [AN] (+ pre-2021 [RF]) | State as "widely reported", not as a national rate |
| Relatives often do the data entry | [AN] | State as reported in specific districts |
| Transcription and recording errors flip a meaningful share of SAM/MAM classifications | — | **[HYP]: unquantified; needs unit-level data or field audit** |
| Poshan Tracker has no trajectory-aware plausibility check at entry | [VF] process flow vs [AN] consultant claim | **[HYP]: "not publicly documented"; confirm with a worker or NeGD** |
| Workers would accept 1–3 re-check prompts per page | — | **[HYP]: needs worker interviews** |
| Registers in Karnataka/Telangana use Western numerals vs Kannada/Telugu numerals | — | **[HYP]: needs field check** |

---

## 3. Poshan Tracker already classifies growth, but no public document shows it checks the numbers

### 3.1 What Poshan Tracker already does

Poshan Tracker launched on 1 March 2021 and now runs nationally. The Play Store lists more than 1 crore downloads with a rating of about 3.4 [VF] ([LS SQ 272](https://eparlib.sansad.in/bitstream/123456789/2985947/1/AS272_rLlIOQ.pdf); [Google Play, updated 3 Sep 2026](https://play.google.com/store/apps/details?id=com.poshantracker&hl=en_IN)). Every feature below is officially documented, so the team must **not** present any of them as a gap.

| Capability | Status | Source |
|---|---|---|
| "Poshan Calculator": WHO classification of stunting, underweight, wasting, SAM/MAM, overweight | Exists [VF] | [PIB factsheet, 8 Jul 2026](https://pib.gov.in/FactsheetDetails.aspx?Id=150744) |
| Per-child growth charts | Exists [VF] | [NCeG deck, Sep 2024](https://nceg.gov.in/assets/pdf/eGovAwardsFinal_3Sept2024.pdf) |
| Offline entry; sync within 5 days; offline e-KYC/face match | Exists [VF] | [PIB, 7 Aug 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2296047) |
| 24 languages (12 in an undated process flow, 22 in Sep 2024, 24 in Dec 2024) | Exists [VF] | [LS SQ 272](https://eparlib.sansad.in/bitstream/123456789/2985947/1/AS272_rLlIOQ.pdf) |
| 23-visit home-visit scheduler with counselling videos | Exists, 2026 enhancement [VF] | [PIB, 8 Jul 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2282421) |
| Aadhaar verification and FRS (the only documented AI component) | Exists [VF] | [PIB, 8 Jul 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2282421) |
| Daily tracking: opening, attendance, hot meals, THR, activities | Exists [VF] | [Process flow v2.0](https://wcd.nic.in/poshan/PoshanTracker/Poshan_Tracker_Process_Flow.pdf) |
| District/state/national dashboards, heat maps, public statistics page | Exists [VF] | [PIB, 8 Jul 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2282421) |
| Migration, self-registration, SMS, 1515 helpline | Exists [VF] | [NCeG deck](https://nceg.gov.in/assets/pdf/eGovAwardsFinal_3Sept2024.pdf) |
| **Anthropometric range or plausibility checks at entry** | **Not documented** | The process flow shows only current height, weight and Submit [VF] ([process flow](https://wcd.nic.in/poshan/PoshanTracker/Poshan_Tracker_Process_Flow.pdf)). A 2024 deck says "data entry validations are a must" but gives no rules [VF]. A consultant blog claims "automatic checks on implausible weights" [AN] ([Sambodhi, 10 Sep 2025](https://sambodhi.co.in/?p=20717)). The lead academic critic recommends that "implausible jumps in a child's height or weight should trigger verification" [RF/opinion] ([Tribune, 23 Apr 2026](https://www.tribuneindia.com/news/comment/why-poshan-trackers-promise-needs-better-execution/)) |
| Measurement-quality analytics for supervisors (heaping, z-score SD, drift) | Not found [INF] | — |
| AI validation of growth entries; chatbot | Not announced in any PIB or Parliament source found up to Dec 2026 [VF, absence] | [PIB, 7 Aug 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2296047) |
| Public API or unit-level data | Not found. "Open API" appears only as a "learning" [VF] | [NCeG deck](https://nceg.gov.in/assets/pdf/eGovAwardsFinal_3Sept2024.pdf) |
| Depth of RCH integration | Conflicting [VF vs RF/AN] | See Section 2.6 |

### 3.2 Measurement-side AI is crowded and government-backed

**Wadhwani AI and the Odisha pilot.** In April 2025, Odisha's WCD department launched a pilot with **MoWCD, Wadhwani AI, ICMR-RMRC Bhubaneswar and Poshan Abhiyaan**. Anganwadi workers record child weight, height, and head and chest circumference from short smartphone videos, across six districts [AN/news] ([Careers360/PTI, 8 Apr 2025](https://news.careers360.com/odisha-launches-school-programme-develop-ai-tool-for-monitoring-growth-of-children)). No results have been published. Wadhwani's newborn tool, Shishu Maapan, works offline and has onboarded 92 ASHAs in Daman [AN] ([Wadhwani AI, 6 Nov 2025](https://www.wadhwaniai.org/simplifying-newborn-anthropometry-one-smartphone-video-at-a-time/)). Its NurtureNet model reports a weight MAE of 114.3 g in a model of about 15 MB [RF] ([arXiv 2405.05530](https://arxiv.org/abs/2405.05530)).

**IIIT-Hyderabad and i-Saksham.** IIIT-H's Raj Reddy Centre and the NGO i-Saksham built a tool for Bihar Anganwadis. It derives weight from **photos of the weighing-scale readout** and height from a photo of the child against a chart, with a first phase covering 400 children [AN/institutional blog] ([IIIT-H blog, Aug 2024](https://blogs.iiit.ac.in/?p=25269); [Telangana Today, 9 Aug 2024](https://telanganatoday.com/iiit-hyderbads-ai-tool-to-detect-malnutrition)).

**Child Growth Monitor and AutoAnthro.** Welthungerhilfe's Child Growth Monitor is GPL-3.0. It scans children with camera and depth data, stores data offline, and currently runs predictions in the cloud, with on-device inference planned [VF] ([GitHub](https://github.com/Welthungerhilfe/ChildGrowthMonitor)). AutoAnthro's South Sudan field test processed only 43.4% of scans and detected 32% of wasted children [RF] ([Leidman et al. 2022](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11041446/)).

**What this means [INF].** Poshan Lekha should not compete on measurement. If the government's direction is to move measurement onto the phone, the paper-register problem will shrink over time, and the photo path must be pitched as a bridge.

### 3.3 Data-quality algorithms exist, but as batch tools for surveys and EHRs

**Z-scores.** These are commodity: WHO's R `anthro` (GPL-3, v1.1.0, 29 Jan 2026), `pygrowup` (BSD, 2016, with known mismatches), DHIS2's `d2:zScoreWFH`, and Poshan Tracker's own calculator [VF] ([CRAN anthro](https://cran.r-project.org/web/packages/anthro/index.html); [PyPI pygrowup](https://pypi.org/project/pygrowup/); [DHIS2 forum](https://community.dhis2.org/t/issue-z-score-calculation-in-program-rule/64082)).

**Cross-sectional plausibility.** ENA for SMART and the R package `mwana` cover flagged records, digit preference, and the SD and skewness of z-scores [VF] ([mwana](https://mphimo.github.io/mwana/articles/plausibility.html)).

**Longitudinal within-child implausibility, the closest prior art to "impossible jumps / swapped height-weight".**
- `growthcleanr`, which implements Daymont et al. 2017 for EHR data [RF] ([README](https://search.r-project.org/CRAN/packages/growthcleanr/readme/README.html)).
- Shi et al. 2018: per-child jackknife residuals, Bangladesh data [RF] ([PMC5840491](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5840491/)).
- Woolley et al. 2020: **simulated errors including transposed digits**, 87.7% sensitivity and 99.9% specificity [RF] ([PMC6980495](https://pmc.ncbi.nlm.nih.gov/articles/PMC6980495)).
- A 2023 BMC comparison of six methods using injected outliers on Toronto data and Kenyan severe-malnutrition data [RF] ([BMC MRM 2023](https://link.springer.com/10.1186/s12874-023-02045-w)).

**What the field itself says.** The UNICEF/WHO TEAM brief states that "no gold-standard" outlier method exists. It notes that cross-sectional surveys cannot compare a child with her own trajectory, and **proposes analysing administrative databases to compare outlier methods** [VF] ([TEAM Brief 7](https://data.unicef.org/wp-content/uploads/2026/04/Brief-7-TEAM-ADQ_Outliers-BIVs-v3.pdf)).

**Dimagi.** On CommCare data from about 22,767 children in Madhya Pradesh and Odisha, Dimagi predicts nutrition-status transitions with average precision 0.53, and mentions an "Outlier Detection Tool" for supervision [AN] ([Dimagi, 18 Dec 2025](https://dimagi.com/predictive-analytics-public-health-malnutrition/)).

**Gap [INF].** All of these are batch or retrospective. None was found running at the **point of entry on a worker's phone**, or feeding a decision about which extracted cells a human should confirm.

### 3.4 Handwritten-record VLM research has already established the extraction method

**Munim et al. 2026 (preprint).** This is the closest methodological precedent [RF]. It fine-tuned **Qwen2.5-VL-3B with QLoRA on about 130k handwritten Bengali land-record pages**, reaching field scores of 95.0–96.8% on unseen villages. **Per-field confidence was the minimum token probability.** Pages where every field scored ≥0.99 (52.8% of pages) got a quick check, and 99.3% of those were fully correct. It ran on-premises on a 16 GB GPU for privacy ([arXiv 2611.38024](https://arxiv.org/pdf/2611.38024)).

**Burstein et al. 2025 (preprint, Gambia).** This is the closest domain precedent. On 335 child vaccination cards (6,700 entries), fine-tuned GPT-4o got 79% of dates exactly right, against 92–96% for humans. A self-consistency confidence filter kept 69% of entries at 94% accuracy and routed the rest to review [RF] ([medRxiv](https://www.medrxiv.org/content/10.1101/2025.07.08.25329577v1.full.pdf)).

**IIIT-H forms work.**
- An Indic handwritten-forms pipeline (Hindi/Bengali, 3,700 forms, with human operator verification) [RF] ([CVIT 2024](https://cdn.iiit.ac.in/cdn/cvit.iiit.ac.in/images/ConferencePapers/2024/towards_digitizing.pdf)).
- FormLens (English only) [RF] ([FormLens](https://cvit.iiit.ac.in/images/ConferencePapers/2025/FormLens.pdf)).
- IndicPage-OCR: an adapted GOT-OCR2.0 with a LoRA-tuned 0.5B decoder reached **Hindi page WER 0.082, against 4.94 for off-the-shelf Qwen2.5-VL-3B, and does not cover Kannada** [RF] ([IndicPage-OCR](https://cvit.iiit.ac.in/images/ConferencePapers/2026_01/IndicPage-OCR.pdf)).

**Small models struggle on handwriting.** A 17-model benchmark on a handwritten medical form topped out around 85%, and "smaller and older models performed poorly" [RF] ([arXiv 2604.16504](https://arxiv.org/abs/2604.16504)). On handwritten Marathi legal documents, VLMs "often failed… or hallucinated" [RF] ([arXiv 2512.18004](https://arxiv.org/pdf/2512.18004v1)).

**Conclusion [INF].** Confidence-gated small-VLM extraction with human review is established. Only its application to Anganwadi growth tables, on a phone, in Kannada/Hindi numerals, is new.

### 3.5 Feature-comparison matrix

Legend: **Y** documented; **P** partial; **N** absent or not the design; **?** not established (not "no").

| System | Offline on phone | Paper capture | Indic handwriting | Small open model fine-tuned | Model confidence → human | Scale-photo reading | WHO z / class | Within-child checks **at entry** | Extraction confidence **fused with** growth plausibility | Anganwadi context | Open release |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Poshan Lekha, recommended B** [DD] | Y (target) | Y (one path) | P (numerals only) | Y | Y | N (roadmap) | Y (infrastructure) | Y | **Y** | Y | Y (code, benchmark) |
| Poshan Tracker [VF] | Y (5-day) | N | N | N | N | N | Y | ? (none documented) | N | Y | N |
| Wadhwani / Odisha pilot [AN] | Y | N | N | N | ? | N | P | ? | N | Y | ? |
| IIIT-H RCTS [AN] | ? (web app) | N | N | N | ? | **Y** | Y | ? | N | Y | ? |
| Child Growth Monitor [VF] | P (cloud inference) | N | N | N | ? | N | Y | ? | N | ? | Y (GPL-3.0) |
| growthcleanr / Shi / Woolley / BMC 2023 [RF] | N (batch) | N | N | N | N | N | P | Y (retrospective) | N | N | Y (some) |
| ENA SMART / mwana / anthro [VF] | N | N | N | N | N | N | Y | N | N | N | Y |
| Dimagi SNEH [AN] | ? | N | N | N | N | N | P | P (risk prediction) | N | P | ? |
| Munim et al. 2026 [RF] | N (16 GB GPU) | Y | P (Bengali) | Y | **Y** (token probability) | N | N | N | N | N | P |
| Burstein et al. 2025 [RF] | N (cloud) | Y | N | N (proprietary) | **Y** (self-consistency) | N | N | N | N | N | ? |
| IIIT-H forms / IndicPage-OCR [RF] | ? | Y | P (no Kannada) | Y (IndicPage) | P | N | N | N | N | N | Y |
| Student hackathons (Aarogya Angan, CNTA) [AN] | N | N | N | N | N | N | P | N | N | Y | P |

Sources: as cited in Sections 3.1–3.4; [hackathon projects](https://devfolio.co/projects/aarogya-angan-2b68), [CNTA](https://devfolio.co/projects/child-nutrition-tracking-appcnta-a3a3).

### 3.6 Five direct answers

| Question | Answer |
|---|---|
| **Does the solution already exist?** | **No single system combines the pieces**, but every component has close prior art [RF/VF]. Coverage caveat: GitHub code search, state Anganwadi apps and Hindi/Kannada news were not searched, so "not found" is provisional [INF]. |
| **Is it a re-skin?** | **The R1 Growth Guard is largely a re-skin of Poshan Tracker.** WHO z-scores, SAM/MAM and "newly wasted" flags, growth charts, offline entry and a multilingual UI all exist [VF]. Register extraction, point-of-entry trajectory checks and the fused confirmation policy are not re-skins [INF]. |
| **What is genuinely missing?** | (1) Publicly documented checks on the accuracy of anthropometric entries, as opposed to identity and service delivery [VF absence]. (2) Any tool that decides which extracted or typed values a worker must re-check using the child's own history [INF]. (3) A public Anganwadi growth-register dataset or benchmark [VF absence]. (4) Evidence on which checks work, and at what burden, on Indian administrative data, which the TEAM brief explicitly calls for [VF]. |
| **What is the smallest meaningful gap?** | **Plausibility-aware selective confirmation, evaluated by downstream classification flips, on an open synthetic Anganwadi register benchmark.** It is small enough to build tonight, falsifiable, and useful even if Poshan Tracker adopts it rather than the app [INF]. |
| **Can it complement Poshan Tracker?** | **Yes, but only if it does not become a third app.** Poshan Tracker is the system of record, there is no public API [VF], and workers already juggle several apps (Andhra workers ask for apps to be merged [AN]). It complements Poshan Tracker as: (a) an embeddable open validation module that NeGD or a state app could adopt; (b) a transitional tool for the paper-to-app copying step where paper persists; (c) a benchmark for testing any validation logic, Poshan Tracker's included [DD]. |

---

## 4. Half of the Round 1 feature list should be cut or demoted

### 4.1 Module-by-module audit

| R1 module | Problem addressed and stakeholder | How it works / input→output | Is AI necessary? | Existing tech | Dependencies and failure modes | Success metric | **Verdict** |
|---|---|---|---|---|---|---|---|
| **(a) Register reader**: SmolVLM-500M distilled from Qwen2.5-VL-3B, LoRA | Double entry from paper to app; AWW (or the relative doing entry) | Page photo → structured rows | **Yes** for handwriting → numbers | Munim 2026, Burstein 2025, IIIT-H forms, IndicPage-OCR [RF] | **Teacher is under the Qwen Research Licence "FOR NON-COMMERCIAL PURPOSES ONLY"** [VF] ([LICENSE](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE)); distilling from it carries the restriction into a government tool [INF]. **The SmolVLM2 family is English-only** [VF] ([card](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct)); no Kannada handwriting evidence for any small VLM [VF absence]. Failure modes: row misalignment, decimal loss, hallucinated values | Field exact-match, digit accuracy on a held-out writer | **CHANGE.** Template-guided cell recognition with a small fine-tuned CNN over numeric cells; identity from a pre-loaded roster, never by OCR of names. An Apache-2.0 VLM (Gemma 4 E2B / Qwen3-VL-2B) becomes a laptop comparator now and a finale path on ≥6 GB devices. **Drop Qwen2.5-VL-3B and SmolVLM** |
| **(a′) Low-confidence confirmation by voice/tap** | Catching extraction errors; AWW | Low token confidence → ask worker | Gating logic: lightweight ML | Munim (min token probability), Burstein (self-consistency) [RF] | Confidence alone misses **confidently wrong** reads and **written errors that are read correctly**. Voice adds ASR errors | Errors caught per confirmation | **CHANGE.** Keep tap/keypad; gate on fused confidence + plausibility (the core contribution); cut voice |
| **(b) Scale-display reader**, YOLOv8n | Weight misreading/recording; AWW | Photo of LCD → number | Marginal: seven-segment reading is near-solved and partly deterministic | IIIT-H RCTS 2024 (Anganwadi), Oxford 2019 (93% digits), ssocr, Roboflow sets [RF/VF] | Most centres used spring (dial) scales in 2022–23 [RF]; glare, decimal loss, tare. YOLOv8 licence: **verify before shipping** (Ultralytics distributes it under AGPL-3.0, per background knowledge not verified in the notes) | Digit accuracy on AWC scales | **CUT as a core module.** Roadmap: an optional "evidence photo" stored with an entry and read by a tiny model, credited to prior art |
| **(c1) WHO z-scores and classification** | Classification; AWW, supervisor | Age, sex, weight, height → WAZ/HAZ/WHZ, SAM/MAM | **No.** Deterministic WHO LMS formula | Poshan Calculator, `anthro`, `pygrowup` [VF] | LMS subtleties: age in days, length/height switch at 24 months, restricted LMS above \|z\|>3 [INF from WHO method notes] | Exact agreement with `anthro` on ≥100 synthetic children | **KEEP as infrastructure, not as a contribution** |
| **(c2) Impossible jumps, swapped height/weight** | Recording and transcription errors; AWW | New value + history → flag | Statistical, not deep learning | growthcleanr, Shi 2018, Woolley 2020 [RF] | Needs ≥1–3 prior visits; must not suppress real deterioration | Recall and precision on injected errors | **KEEP: core**, credited to prior art, applied at the point of entry |
| **(c3) Digit heaping** | Rounding; supervisor | Terminal-digit distribution across many records | No (statistics) | ENA SMART, mwana, Dwivedi 2026 [RF] | Meaningless per single entry; surveillance risk if used to rank workers | Heaping index per page or centre | **DEMOTE** to a page-level, worker-facing hint; centre-level analytics is roadmap, opt-in |
| **(c4) "Newly wasted" flag** | Missed SAM/MAM; AWW | WHZ category change between visits | No | Poshan Tracker classifies; Dimagi predicts transitions [VF/AN] | Duplicates Poshan Tracker | — | **KEEP only as a UI consequence**: "this entry changes status: confirm and re-measure before submit". Not a claim |
| **(c5) Isolation Forest on NFHS-5** | Anomaly detection | Unsupervised outlier score on population data | Claimed AI | — | **NFHS-5 is cross-sectional**, so it cannot learn within-child jumps [INF from [TEAM brief](https://data.unicef.org/wp-content/uploads/2026/04/Brief-7-TEAM-ADQ_Outliers-BIVs-v3.pdf)]. A population outlier model **flags the most malnourished children, the ones we must not lose, as anomalies** [INF]. Microdata need DHS registration [VF] ([DHS](https://dhsprogram.com/data/dataset/India_Standard-DHS_2020.cfm?flag=0)). Opaque to judges and workers | — | **CUT.** Replace with WHO fixed biologically-implausible-value limits plus a within-child change model; use published NFHS-5 data-quality statistics only to calibrate synthetic noise |
| **(d) Voice via IndicConformer** | Low literacy, hands-free; AWW | Speech → number | Yes, if used | IndicConformer-600M (MIT, gated), Vosk small-hi (42 MB) [VF] | **No small offline Kannada ASR**: Vosk has none, ML Kit GenAI speech does not list Kannada [VF] ([Vosk](https://alphacephei.com/vosk/models); [ML Kit](https://developers.google.com/ml-kit/genai/speech-recognition/android)); no Android benchmark for IndicConformer [VF absence]; noisy centres; code-mixed numerals; studio bias [RF] ([Vividh](https://huggingface.co/blog/adalat-ai/vividh-benchmark)) | — | **CUT.** Keypad with text-to-speech read-back; voice is an accessibility roadmap item |
| **Runtime**: llama.cpp GGUF Q4 on a 4 GB phone | Offline inference | — | — | llama.cpp, LiteRT-LM [VF] | **Every published phone benchmark is on a flagship.** Qwen3-VL-2B Q4 peaks at 2,269 MB on a 16 GB phone [VF] ([Arm](https://developer.arm.com/ai/models/hugging-face/Arm/qwen3-vl-2b-instruct-q4-k-m-ggml-llama-cpp-vivo-x300/qwen3-vl-2b-instruct-q4_k_m-gguf?targetName=vivo+X300)); Gemma 4 E2B peaks at 676–1,733 MB on an S26 Ultra [VF] ([LiteRT-LM](https://developers.google.com/edge/litert-lm/models/gemma-4)); 3B VLMs took ~22 s per query and ran hot on a OnePlus 13R [RF] ([arXiv 2507.08505](https://arxiv.org/html/2507.08505v2)) | Measured RAM and latency on the team's own phone | **CHANGE.** LiteRT int8 CNN (a few MB) for 4 GB phones; VLM only on ≥6 GB phones or a laptop, labelled unproven on 4 GB |
| **App**: Kotlin, encrypted SQLite, offline sync | Privacy, offline | — | No | Standard Android | Must not add a sync deadline or a third system of record | Works fully offline; nothing leaves the device without an explicit export | **KEEP** for the finale; laptop or phone UI tomorrow |
| **Releases**: weights, synthetic register dataset, error-detection benchmark | Research contribution | — | — | No Anganwadi register dataset found [VF absence] | Synthetic is not real; licences of source data | Dataset card, licence, baseline results | **KEEP and sharpen.** The benchmark plus flip-rate metric is the research anchor |

### 4.2 Round 1 factual claims that need correcting

| R1 claim | What the evidence says | Corrected wording for slides |
|---|---|---|
| "Poshan Tracker ~72M children" | Several official denominators: **over 7.7 crore children** in the live monthly database and **6.3 crore aged 0–5 growth-monitored (~94%)** as of May 2026 [VF] ([PIB, 8 Jul 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2282421)); 7.36 crore under-5s enrolled in Jun 2025 [VF] ([LS AU1011](https://eparlib.sansad.in/bitstream/123456789/2997507/1/AU1011_TdPsxb.pdf)). Total beneficiaries were 10.26 crore in 2024 vs about 8.9 crore in 2026, a drop that is unexplained [VF] | "About 6.3 crore children under 5 are measured every month in Poshan Tracker (PIB, Jul 2026)" |
| "1.3M workers" | **Not an official figure.** 14.03 lakh centres [VF]; 82,065 worker posts vacant [VF]; so ~13.2 lakh in position is **our estimate** [INF]. The World Bank says "1.4 million" [VF] | "~14 lakh Anganwadi centres, each with one worker post; about 82,000 posts vacant" |
| "Wasting 12.2 pp and underweight 13.7 pp lower than NFHS-5 (Jaacks et al., The Lancet)" | The paper is **Jaacks, Awasthi & Kalra, *The Lancet Regional Health – Southeast Asia* 2024;25:100381, a commentary**, not *The Lancet* [RF]. Figures are **12.16 and 13.72 percentage points**, from a comparison restricted to NFHS-5 children weighed at an Anganwadi; surveys were 2019–21 vs 2023; spring vs digital scales; **weight systematically higher in every state** [RF] ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC467062)). Some media wrote "13.7% lower"; use pp [AN] ([The Wire](https://thewire.in/health/data-mismatch-poshan-estimates-lower-prevalence-of-undernutrition-compared-to-nfhs)). NFHS-5 has its own measurement noise [RF] | "In a matched comparison, Poshan Tracker wasting was 12.2 pp and underweight 13.7 pp lower than NFHS-5, with weights systematically higher (Jaacks et al., Lancet Reg Health SE Asia, 2024). The gap has several possible causes." |
| "9 paper registers; only 66 of 780 districts dropped them" | **Secondary and anecdotal** (a book excerpt citing the Poshan Tracker website) [AN] ([Scroll, 28 May 2026](https://scroll.in/article/1092864/scroll_in)); conflicts with the official "11 registers replaced" [VF] and with states being "advised to discontinue" [VF] | "Officially Poshan Tracker replaced 11 registers, but field reports describe paper kept alongside the app (e.g., one account: only 66 of 780 districts had dropped all registers)" |
| "FRS adds 3+ hours/day" | **No source in the notes supports a daily figure.** Field reports give 15–20+ minutes per THR beneficiary vs ~5 before [AN]; the government says OTP is needed once per lifecycle [VF] | "Workers report 15–20+ minutes per ration transaction under FRS (2025 reports); the government says the process was simplified in 2026" |
| "Child Growth Monitor needs 3D/cloud" | Roughly right: uses camera **and depth** data; **predictions currently run in the cloud**, on-device planned; data stored offline [VF] ([GitHub](https://github.com/Welthungerhilfe/ChildGrowthMonitor)) | "CGM uses depth scans and, currently, cloud inference" |
| Any implication that Poshan Tracker lacks offline mode | **Poshan Tracker works offline with a 5-day sync window** [VF] ([PIB, 7 Aug 2026](https://pib.gov.in/PressReleasePage.aspx?PRID=2296047)) | "Poshan Tracker works offline for up to 5 days; our layer adds no sync deadline" |
| SmolVLM-500M for Kannada/Hindi handwriting | SmolVLM2 family is **English-only** [VF] | Remove |
| Qwen2.5-VL-3B as teacher | **Non-commercial licence** [VF] | Replace with Apache-2.0 models |

---

## 5. The defensible novelty is narrow: plausibility-aware confirmation plus a flip-rate benchmark

### 5.1 Which kind of novelty can be claimed

| Novelty type | Defensible? | Reasoning |
|---|---|---|
| **Product novelty** (a new kind of app) | **No** | Poshan Tracker classifies growth; measurement AI is mature or in government pilots; scale-photo reading exists for Anganwadis [VF/AN] |
| **Technical novelty** (a new algorithm) | **Narrowly** | Each piece exists, but **using within-child growth plausibility as a prior that re-ranks and gates OCR outputs** was not found. Munim and Burstein use model-internal confidence only [RF]; growthcleanr-type methods are batch and know nothing about extraction [RF]. Claim with a coverage caveat [INF] |
| **Workflow novelty** | **Yes** | Moving trajectory checks from retrospective cleaning to **point of entry, before submission, on the worker's device**, with prompts limited to likely errors and status-changing values [INF] |
| **New-context novelty** | **Yes** | Anganwadi growth tables; Kannada/Devanagari/Western numerals; 4 GB phones; no connectivity [INF] |
| **Research novelty** | **Yes, if delivered** | A public, labelled synthetic Anganwadi growth-register benchmark with an OCR- and recording-specific error taxonomy, plus a downstream **classification-flip** metric. No prior work found evaluates OCR by downstream nutrition misclassification (coverage-limited) [INF]; the TEAM brief calls for method comparison on administrative data [VF] |

### 5.2 The exact contribution statement

**Claim this** [DD]: "To our knowledge, based on searches listed in our repository, Poshan Lekha is the first open, offline pipeline that decides which Anganwadi growth entries a worker must re-check by combining the model's reading confidence with the child's own growth history and WHO plausibility limits. We release an open synthetic Anganwadi growth-register benchmark and report errors caught per confirmation and the share of children whose SAM/MAM/normal status would flip because of entry errors."

**Do NOT claim** [DD, from prior art in Sections 3.2–3.4]:
- "first AI for Anganwadi growth monitoring" (Wadhwani/Odisha, IIIT-H RCTS);
- "first to read scale displays";
- "a novel plausibility algorithm";
- "first confidence-gated VLM for handwritten records" (Munim, Burstein);
- "first offline AI anthropometry app" (Wadhwani is offline);
- "reads handwritten Kannada" (we read numerals in known cells only);
- "runs a VLM on a 4 GB phone";
- "fixes Poshan Tracker's data", since we cannot fix systematic bias;
- "endorsed by" or "piloted with" any government body, NGO or worker group (none exists);
- "Poshan Tracker has no validation" (say "not publicly documented").

### 5.3 Closest prior art

| Component | Closest existing work | How close | What differs |
|---|---|---|---|
| Register photo → structured numbers + confidence-gated confirmation | Munim et al. 2026 [RF]; Burstein et al. 2025 [RF]; IIIT-H forms / IndicPage-OCR [RF] | High on method | Tabular growth registers; multi-script numerals; phone-scale CNN; **gating informed by growth plausibility** |
| Within-child implausibility | growthcleanr; Shi 2018; Woolley 2020; BMC 2023 [RF] | High on algorithms | Point of entry; fused with extraction confidence; Anganwadi error taxonomy |
| WHO z-scores, SAM/MAM | Poshan Calculator; `anthro` [VF] | Identical | None. Infrastructure only |
| Cross-sectional data quality | ENA SMART / mwana / Dwivedi 2026 [RF] | High | Applied per page as a hint |
| Scale-display reading | IIIT-H RCTS; Oxford 2019 [RF/AN] | Very high | None. Cut |
| Dataset | IIIT-Indic-Form-Test (Hindi/Bengali); Form6000 (English); Kannada-MNIST [RF/VF] | Medium | First Anganwadi growth-register benchmark found, with flip-rate labels |

---

## 6. Direction B wins, but only with three amendments

### 6.1 Five genuinely different directions

| Direction | What it is | Primary user | Core AI |
|---|---|---|---|
| **A. Register-OCR-first digitiser** | Photograph paper registers and auto-fill digital records (the R1 core) | AWW or relative doing entry | Handwriting extraction (VLM or CNN) |
| **B. Verify-before-submit layer** | Every new measurement, photo-read or typed, is scored by extraction confidence × WHO plausibility × the child's own trajectory. Only likely errors and status-changing values go to re-check. Open benchmark plus flip-rate metric | AWW at entry time | Small fine-tuned recogniser + calibrated fusion policy |
| **C. Measurement-evidence / scale photo** | Attach a photo of the scale reading to each weight; auto-read it; detect mismatch with the typed value | AWW; supervisor as auditor | Seven-segment reader |
| **D. SAM referral follow-up loop** | Track each SAM/MAM child from flag → appetite test → NRC/PHC → home visits → recovery, closing the AWW–health loop | AWW, ANM, Medical Officer | Little; mostly workflow |
| **E. Centre-level measurement-quality analytics** | Heaping, z-score SD, weight drift and too-smooth trajectories per centre, to target calibration and supervisor re-measurement | Supervisor/CDPO | Statistics, anomaly detection |

### 6.2 Comparison against explicit criteria

| Criterion | A. OCR-first | **B. Verify-before-submit** | C. Scale evidence | D. SAM follow-up | E. Centre analytics |
|---|---|---|---|---|---|
| Evidence the problem exists | Medium: paper persistence is reported [AN], but officially being retired [VF] | **Medium-high**: weight divergence [RF]; no documented accuracy checks [VF]; expert recommends verification [RF]. Prevalence of entry errors unquantified [HYP] | Medium: spring scales and weight bias [RF] | Low-medium: protocol critiques [AN]; no referral-completion data | Medium-high: same divergence; TEAM brief [VF] |
| Originality | Low-medium (Munim, Burstein, IIIT-H) | **Medium** (fusion, flip metric, benchmark) | Low (IIIT-H RCTS, Oxford, Wadhwani) | Medium | Medium (SMART applied to routine data) |
| AI necessity | High | **Medium**: high on the photo path, low on the typed path | Medium (near-solved) | Low | Low-medium |
| Feasible by tomorrow | Medium (digits only) | **High** (CNN + rules + synthetic pilot) | High | Medium (mock-ups only) | Low (no unit-level data) |
| Feasible by finale | Medium | **High** | Medium | Medium | Medium |
| Measurability | High (CER) | **High** (errors per confirmation, flip rate, time) | High (digit accuracy) | Low (needs field outcomes) | Medium |
| Fit with Poshan Tracker and the government's paper retirement | **Low**: entrenches paper | **High**: works on typed entry; embeddable | Medium: adds a photo burden, like attendance photos [AN] | Medium: overlaps the home-visit scheduler [VF] | Medium: surveillance risk in a punitive context [AN] |
| Theme fit (Small Models, Big Impact) | High | **Medium-high** (via the photo path) | Medium | Low | Low |

**Recommendation: B** [DD]. It is the only direction that scores at least medium on every criterion and high on feasibility, measurability and government fit. It folds in A's photo path as one input. C becomes an optional evidence photo and E becomes an opt-in supervisor view, both later. D stays out of scope.

### 6.3 Testing the coordinator's hypothesis against the notes

| Element of the hypothesis | Evidence for | Evidence against or missing | Verdict |
|---|---|---|---|
| Entry and extraction errors materially change classifications | Professional NFHS-5 enumerators still show 14.36% height digit preference and 4.20% implausible WHZ [RF]; Hapur and Indore anomalies [VF/AN]; one-month age errors bias HAZ [RF] | **No unit-level Poshan Tracker data exist publicly** [VF]. The best explanation of the national gap is **systematic** weight inflation (spring scales, incentives), which B cannot fix [RF] | **Plausible but unquantified.** Present the benchmark as showing the *mechanism*, not real-world prevalence [HYP] |
| Poshan Tracker lacks trajectory-aware checks at entry | Process flow shows none [VF]; the expert recommendation in Apr 2026 implies absence [RF] | A consultant blog claims implausible-weight checks [AN] | **"Not publicly documented."** Verify with a worker before claiming more |
| Plausibility-aware confirmation beats confidence-only gating | Precedents gate on model confidence only [RF]; plausibility methods ignore extraction [RF] | Untested. Risk: routing true deteriorations to "probably wrong" | **Testable tonight.** Report the result even if it is null |
| Classification-flip rate is a meaningful new metric | No prior work found reporting OCR quality as nutrition misclassification [INF] | GitHub/Scholar coverage limited [INF] | **Defensible with a coverage caveat** |
| Synthetic register benchmark is a research contribution | No Anganwadi register dataset found; Kannada handwritten forms under-covered [VF absence/RF] | Synthetic ≠ real handwriting or error rates | **Yes, as v0**, clearly labelled |
| A bridge complementing Poshan Tracker, not entrenching paper | Works on typed entry; embeddable [DD] | Government advises discontinuing registers [VF]; no API [VF] | **Holds only if the demo shows the typed path** and the pitch leads with "verification", not "digitisation" |

**The three amendments** [DD]:
1. **Narrow the impact claim.** Say "catches random recording, transcription and gross measurement errors before they flip a child's status". Do not claim to "fix Poshan Tracker data".
2. **Phrase novelty against what is public.** Say "not publicly documented", and offer the benchmark as a way to evaluate *any* validation logic, Poshan Tracker's included.
3. **Protect the theme fit.** Make the photo path, with a fine-tuned, quantised small model and measured before/after numbers, the visible "Small Models" work. The typed path shows the verification layer is useful beyond paper.

### 6.4 Trade-offs, what not to build, and what would change the decision

**Trade-offs** [INF]:
- B is less visually dramatic than "AI reads registers". Judges may ask, "Isn't this just range checks?" The answer is the measured comparison of rules-only, confidence-only and fused policies.
- B also adds prompts to an overloaded worker, so it lives or dies on confirmations per page.
- It cannot address the largest documented error source (systematic bias). Saying so will earn credibility rather than cost points.

| Do not build | Why |
|---|---|
| Voice confirmation | No small offline Kannada ASR; noisy centres; code-mixed numerals; a keypad with read-back is safer [VF/RF/INF] |
| LLM explanations or chatbot | Classification is deterministic; templated text has no hallucination risk; a 1B LLM uses ~1 GB RAM [VF] ([Gemma3-1B card](https://huggingface.co/litert-community/Gemma3-1B-IT)) |
| Isolation Forest on NFHS-5 | Cross-sectional; flags real SAM children as outliers; DHS access [INF/VF] |
| Scale-display detector as a core module | IIIT-H RCTS already does it for Anganwadis [AN]; spring scales [RF] |
| OCR of names or free text | Unsolved for small models [RF]; use the roster |
| Supervisor ranking dashboard | Punitive supervision context; risk of backlash and gaming [AN/INF] |
| Own growth-chart or z-score UI as a "feature" | Duplicates Poshan Tracker [VF] |
| Own sync server / system of record | Poshan Tracker is the record; no API [VF] |
| Anything derived from Qwen2.5-VL-3B | Non-commercial licence [VF] |

| Evidence that would change the recommendation | How to get it | What changes |
|---|---|---|
| Poshan Tracker already warns on implausible changes against history at entry | Ask 2–3 workers whether the app warns when a weight is far from last month's; ask NeGD later | Contribution narrows to fusion with extraction + benchmark; pitch the photo bridge and the benchmark |
| Paper growth registers are no longer used in the target state | Worker interviews | Drop the photo path from the product; keep the CNN only as a benchmark baseline; theme fit then rests on the VLM/CNN adaptation study |
| Registers use only Western digits | Ask workers; see a blank register | Simplify the numeral scope; drop Kannada/Devanagari digit claims |
| The fused policy does not reduce confirmations vs confidence-only at equal recall | Tonight's pilot | Report the null result honestly; ship confidence gating + WHO limits; keep the benchmark as the contribution |
| Workers reject any extra prompt | Interviews with mock screens | Only flag status-changing values and gross errors |
| The finale assigns a new problem | Organisers' announcement | Reuse the pipeline (Section 12.5) |

---

## 7. Put AI only where pixels become numbers

### 7.1 Where AI belongs and where deterministic logic must rule

| Step | AI or deterministic | Why |
|---|---|---|
| Page detection, deskew, grid, cell cropping | Deterministic (OpenCV) with printed corner markers | Fast, explainable; a learned detector is unnecessary when the template is known [DD] |
| Reading digits in cells | **AI: small fine-tuned CNN** (finale: optional VLM cross-check) | Handwriting needs learned models; numeric cells reduce it to closed-set classification [RF/INF] |
| Turning digit probabilities into field candidates | Deterministic constrained decoding (field grammar) | Cannot produce non-numeric or malformed values [DD] |
| WHO z-scores and classification | Deterministic (WHO LMS) | Exact, auditable, identical to Poshan Tracker's standard [VF] |
| Plausibility (WHO limits, change vs history, swap, decimal, transposition) | Deterministic/statistical | Transparent rules judges and workers can understand [DD] |
| Fusing extraction confidence with plausibility into a re-check decision | **Lightweight ML** (calibrated logistic fusion or Bayesian re-ranking) | This is the learned, testable contribution [HYP] |
| Explanations and prompts | Deterministic templates in local languages | No hallucination [DD] |
| Final decision | **Human only, never auto-submitted** | Child health data; accountability stays with the worker [DD] |

### 7.2 Model candidates

| Model | Role | Size | Licence | Languages / Indic evidence | Memory/speed evidence | Deployment | Fit on a 4 GB phone | Verdict |
|---|---|---|---|---|---|---|---|---|
| **Own digit CNN** (MNIST + Kannada-MNIST + UCI Devanagari digits + team crops) | Cell recogniser | Est. <2 MB int8 [INF] | Own code Apache-2.0 [DD]; data CC BY 4.0 [VF] ([Kannada-MNIST](https://zenodo.org/record/3359691); [UCI](https://archive.ics.uci.edu/dataset/389/devanagari+handwritten+character+dataset)); MNIST licence not verified in notes | Multi-script numerals by design | To be measured | LiteRT | **Yes** [INF] | **Core: demo + finale** |
| **Gemma 4 E2B** (2 Apr 2026) | Layout-flexible extractor; comparator | 2.3B effective; 2.58 GB file | **Apache 2.0** [VF] ([HF](https://huggingface.co/google/gemma-4-E2B)) | "35+ languages" out of the box; Indic not listed | S26 Ultra: CPU 1,733 MB peak, GPU 676 MB [VF] ([LiteRT-LM](https://developers.google.com/edge/litert-lm/models/gemma-4)) | LiteRT-LM with **JSON-constrained decoding** [VF] ([blog, 19 May 2026](https://developers.googleblog.com/en/blazing-fast-on-device-genai-with-litert-lm/)); AI Edge Gallery (Apache 2.0, offline) [VF] ([GitHub](https://github.com/google-ai-edge/gallery)) | Borderline to no [INF] | Finale on ≥6 GB; optional demo |
| **Qwen3-VL-2B** | Alternative VLM; LoRA candidate | Q4_K_M 1,107 MB | **Apache-2.0** [VF] | "100+ languages" claimed; no Indic handwriting data | 2,269 MB peak on a 16 GB phone [VF] ([Arm](https://developer.arm.com/ai/models/hugging-face/Arm/qwen3-vl-2b-instruct-q4-k-m-ggml-llama-cpp-vivo-x300/qwen3-vl-2b-instruct-q4_k_m-gguf?targetName=vivo+X300)) | llama.cpp | No [INF] | Laptop comparator |
| **MiniCPM-V 4.6** | Small VLM | ~1B (card) vs 1.3B (other summary): **conflict** | Apache-2.0 [VF] ([HF](https://huggingface.co/openbmb/minicpm-v-4.6)) | Languages not listed | Android demos; no RAM figures | llama.cpp; LLaMA-Factory | Plausible, unverified | Finale candidate |
| **PaddleOCR-VL 0.9B** | Document OCR VLM | ~1B | Apache-2.0 [VF] ([HF](https://huggingface.co/paddlepaddle/paddleocr-vl)) | 109 languages; Hindi yes; **Kannada not mentioned**; handwriting claimed without numbers | No mobile statement | Transformers, vLLM | Unverified | Laptop comparator |
| **Florence-2-base** | OCR with regions | 0.23B | MIT [VF] ([HF](https://huggingface.co/microsoft/Florence-2-base/blob/refs%2Fpr%2F1/README.md?code=true)) | Not stated | n/s | Transformers | Plausible | Optional |
| SmolVLM2-500M / 2.2B | (R1 choice) | 0.5B / 2.2B | Apache 2.0 | **English only** [VF] ([HF](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct)) | 5.2 GB GPU RAM (2.2B, video) | llama.cpp community | — | **Drop for Indic** |
| Qwen2.5-VL-3B | (R1 teacher) | 3B | **Qwen Research Licence, non-commercial** [VF] | Off-the-shelf Hindi page WER 4.94 [RF] | — | — | — | **Drop** |
| Granite-Docling-258M | Doc conversion | 258M | Apache 2.0 | No Indic, no handwriting [VF] ([HF](https://huggingface.co/ibm-granite/granite-docling-258M)) | — | — | — | Not suitable |
| Surya OCR 2.5 | Doc OCR | 689M | Weights: modified OpenRAIL-M, restricted above $5M funding/revenue [VF] ([README](https://raw.githubusercontent.com/datalab-to/surya/HEAD/README.md)) | Hindi 67.6% on its benchmark | GPU/CPU server | — | No | Avoid |
| IndicPhotoOCR | Printed/scene Indic text | n/s | MIT [VF] ([GitHub](https://github.com/Bhashini-IITJ/IndicPhotoOCR)) | Kannada and Hindi recognisers; **scene text, no handwriting claim** | CUDA examples | — | Unverified | Optional for printed headers |
| GOT-OCR2 + 0.5B LoRA (IndicPage-OCR recipe) | Research recipe | ~0.5B decoder | Not verified in notes | Hindi WER 0.082; **no Kannada** [RF] | n/s | — | Unverified | Finale research path (check licence) |
| Vosk small-hi | ASR | 42 MB | Apache 2.0 [VF] ([Vosk](https://alphacephei.com/vosk/models)) | Hindi only; **no Kannada** | Runs on phones | Android | Yes | Roadmap only |
| IndicConformer-600M | ASR | 600M | MIT, gated [VF] ([HF](https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual)) | 22 languages | No Android benchmark | — | Unproven | Cut |
| Indic-Transcribe-core | ASR | 1.2B, 4.6 GB | Custom "Indic Open Model License" [VF] ([HF](https://huggingface.co/bodhan-ai/indic-transcribe-core)) | Kannada OIWER 7.4 | 9.2 GiB GPU example | — | No | Cut |
| Gemma 3 1B / Sarvam-1 | LLM | 529 MB / 2–3B | Gemma licence / **Sarvam non-commercial** [VF] ([Sarvam-1](https://huggingface.co/sarvamai/sarvam-1)) | — | ~1 GB RSS (Gemma) | — | Risky | Cut |

### 7.3 Recommended stacks

| Layer | (i) Demo, Sun 13 Dec | (ii) Finale, 29–30 Jan |
|---|---|---|
| Platform | Laptop Python app (Streamlit or Gradio), plus the int8 model benchmarked on any available Android phone if time allows. Use an existing Kotlin shell if the team already has one [DD] | Kotlin Android app: CameraX, Room on encrypted SQLite, LiteRT [DD] |
| Capture and alignment | Printed template with four black corner markers and boxed digit cells; OpenCV homography and fixed grid | Template library for 2–3 register formats; blur/glare quality gate; VLM fallback for free layouts |
| Cell recognition | Small CNN trained on public digit sets, **fine-tuned on writers A and B, tested on writer C**, exported int8 | Retrained on a larger synthetic set plus consented worker-written samples of synthetic values |
| Optional VLM comparator | Zero-shot Gemma 4 E2B (AI Edge Gallery) or Qwen3-VL-2B (laptop) on the same pages, only if measured | LoRA-tuned Gemma 4 E2B or Qwen3-VL-2B with JSON schema; must agree with the CNN or the cell is flagged |
| Growth maths | Python WHO LMS (WFA, HFA, WFH) validated against R `anthro` [VF] ([CRAN](https://cran.r-project.org/web/packages/anthro/index.html)) | Kotlin port, unit-tested against `anthro` output (avoids shipping GPL code) [INF] |
| Plausibility and fusion | WHO limits + change vs history + swap/decimal/transposition hypotheses; candidate re-ranking; threshold tuned on the training split | Calibrated logistic fusion; conditional-growth reference; ablations |
| Review UI | Flagged cells only: crop, read value, reason, suggested alternatives, keypad | Same on phone, local languages, optional TTS read-back |
| Storage | Local SQLite/CSV, synthetic data only | Encrypted DB, append-only audit log, image retention policy |
| Output | Verified CSV + "ready to enter in Poshan Tracker" list + re-measure list | Same + QR/CSV export + an embeddable library API |
| Evaluation | Notebook comparing five policies (Section 10) | Benchmark v1 with CLI; public repo |
| Excluded | Voice, LLM, scale reader | Scale "evidence photo" optional; voice and LLM remain roadmap |

### 7.4 End-to-end data flow

| # | Stage | What happens | Output | Failure handling |
|---|---|---|---|---|
| 1 | Input | (a) photo of a register page; (b) typed entry; (c) optional scale photo (finale) | Raw image or values | — |
| 2 | Quality gate | Blur, glare and corner detection | Pass/fail with reason | Ask for a retake, in the local language; never guess from a bad photo |
| 3 | Normalise | Homography from four markers → grid → cell crops. **Rows map to roster children by pre-printed child codes** | Cell crops with (child, field) keys | Row count ≠ roster → stop and ask the worker to map rows |
| 4 | Recognise | CNN per digit slot (10 digits + blank + decimal); temperature-scaled probabilities | Top-k per slot | — |
| 5 | Constrained decode | Field grammar (e.g., weight = 1–2 digits "." 1 digit; height = 2–3 digits "." 1 digit) | Top-N valid candidates with joint probability | No valid candidate → flag the cell |
| 6 | Plausibility | For each candidate: WAZ/HAZ/WHZ; WHO fixed implausible limits (e.g., \|WHZ\|>5, \|HAZ\|>6 [VF via TEAM brief and notes]); change vs last visit; height decrease; swap, decimal and transposition hypotheses | Plausibility score per candidate | No history → WHO limits only, flagged as "first visit" |
| 7 | Fuse and decide | Posterior ∝ P(reading \| pixels) × P(value \| child history). **Flag if** max posterior < τ, OR the model's top reading ≠ the posterior's top reading, OR an implausible-value limit is hit, OR the SAM/MAM/normal category changes vs last visit | Re-check queue with reasons | **Never silently replace** the model's reading with the prior's favourite; show both [DD] |
| 8 | Human review | Worker sees only flagged cells: crop + value + reason ("124 kg? Last month 12.1 kg: decimal missing?") + keypad. Choices: accept, edit, or mark "re-measure" | Confirmed values; action log | "Re-measure" puts the child on today's list |
| 9 | Output | Verified record, WHO classification, status-change notices, templated referral prompt | Ready-to-enter list | — |
| 10 | Store | Encrypted local DB; audit log of original reading, candidates, decision, edit, time taken | — | Photo deleted after confirmation by default [DD] |
| 11 | Export | CSV/QR/printed summary for entry into Poshan Tracker; future library embedding | — | No network needed; no deadline |
| 12 | Learn (finale+) | Confirmed corrections, with consent and de-identified, become training data offline | — | Off by default |

### 7.5 Confidence checks, failure handling and anti-hallucination safeguards

The pipeline is built so that it **cannot invent a number silently** [DD]:
- The recogniser is a closed-set classifier over digits, blank and decimal, so it cannot produce free text. Constrained decoding rejects malformed fields.
- If a VLM is used in the finale, LiteRT-LM's JSON-schema constrained decoding limits its output to typed numeric fields [VF] ([LiteRT-LM blog](https://developers.googleblog.com/en/blazing-fast-on-device-genai-with-litert-lm/)). Any disagreement between VLM and CNN routes the cell to review.
- Confidence is calibrated on held-out crops before thresholds are set.
- Page-level sanity checks (row count, roster match, duplicate child codes) stop the pipeline rather than guess.
- Status-changing values always require explicit confirmation, and nothing is auto-submitted.

A subtle but critical safeguard: **flags must be symmetric** [DD]. An implausible *gain* is flagged as readily as an implausible loss. A plausible drop that crosses −2 or −3 WHZ is shown as "confirm and refer", not "probably an error". If low values alone triggered extra work, workers would learn to avoid recording them, which would reinforce the upward weight bias already documented [INF from [Jaacks 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC467062)].

### 7.6 Why open weights beat a proprietary API here

Open weights are the right engineering choice for this setting, not just a theme requirement [INF]:
- **Privacy.** Child anthropometry and identities stay on the device. FRS has already drawn a DPDP Act challenge [VF] ([LiveLaw](https://www.livelaw.in/amp/high-court/karnataka-high-court/karnataka-high-court-anganwadi-workers-mandatory-facial-recognition-take-home-ration-poshan-20-531594)).
- **Offline operation.** Connectivity failure is the most documented complaint [AN].
- **Cost.** There are no per-call fees across 14 lakh centres.
- **Auditability.** Versioned weights with hashes, reproducible evaluation, and a licence a government can adopt (Apache-2.0/MIT, unlike Qwen2.5-VL-3B's research licence [VF]).
- **Adaptability.** The team can fine-tune locally for scripts and register layouts.
- **APIs are not more accurate here.** Even fine-tuned GPT-4o read only 79% of handwritten child-vaccination dates exactly, below humans, and still needed confidence routing [RF] ([Burstein 2025](https://www.medrxiv.org/content/10.1101/2025.07.08.25329577v1.full.pdf)).

---

## 8. Design for broken phones, relatives doing data entry, and no Kannada speech recognition

### 8.1 Environment constraints and their design consequences

| Constraint (evidence) | Design consequence [DD] |
|---|---|
| Old, broken or low-storage phones; tablets too small even for WhatsApp [AN] ([Scroll](https://scroll.in/article/1092864/scroll_in)) | Models of a few MB; small APK; no VLM requirement on 4 GB devices |
| Poshan Tracker's 5-day offline window; workers travel to find signal [VF/AN] | Fully offline with no sync deadline; export when convenient |
| Workers aged 40+ with Class 10–12 schooling [RF] | Big numeric keypad, icons, local-language strings, very few words |
| Weighing-day time pressure, ~90 under-6 children per centre [AN] | Batch review per page; only flagged cells shown; target a handful of prompts per page, measured |
| Noisy centres; no small Kannada ASR [VF/RF] | No voice input; optional TTS read-back |
| Punitive, metric-driven supervision [AN/RF] | Flags go to the worker, not a supervisor league table; centre analytics off by default |
| Relatives often do data entry [AN] | Re-measure prompts must reach the worker, and a "re-measure list" is printable [INF] |
| Register formats vary by state [INF] | Template library; VLM fallback in the finale |
| Team in Hyderabad (Telugu); R1 targets Kannada/Hindi/English | Digit recognition is script-agnostic; UI strings for Telugu are cheap to add. Validate which numerals real registers use [HYP] |

### 8.2 Datasets

| Dataset | Source | Licence / access | Fields and size | Languages | Intended use | Limitations |
|---|---|---|---|---|---|---|
| Kannada-MNIST | [Zenodo](https://zenodo.org/record/3359691) | **CC BY 4.0** [VF] | Kannada digits in MNIST format; Dig-MNIST 10k out-of-domain | Kannada numerals | Train the CNN | Isolated digits; registers may use Western digits |
| UCI Devanagari Handwritten Characters | [UCI #389](https://archive.ics.uci.edu/dataset/389/devanagari+handwritten+character+dataset) | **CC BY 4.0** [VF] | 92,000 images, 46 classes, 32×32 | Devanagari (incl. digits; digit count not verified) | Train the CNN | Nepali-origin collection; isolated characters |
| MNIST | — (not documented in notes) | Licence not verified | Western digits | — | Train the CNN | Verify licence before redistributing |
| Roboflow "Scale 7 segment digit" | [Roboflow](https://universe.roboflow.com/numbers-dzwss/scale-7-segment-digit-ey4gr) | **CC BY 4.0** [VF] | 301 images, 11 classes | — | Roadmap scale photo | Small; not Anganwadi scales |
| IIIT-INDIC-HW-WORDS | [CVIT](https://cvit.iiit.ac.in/research/projects/cvit-projects/iiit-indic-hw-words) | **No licence stated**: research/eval only [VF] | 872K words, 135 writers | 8 scripts incl. Kannada; no Hindi | Finale evaluation of names/headers | Words, not table cells |
| IIIT-Indic-HW-UC | [CVIT](https://cvit.iiit.ac.in/usodi/ucciohd.php) | No licence; release "after acceptance" [VF] | ~91K camera-captured pages | 13 incl. Hindi, Kannada | Future fine-tuning | Paragraphs; availability uncertain |
| IIIT-Indic-Form-Test | [CVIT 2024](https://cdn.iiit.ac.in/cdn/cvit.iiit.ac.in/images/ConferencePapers/2024/towards_digitizing.pdf) | Released; licence not stated in notes | 3,700 forms | Hindi, Bengali | Comparator | Not growth tables; no Kannada |
| NFHS-5 children's recode (KR) | [DHS](https://dhsprogram.com/data/dataset/India_Standard-DHS_2020.cfm?flag=0) | **Registered DHS login** [VF] | KR file e.g. IAKR7DDT (80.9 MB) | — | Calibrate synthetic distributions (finale) | Cross-sectional; approval time unknown; won't arrive by tomorrow |
| NFHS-5 fact sheets | [DHS fact sheets](https://dhsprogram.com/pubs/pdf/OF43/NFHS-5_India_and_State_Factsheet_Compendium_Phase-II.pdf) | Public | State prevalence | — | Calibration targets, storytelling | Aggregates only |
| WHO Child Growth Standards LMS tables | [WHO](https://www.who.int/tools/child-growth-standards/standards/weight-for-length-height); [CDC mirror](https://cdc.gov/growthcharts/who-data-files.htm) | **No table-specific licence**; WHO site terms [VF] ([WHO software](https://www.who.int/tools/child-growth-standards/software)) | LMS by sex and age/length | — | z-scores | Cite WHO; do not redistribute modified tables as "WHO" |
| Poshan Tracker statistics | poshantracker.in/statistics, per [PIB](https://pib.gov.in/PressReleasePage.aspx?PRID=2296055) | Public dashboard | Aggregates | — | Context | No unit-level data [VF] |
| Anganwadi register images | — | **None found** [VF absence] | — | — | — | Must be created |
| **Team pilot benchmark (tonight)** | Team-written | **CC BY 4.0, "synthetic, team-written, no real child data"** [DD] | ~15–20 pages, ~300–400 fields | Western + some Kannada/Devanagari numerals | Evaluation | 3 writers; not field handwriting |

### 8.3 Synthetic data is appropriate if it is labelled and bounded

Synthetic data is the right choice for tonight and for a public v0 benchmark [INF]:
- No Anganwadi register images exist publicly.
- Real child records would need permission and ethics review.
- The research question, which confirmation policy catches which errors at what cost, depends on known ground truth, and only synthetic data provides that.

**Generation** [DD]:
- Simulate children (age 6–59 months, sex), each with 3–6 monthly prior measurements and a current-month true value.
- Draw starting z-scores so that aggregate prevalence roughly matches NFHS-5 headline figures (stunting 35.5%, underweight 32.1%, wasting 19.3% [VF] ([LS AU1011](https://eparlib.sansad.in/bitstream/123456789/2997507/1/AU1011_TdPsxb.pdf))).
- Grow each child along WHO medians with small random drift.
- Add a few genuine faltering trajectories that cross −2/−3 WHZ, so the evaluation checks that real deterioration is not suppressed.
- Inject labelled errors at a known rate.

**Calibration subtlety** [INF]. NFHS-5's inflated SD (HAZ 1.85) includes measurement noise [RF], so it should not be used as the "true" spread.

**Labelling rules** [DD]:
- Every file and slide says "synthetic".
- A datasheet documents the generator and its parameters.
- Synthetic results are never presented as field accuracy.
- Error-type labels are released so others can reproduce the flip-rate analysis.

### 8.4 Privacy and data minimisation

The design keeps child data off networks and out of the team's hands [DD]:
- Children are identified by roster codes. Names are never OCR'd, and they are optional on the device.
- Only the fields the checks need are stored: DOB, sex, dates, weight, height, and optionally MUAC.
- Page photos are deleted after confirmation by default, or kept encrypted for a configurable short period as the worker's own evidence.
- Everything stays on the device in an encrypted database, with no cloud API and no telemetry.
- Exports are explicit and worker-initiated.
- Development uses synthetic data only.
- The append-only audit log records model readings and human decisions, which supports accountability without surveillance.

Child data falls under the DPDP Act 2023, which is already being litigated over FRS [VF] ([LiveLaw](https://www.livelaw.in/amp/high-court/karnataka-high-court/karnataka-high-court-anganwadi-workers-mandatory-facial-recognition-take-home-ration-poshan-20-531594)). Confirm the specific obligations for children's data with the mentor before any field pilot [HYP]. Any real-data work requires ICDS/CDPO permission, informed consent and ethics review [DD].

---

## 9. A build that fits in one night, and a roadmap that survives the finale

### 9.1 Product architecture and modules

The product has six modules with narrow interfaces, so the verification core can be lifted into Poshan Tracker or a state app without the rest [DD]:

- **Capture**: camera or file input, plus the quality gate.
- **Align**: template, homography and cell crops.
- **Recognise**: CNN, with an optional VLM in the finale; returns top-k candidates and calibrated probabilities.
- **Growth Core**: WHO LMS z-scores, classification and plausibility features. This is a pure library with no UI and no I/O, and it is the embeddable part.
- **Policy**: fusion, flag decisions and reasons.
- **Review & Export**: UI, audit log and CSV/QR.

A separate **Benchmark** package holds the synthetic generator, error injector, policy runner and metrics. It shares the Growth Core and Policy code, so the numbers on the slide come from the same code that runs in the app.

| Module interface (Kotlin/Python signature, illustrative) [DD] | Returns |
|---|---|
| `Capture.take() / Capture.load(path)` | `PageImage` + quality report |
| `Align.align(PageImage, Template)` | `List<CellCrop(childCode, field, image)>` or alignment error |
| `Recognise.read(CellCrop)` | `List<Candidate(value, prob)>` (top-N valid under the field grammar) |
| `GrowthCore.zscores(child, measurement)` | WAZ, HAZ, WHZ, categories |
| `GrowthCore.plausibility(child, history, candidate)` | Features: implausible-value flag, Δz per month, height-decrease, swap/decimal/transposition likelihoods |
| `Policy.decide(candidates, features)` | `Decision(flag: Boolean, reasons, suggested)` |
| `Review.confirm(decision, action, value)` | Audit entry |
| `Export.csv(batch) / Export.qr(batch)` | File / QR |
| `bench run --policy {none,all,conf,rules,fused} --split heldout_writer` | Metrics table |

There are **no network endpoints in the core**: the design is offline-first and Poshan Tracker remains the system of record [DD]. If a supervisor view is ever needed (Direction E, roadmap), it would be an opt-in, aggregate-only endpoint such as `POST /v1/aggregates` carrying no child-level data.

### 9.2 Database tables and relationships

| Table | Key columns | Relationships |
|---|---|---|
| `awc` | awc_id, name, district, ui_language, register_template_id | 1–N `child` |
| `child` | child_id (pseudonymous code), awc_id, sex, dob, dob_source (certificate/recall/Aadhaar), roster_row, active | N–1 `awc`; 1–N `measurement` |
| `page_capture` | page_id, awc_id, template_id, captured_at, quality_score, image_ref (encrypted), deleted_at | 1–N `extraction` |
| `extraction` | extr_id, page_id, child_id, field, topk_json, top_value, top_prob, crop_ref | N–1 `page_capture`; N–1 `measurement` |
| `measurement` | meas_id, child_id, visit_date, weight_kg, height_cm, muac_cm (nullable), length_or_height, source (photo/typed), status (draft/verified/exported) | N–1 `child`; 1–N `check_result`; 1–N `confirmation`; 1–1 `classification` |
| `check_result` | check_id, meas_id, rule_id, feature_value, flag_level, reason_code | N–1 `measurement` |
| `classification` | meas_id, waz, haz, whz, wasting_cat, stunting_cat, underweight_cat, changed_vs_prev | 1–1 `measurement` |
| `confirmation` | conf_id, meas_id, extr_id (nullable), action (accept/edit/remeasure), old_value, new_value, time_ms, user_id | N–1 `measurement` |
| `audit_log` | log_id, ts, actor, event, payload_hash | Append-only |
| `export_batch` | batch_id, created_at, format, meas_ids | N–N `measurement` |
| `model_registry` | model_id, version, sha256, licence, metrics_json | Referenced by `extraction` |
| `user` | user_id, role (worker), pin_hash, language | — |

### 9.3 Screens and user flow

1. **PIN login and centre selection**: language chosen once.
2. **Today's weighing list**: roster with due children and a "re-measure" badge.
3. **Capture choice**: "Scan register page" or "Type values". In the finale, an optional "Scale photo".
4. **Alignment preview**: green grid overlay, with a retake prompt if the quality gate fails.
5. **Re-check queue**: the only screen most pages need. Each card shows the cell crop, the read value, a one-line reason in the local language, suggested alternatives and a big keypad, with **Accept / Edit / Re-measure** buttons.
6. **Child card**: growth curve with the new point, WHO category, and a status-change banner ("Now MAM: confirm, re-measure, refer per protocol").
7. **Page summary**: children verified, prompts resolved, values corrected, status changes, re-measure list.
8. **Export**: CSV/QR/printable list for entry into Poshan Tracker.
9. **Settings**: language, photo retention, data wipe.

The typed path skips screens 3–4. The same queue appears inline when a typed value is flagged [DD].

### 9.4 Tonight's build plan (about 19 hours to the 2:00 PM join)

This plan assumes work starts around 19:00 IST on Saturday 12 Dec and that the team has little working code from R1. The notes contain no record of current build state, so if a partial VLM pipeline exists, keep it as the comparator [DD]. Sleep is staggered so that one person can babysit training runs.

| Time (IST) | Hafsa: problem, vision, ML | Sowmya: app and demo | Rumiza: Growth Guard and evaluation |
|---|---|---|---|
| 19:00–19:45 | **All**: freeze scope to B; agree the template; assign the pitch outline | | |
| 19:45–20:45 | Colab: download Kannada-MNIST, UCI Devanagari, MNIST; train baseline CNN | Make the template PDF (10 rows: S.No, pre-printed child code, sex, weight kg, height cm; four corner markers; boxed digit cells) and print 20 copies; start the UI skeleton | Write the synthetic generator: 150–200 children, histories, current truth; inject labelled errors; print "writing sheets" |
| 20:00–20:30 (parallel) | With the mentor: phone 2–3 Anganwadi workers in Hyderabad (script in the Assumptions section) | | |
| 20:45–22:00 | **All three hand-write 5–7 pages each** from the writing sheets, using varied pens; 2 pages in Kannada numerals, 2 in Devanagari; photograph each page twice (good light flat; dim light angled) | | |
| 22:00–01:00 | OpenCV alignment and cell crops; auto-label crops from ground truth; fine-tune on writers A+B; test on writer C; int8 export; log size, accuracy, latency | Review-queue UI: crop + value + reason + keypad; child card with growth plot; summary screen | Python WHO LMS; validate against R `anthro` on 100 synthetic children; implement checks; candidate re-ranking; five policies |
| 01:00–05:00 | Staggered sleep (about 4 h each); one person keeps jobs running until 02:00 | | |
| 05:00–07:30 | Integration; run all pages | Polish the demo flow; typed-entry path | Evaluation notebook; results table with counts |
| 07:30–08:30 | **All**: record a 2.5-minute backup demo video (local MP4) and screenshots | | |
| 08:30–10:30 | Slides 1–3, 9, 11; model/licence table | Slides 5, 10; demo script | Slides 4, 7, 8; Q&A bank split |
| 10:30–12:00 | **All**: two timed rehearsals on Google Meet with screen share; Q&A drill using Section 11.3 | | |
| 12:00–13:15 | Lunch; fixes; final tech check: college IDs, cameras, chargers, hotspot, local video file | | |
| 13:15–13:55 | Close other apps; open demo, slides PDF and video; test audio; join early | | |
| 14:00 | **Join** | | |

### 9.5 Pilot benchmark recipe

| Parameter | Recommendation [DD] |
|---|---|
| Pages and writers | 15–20 pages; 3 writers (5–7 each) |
| Rows and fields | 10 children per page; weight (kg, 1 decimal) and height/length (cm, 1 decimal); child code and sex pre-printed |
| Total | ~150–200 child rows, ~300–400 numeric fields |
| Numerals | Mostly Western; 2 pages Kannada numerals; 2 pages Devanagari (adjust after talking to workers) |
| History | 3–6 prior monthly values per child stored digitally (synthetic) |
| Written errors (on paper) | ~10% of fields, labelled: decimal dropped, digit transposition, height/weight swap, row shift, 1/7 and 4/9 confusions, terminal-digit rounding, implausible jump |
| True deteriorations | A handful of children with real (synthetic) faltering across −2 or −3 WHZ |
| Capture | Two photos per page (good, poor) |
| Split | Fine-tune on writers A+B; test on writer C (rotate if time permits) |
| Ground truth | CSV: true value, written value, error type, history, true category |
| Re-measurement assumption | A "re-measure" action returns the true value (state this simplification) |
| Release | CC BY 4.0, "synthetic, team-written, no real child data" |

### 9.6 Roadmap

| Phase | When | Deliverables [DD] | Exit criteria |
|---|---|---|---|
| **0. Round 2 demo** | 13 Dec | Laptop pipeline; pilot benchmark v0; five-policy results; int8 numbers; backup video; corrected slides | Live demo runs end to end on a held-out page; all numbers traceable to the notebook |
| **1. Enhanced prototype** | 14 Dec – ~10 Jan | Kotlin app with LiteRT CNN, Kotlin LMS unit-tested against `anthro`, encrypted DB, review queue; usability sessions with 3–5 workers using **synthetic** values; benchmark v0.1 public with datasheet | A worker completes a page unaided; prompts per page and time measured |
| **2. Finale-ready** | by 28 Jan | LoRA-tuned Gemma 4 E2B or Qwen3-VL-2B as a layout-flexible extractor on ≥6 GB phones, cross-checked with the CNN; 2–3 register templates; ablations; a generic "extract → validate → confirm → evaluate" kit for an on-the-day problem | Kit adapts to a new form in under 3 hours in a mock run |
| **3. Long-term** | 3–12 months | Seek ICDS/CDPO permission for a supervised field pilot with ethics review; Telugu and other scripts; Growth Core packaged as a library for NeGD or state apps; opt-in centre-level quality view (E); optional scale evidence photo (C) | Field override and re-measure outcomes measured; any partnership documented before it is claimed |

---

## 10. Measure errors caught per confirmation, not just OCR accuracy

### 10.1 Metrics

| Metric | Definition | Why it matters | Show on 13 Dec? |
|---|---|---|---|
| Digit accuracy / field exact match | Correct digits or fields ÷ total, on the held-out writer | Model quality | Yes |
| Calibration (ECE) | Gap between confidence and accuracy | Thresholds only work if confidence is meaningful | If time allows |
| **Errors caught per confirmation** (flag precision) | True errors among flagged cells ÷ flagged cells | Burden efficiency, the core claim | **Yes** |
| Error recall | Errors caught ÷ all errors (written + extraction) | Safety | Yes |
| Confirmations per page | Flagged cells per page | Worker burden | Yes |
| Residual error rate | Errors remaining after review ÷ fields | Final quality | Yes |
| **Classification-flip rate** | % of children whose WHZ (SAM < −3, MAM −3 to < −2, not wasted ≥ −2), WAZ or HAZ category in the final record differs from the true category | Links errors to referral decisions | **Yes** |
| **Critical flips** | True SAM/MAM children recorded as not wasted | Missed referrals, the worst outcome | **Yes** (counts) |
| Suppressed deteriorations | True deteriorations labelled "probably error" or auto-corrected | Guards against the prior hiding real cases | Yes (counts) |
| Time per page | Stopwatch, review included | Burden vs manual entry | Yes (team as proxy) |
| Model size / RAM / latency | Before vs after int8; laptop and phone | "Small Models" evidence | Yes |
| Field metrics: acceptance, override rate, re-measure outcomes | From real use | Real-world effect | No: future |

### 10.2 Test cases

| Class | Cases |
|---|---|
| **Normal** | Clean page, good light, Western numerals, plausible values; typed entry with no errors |
| **Difficult** | Dim or angled photos; Kannada/Devanagari numerals; cramped or overwritten digits; values near the −2/−3 cut-offs; length→height switch at 24 months; a 3-month gap since the last visit; a new child with no history; adjacent rows with similar values |
| **Failure / adversarial** | Corners cut off; wrong template; more rows written than the roster; blank cells; grams instead of kg; a **true** sudden weight loss from illness (must show "confirm and refer", not "error"); **consistent +0.5 kg bias on every child (expected to pass undetected: document as a limitation)**; marginal notes; a photo of last month's page |

### 10.3 Fair baselines

Compare on the same pages and the same held-out writer [DD]:

- **P0: no review.** Raw extraction submitted.
- **P1: confirm everything.** The upper bound on burden.
- **P2: confidence-only gating.** Minimum digit probability below τ, the Munim-style baseline [RF].
- **P3: rules-only.** WHO limits + change vs history + swap/decimal checks, the "Poshan-Tracker-could-do-this" baseline.
- **P4: fused**, our method.
- **Manual-typing baseline**: one member types 3 pages from photos into a plain form with no checks, timed and scored. This proxies the current paper→app copying. Say plainly that team members are not Anganwadi workers.

Compare P2, P3 and P4 at **matched error recall** (for example, confirmations needed to catch 90% of injected errors), or at a matched confirmation budget. The hypothesis [HYP] is that **P4 needs fewer confirmations than P2 for the same recall and catches written errors P2 cannot see**. P2 cannot catch a cell that was correctly read but wrongly written.

### 10.4 Simulated versus field validation

Synthetic pilots can show *mechanism*: which policy catches which error type, at what prompt cost, and how errors propagate into classification. They cannot show real error prevalence, real handwriting, worker acceptance, or effect on referrals [INF].

The field path [DD]:
1. Usability sessions with workers using **synthetic** values only.
2. With ICDS permission and ethics review, consented, de-identified register images transcribed against independent re-entry.
3. A supervised pilot measuring override rates, re-measure outcomes and time.

Be explicit with judges that steps 2–3 have not happened.

### 10.5 What can honestly be shown tomorrow

**Can be shown, if produced tonight** [DD]:
- held-out-writer digit and field accuracy, with counts ("x of y fields");
- the five-policy table with confirmations, errors caught, residual errors, flips and critical flips;
- CNN size and accuracy before vs after fine-tuning and int8 quantisation;
- laptop latency, and phone latency if measured;
- `anthro` agreement for the z-score code;
- a working live demo;
- any worker conversations, reported verbatim and anonymously, with the number of people spoken to.

**Cannot be claimed**: field accuracy, any deployment, partnership or endorsement, real error prevalence in Poshan Tracker, a 4 GB VLM, Kannada handwriting recognition beyond numerals.

With roughly 300–400 fields and ~30–40 injected errors, percentages will have wide uncertainty, so **show raw counts beside every percentage** [INF].

---

## 11. A strict panel would mark the R1 design down on originality, feasibility evidence and integration

### 11.1 Criterion-by-criterion simulation

Scores are qualitative: Weak / Fair / Good / Strong. "R1 as written" means the Round 1 proposal pitched unchanged. "B, executed" means the recommended version with tonight's pilot actually delivered [INF].

| Criterion | R1 as written | B, executed | Strengths | Weaknesses / missing evidence | Risks | Likely challenge |
|---|---|---|---|---|---|---|
| Problem understanding (Impact) | Fair | Good | Real, high-stakes setting; documented PT–NFHS weight divergence | No worker conversations; mis-cited Lancet paper; "3+ hours/day" unsupported | Over-claiming error prevalence | "Have you met an Anganwadi worker?" |
| Originality & design | Weak-Fair | Good | Fused gating and flip metric are specific and testable | Growth Guard duplicates Poshan Tracker; method precedents (Munim, Burstein) uncited in R1 | "This is range checks" | "How is this different from Poshan Tracker and growthcleanr?" |
| Technical depth & open-source AI (Theme) | Fair (ambitious, unverified) | Good-Strong | Fine-tuning + int8 with measured before/after; licence-clean table | R1 teacher licence; English-only student; no measurements | Judges probe 4 GB claims | "What's your licence and where does it run?" |
| Feasibility & progress | Weak | Good | Live demo; pilot numbers; repo | No field data; small pilot | Live demo failure | "Show it on a page you didn't train on." |
| Impact & sustainability | Fair | Fair-Good | Embeddable library; no runtime cost | No partner; cannot fix systematic bias | Seen as a parallel app | "Who adopts this?" |
| Clarity / presentation | Fair (too many modules) | Good | One story: one wrong digit → one missed child | — | Overrunning 10 minutes | — |
| Team participation | Unknown | Good | Clear role split | — | One member dominating Q&A | Questions aimed at the quietest member |
| Answers to questions | Unknown | Good | Question bank below | — | Bluffing on unknowns | Licence, privacy, integration |

### 11.2 The three weakest areas and concrete fixes

**1. Originality against Poshan Tracker and prior art.**
- *Fix*: open with what Poshan Tracker already does.
- Show the closest-prior-art slide.
- Make one narrow claim (Section 5.2).
- Prove it with the P2-vs-P3-vs-P4 comparison.
- Never present z-scores or "newly wasted" as features.

**2. Feasibility claims and evidence of progress.**
- *Fix*: replace the VLM-on-4 GB story with a measured small CNN.
- Show size, accuracy and latency before and after fine-tuning and quantisation.
- Present the Apache-2.0 VLM as a measured comparator or a finale path.
- Correct every R1 citation.
- Demo on the held-out writer's page.

**3. Field grounding and integration.**
- *Fix*: talk to 2–3 workers tonight and quote them honestly, or state that the team has not yet.
- Pitch as an embeddable verification module plus benchmark, explicitly "not a third app".
- Show the typed-entry path.
- Report time per page alongside accuracy.

### 11.3 Hard questions and credible answers

| # | Topic | Question | Answer (keep each under ~40 seconds) |
|---|---|---|---|
| 1 | Problem | Poshan Tracker replaced registers in 2021. Why read paper at all? | Officially, 11 registers were replaced and states were advised to stop paper [VF]. But field reports describe paper kept alongside the app and relatives transcribing it [AN]. Our core is verification; it runs on typed entries too. The photo path is a bridge where paper persists, and we would drop it where paper is gone. |
| 2 | Problem | How do you know entry errors matter, rather than measurement bias? | We don't know their prevalence: there is no public unit-level data. The documented national gap looks like systematic weight inflation (spring scales, incentives), which our tool cannot fix, and we say so. We target random recording and transcription errors and implausible changes. Even trained NFHS-5 enumerators show 14% height digit preference [RF]. Our benchmark shows the mechanism; a field audit would show prevalence. |
| 3 | Problem | Describe an Anganwadi worker's weighing day. | Monthly weight and height for every child under 6, about 90 per centre, using four devices if available. Often written on paper first, then entered in Poshan Tracker, sometimes by a relative, alongside THR authentication and home visits [VF/AN]. |
| 4 | Problem | Have you spoken to any Anganwadi workers? | Answer truthfully: "We spoke to N workers on [date]; they said …", or "Not yet. These are the five questions we will validate first." Never imply field work that did not happen. |
| 5 | Government | Doesn't Poshan Tracker already compute z-scores and flag SAM/MAM? | Yes, and we don't claim that. We use the same WHO standard only to see whether a new value would *change* a child's status, so the worker re-checks before submitting. |
| 6 | Government | Does Poshan Tracker already validate entries? | Public documents don't describe anthropometric checks. The process flow shows height, weight, Submit [VF]. A consultant blog claims implausible-weight checks [AN], and the lead academic critic recommended trajectory-based verification in April 2026 [RF]. So: not publicly documented. Our benchmark can evaluate whatever Poshan Tracker does. |
| 7 | Integration | There's no public API. How does this reach Poshan Tracker? | Correct, none is public [VF]. Three routes: (1) the Growth Core as an open library NeGD or a state app embeds; (2) for now, a verified, ordered list that speeds up the copying step where paper exists; (3) the benchmark, to test any validation logic. We don't want to be a third app. |
| 8 | Burden | Won't this add work, like FRS did? | It shows only flagged cells, and we measure confirmations per page and time per page against manual typing. If it doesn't save net effort, it shouldn't ship. No photos are mandatory and nothing goes to supervisors by default. |
| 9 | Originality | Munim et al. already did confidence-gated VLM extraction. What's new? | We build on it. They gate on token probability alone [RF]. We add the child's growth history as a prior, which catches confidently wrong reads and correctly read but wrongly written values. We measure errors caught per confirmation and status flips, on Anganwadi tables, with a phone-sized model. |
| 10 | Originality | Why not just use growthcleanr? | It is a retrospective EHR cleaner [RF]. We apply similar logic at the moment of entry and fuse it with extraction confidence. Our rules-only baseline (P3) is essentially that, and we report whether fusion beats it. |
| 11 | Originality | IIIT-H already reads scale photos for Anganwadis. | Yes, so we dropped scale reading as a contribution [AN]. |
| 12 | AI necessity | Couldn't simple range checks do this? | For typed entries, mostly yes, and we say so. AI is needed to turn handwriting into numbers, and the learned part is how we combine model confidence with plausibility. Our table compares rules-only with fused. |
| 13 | AI necessity | Why not an LLM to explain results? | Classification is deterministic. Pre-written local-language messages can't hallucinate, and a 1B LLM uses about 1 GB of RAM [VF]. |
| 14 | Licensing | Your R1 used Qwen2.5-VL-3B. Licence? | The Qwen Research Licence, non-commercial only [VF], so we dropped it. Our stack is our own CNN (Apache-2.0) trained on CC BY 4.0 data; VLM options are Gemma 4 E2B and Qwen3-VL-2B (Apache-2.0). |
| 15 | Licensing | Is it really open source? | Code Apache-2.0, weights Apache-2.0, data CC BY 4.0. WHO tables are cited, with no specific licence stated [VF]. `anthro` (GPL-3) is used only to validate, not shipped. We say "open-weight" for anything under a custom licence. |
| 16 | Model choice | Why a small CNN, not a VLM? | Our fields are numbers in known cells, phones have 4 GB, and published VLM phone figures are flagship-only (676–1,733 MB peak for Gemma 4 E2B) [VF]. We measured both on the same pages (show the comparison if run). |
| 17 | Model choice | Can SmolVLM read Kannada? | Its model card says English-only [VF]; we removed it. |
| 18 | Accuracy | What's your accuracy? | Only on our pilot: x of y fields on a held-out writer, on synthetic team-written pages. Not field accuracy. |
| 19 | Multilingual | Kannada handwriting is unsolved. What about names? | We never OCR names; children are picked from the roster. We read only numerals, trained on Western, Kannada and Devanagari digits. Which numerals real registers use is our first field question. |
| 20 | Multilingual | You're in Hyderabad. Why Kannada? | The finale is in Karnataka and much of the FRS/union evidence is from there. The recogniser is script-agnostic, and Telugu UI and numerals are a small addition we'd validate with local workers. |
| 21 | Privacy | How do you protect child data? | Everything stays on the device in an encrypted database. Roster codes, no name OCR; photos deleted after confirmation by default; no cloud or telemetry; explicit exports; synthetic data in development. Real data only with ICDS permission and ethics review. |
| 22 | Privacy/API | Why not use GPT-4o or Gemini? They'd be more accurate. | Not necessarily: fine-tuned GPT-4o read only 79% of handwritten child vaccination dates exactly, below humans [RF]. APIs also need connectivity, send child data off-device, cost per call at 14 lakh centres, and can't be audited or adapted the same way. |
| 23 | Offline | What about the 5-day sync window? | Poshan Tracker's offline window is 5 days [VF]. Our layer needs no network at all; export happens when the worker chooses. |
| 24 | Feasibility | Will it run on a ₹8,000 4 GB phone? | The int8 CNN is a few MB (show the measured size and latency). We do **not** claim a VLM on 4 GB. |
| 25 | Feasibility | Phones are broken and relatives enter data. Does your design survive that? | It works on any Android phone with a camera. Re-measure prompts need the worker, so we print a re-measure list. A relative entering data still benefits from transcription checks. |
| 26 | Scalability | How would this scale to 14 lakh centres? | As a library inside Poshan Tracker or state apps: tiny models, no server cost. The bottleneck is register-format templates, which the VLM fallback addresses in the finale. |
| 27 | Implementation | Registers differ by state. | Template library plus a VLM fallback for unseen layouts, cross-checked against the CNN. |
| 28 | Evaluation | Your benchmark is synthetic and written by you three. Biased? | Yes, partly. We hold out one writer, label everything synthetic, and release the generator. The next step is worker-written pages of synthetic values, then consented field data. |
| 29 | Evaluation | What is the classification-flip rate? | The share of children whose WHO wasting, stunting or underweight category differs between the true values and the final record. We report it before and after review for each policy, especially true SAM/MAM recorded as normal. |
| 30 | Evaluation | What if fusion doesn't beat confidence-only? | Then we report that and ship confidence gating plus WHO limits. The benchmark is still the contribution. |
| 31 | Social impact | Couldn't flags be used to punish workers? | That's why flags go to the worker, not a supervisor ranking, and centre-level analytics are off by default. Supervision is already metric-driven and often punitive [AN/RF]. |
| 32 | Social impact | Won't flagging low weights make workers avoid recording them? | Flags are symmetric: implausible gains are flagged as readily as losses, and a plausible drop is shown as "confirm and refer", never "probably wrong". |
| 33 | Sustainability | Who maintains this after the hackathon? | It is an open-source public good with near-zero running cost. We'd seek adoption by NeGD, state ICDS departments or NGOs. We have no partnership today and won't claim one. |
| 34 | Finale | If the finale gives a new problem, what do you bring? | A reusable kit: synthetic-data and error-injection generator, small-model fine-tune and quantise scripts, an extract → validate → confirm pipeline, and an evaluation harness with selective-confirmation metrics. |

---

## 12. Ten minutes, three voices, one live demo with a fallback

### 12.1 Logistics checklist

The slot is **Sunday 13 Dec 2026, join at 2:00 PM IST on Google Meet**, about 20 minutes, with an 8–10 minute presentation including the demo, then questions. **All three members must attend with college IDs and cameras on** [VF] ([official site](https://event.india.acm.org/hackathon/home/)). Follow the organisers' email if it adds instructions.

If the team is in one room [DD]:
- use one audio device, with the others muted and speakers off, to avoid echo;
- keep all three faces visible;
- have ID cards within reach;
- put the backup demo video on the presenter's local disk, not a streaming link;
- keep a second laptop logged in as a fallback sharer;
- have a phone hotspot ready.

### 12.2 Run sheet (target 9:30, leaving 30 s of buffer)

| # | Time | Slide | Content | Speaker |
|---|---|---|---|---|
| 1 | 0:00–0:25 | Title | Team, theme "Small Models, Big Impact", one-line promise: "Catch the wrong digit before it hides a malnourished child" | Hafsa |
| 2 | 0:25–1:35 | One child, one wrong digit | The weighing day; paper → app; a dropped decimal or 7↔1 flips a child from MAM to normal; workload context (51 min/day on registers in the MP study; double entry [RF/AN]); PT–NFHS weight divergence, cited correctly with caveats | Hafsa |
| 3 | 1:35–2:25 | What already exists, what doesn't | Poshan Tracker does WHO classification, charts, offline, 24 languages; Wadhwani/MoWCD video measurement; IIIT-H scale photos; growthcleanr batch cleaning. Missing: checking entries at the moment of entry against the child's own history | Hafsa |
| 4 | 2:25–2:55 | What we changed since Round 1 | Cut voice, Isolation Forest, Qwen2.5-VL-3B (licence), scale reader; why. Shows rigour | Rumiza |
| 5 | 2:55–3:45 | How it works | Photo or typed → small model → plausibility prior → only risky cells to the worker → verified record. Nothing auto-submitted | Sowmya |
| 6 | 3:45–6:15 | **Live demo** | Script in Section 12.3 | Sowmya drives, Rumiza narrates the flags |
| 7 | 6:15–7:00 | Growth Guard logic | Posterior = reading confidence × growth plausibility; WHO LMS validated against `anthro`; symmetric flags | Rumiza |
| 8 | 7:00–7:50 | Pilot results | Five-policy table with counts; flips and critical flips; time per page vs manual typing; limits of synthetic data | Rumiza |
| 9 | 7:50–8:30 | Small models, open weights | CNN before/after fine-tune and int8 (size, accuracy, latency); licence table; why not an API; VLM as finale path with honest memory figures | Hafsa |
| 10 | 8:30–9:15 | Fit, privacy, roadmap | Embeddable module, not a third app; on-device privacy; field-validation plan; finale readiness | Sowmya |
| 11 | 9:15–9:35 | Close | Contribution sentence; what we will release; the one question we will validate first with workers | Hafsa |

### 12.3 Demo script: live path and fallback

**Live path** (all data synthetic, said aloud):
1. Sowmya holds a held-out writer's handwritten register page to the camera, or loads its photo.
2. The alignment overlay appears.
3. The extracted grid shows cells coloured by confidence.
4. The re-check queue opens with three cards. Rumiza narrates each:
   - **Card 1**: weight read as "124", last month 12.1 kg. "Decimal missing?" Suggested 12.4 → worker taps Accept 12.4.
   - **Card 2**: height 3 cm lower than last month → "Re-measure". The child is added to the re-measure list.
   - **Card 3**: a high-confidence, plausible reading that moves the child from normal to MAM → "Confirm and refer". This shows true deterioration is surfaced, not suppressed.
5. Rumiza points out a low-confidence but plausible cell that the fused policy did *not* flag, which is why prompts stay few.
6. The child card shows the growth curve and the new category.
7. Page summary, e.g., "10 children, 20 values, 3 checks, 2 corrected, 1 status change".
8. Switch to typed entry: type 21.4 for a child last weighed at 12.4 → instant transposition flag.
9. Close on the CSV "ready for Poshan Tracker" list.

**Fallbacks, in order**:
- capture fails → load the stored photo;
- app crashes → play the 2.5-minute local backup video, with Sowmya narrating;
- screen share fails → Hafsa shares the same video and slides PDF from her laptop;
- presenter's connection drops → the next member continues from the slides PDF; the run sheet is printed for all three.

**Rehearse each fallback once** [DD].

### 12.4 Roles

The suggested split fits the notes, and nothing in the research argues for changing it [DD]:
- **Hafsa Nayeem (team lead)**: problem, vision and ML. Owns the digit model, fine-tuning and quantisation, and the model and licence table. Answers problem, government and model questions.
- **Nali Venkata Sowmya**: app, architecture and demo. Owns the UI, data flow, privacy and integration story. Answers app, offline, privacy and Poshan Tracker-fit questions.
- **Rumiza M Sutar**: Growth Guard and evaluation. Owns the WHO LMS code, plausibility and fusion, the synthetic benchmark and metrics. Answers originality-of-method, metrics and benchmark questions.

Pre-agree a **hand-off rule**: the owner answers first in about 30 seconds and another member adds at most one sentence. Make sure each member answers at least one question, since participation is scored.

### 12.5 Finale readiness when problem statements may arrive on the day

The 10th edition gave out problem statements on the day of the finale [VF] ([10th-edition page](https://event.india.acm.org/hackathon/)), and the 11th edition is silent. Prepare for both cases [DD]:

- **(1) If the team continues its own project**, the Phase 2 deliverables apply.
- **(2) If a new problem is assigned**, bring a reusable kit:
  - synthetic-data and error-injection generator;
  - fine-tune → int8 → LiteRT export scripts for a small CNN and for a LoRA'd Apache-2.0 VLM;
  - an Android shell with camera, encrypted offline DB and a review queue;
  - the selective-confirmation evaluation harness;
  - a one-page model and licence cheat sheet.
- **Practice**: run one timed 6-hour mini-hack on an unrelated form-digitisation problem before January.
- **Ask early**: email the organisers (acmwievents@gmail.com [VF]) whether finalists keep their projects and what code may be pre-built. Keep a public repo with honest commit history.

---

## Assumptions that need interviews or field validation

Call or visit 2–3 Anganwadi workers in Hyderabad tonight if at all possible, through the mentor or local contacts. Ask for blank register formats only, take no photos of child records, and record answers anonymously [DD].

| # | Assumption | Why it matters | How to test (tonight → later) | If false |
|---|---|---|---|---|
| 1 | Paper growth registers are still kept and copied into Poshan Tracker in Telangana/Karnataka | Justifies the photo path | Ask: "Do you write weights on paper first? Who types them into the app?" → field survey | Drop the photo path; verification on typed entry only |
| 2 | Registers use Western digits (vs Telugu/Kannada/Devanagari) | Scope of numeral training | Ask, or see a blank or self-filled sample → collect consented samples of synthetic values | Simplify the recogniser |
| 3 | Poshan Tracker doesn't warn when a value is far from the child's history | Core novelty | Ask: "If you type 124 instead of 12.4, does the app stop you? If a child's weight jumps 3 kg?" → NeGD | Narrow claim to fusion + benchmark |
| 4 | Workers would accept 1–3 re-check prompts per page | Adoption | Show a paper mock of the re-check card | Flag only status-changing and gross errors |
| 5 | Who does the data entry | Who sees prompts | Ask directly | Add a re-measure list for the worker |
| 6 | Scale type in use (spring/digital) | Scale-photo roadmap | Ask | Keep the scale module cut |
| 7 | DOB source and reliability | HAZ errors | Ask how DOB is recorded | Add a DOB-uncertainty flag |
| 8 | Time spent on monthly growth entry | Baseline for the time-saved claim | Ask for an estimate → time-motion later | Revise the value proposition |
| 9 | Phone RAM and Android version | Runtime choices | Ask for the phone model | Adjust model sizes |
| 10 | Supervisors re-measure or check entries | Where flags belong | Ask | Possibly add a supervisor sample-check feature (opt-in) |
| 11 | Errors near cut-offs are common enough to flip categories in real data | Impact magnitude | Cannot test tonight → unit-level audit with permission | Reframe impact as error-catch rate only |

---

## Conclusion

The audit's main finding is that **Poshan Lekha's value lies in trusting the numbers, not in reading the paper**. India has already built the pipes: a national app, WHO classification and 94% monthly measurement coverage. What no public document shows is any check that a child's new weight is believable against her own history before it decides whether she is called malnourished. That reframing turns a crowded, licence-fragile digitisation pitch into a narrow, testable contribution: decide what a worker must re-check, measure it in errors caught per confirmation and in children whose status flips, and release the benchmark so anyone, Poshan Tracker included, can be evaluated against it.

The less comfortable implication is that the largest documented distortion, systematically higher recorded weights, comes from equipment and incentives that no entry-time model can see. A team that says this out loud, shows measured small-model work on pages it did not train on, and treats worker burden as a first-class metric will be more convincing than one that promises a VLM on every 4 GB phone. The single most valuable hour before 2:00 PM on Sunday may be a phone call with an Anganwadi worker who can say whether the app already stops her when she types 124 instead of 12.4.

