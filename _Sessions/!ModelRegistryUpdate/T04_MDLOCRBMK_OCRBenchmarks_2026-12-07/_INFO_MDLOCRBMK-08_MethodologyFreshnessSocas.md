# INFO: Benchmark Methodology, Freshness Probe and SOCAS Scoring

**Doc ID**: MDLOCRBMK-IN08
**Goal**: Read the methodology of each OCR benchmark, probe how fast each adds new models and which model families it covers, and score each published methodology with SOCAS
**Depends on**: `_INFO_MDLOCRBMK-02_Sources.md [MDLOCRBMK-IN02]`, `_INFO_MDLOCRBMK-03_BenchmarkLandscape.md [MDLOCRBMK-IN03]`
**Supersedes**: the benchmark recommendation in `[MDLOCRBMK-IN03]` section "Recommendation" and `[MDLOCRBMK-IN07]` section 1 (see section 6)
**Timeline**: Created 2026-12-07, Updated 2 times (2026-12-07 - 2026-12-07)
**Decision 2026-12-07**: OpenOCR for capability, speed and price; FlowX GAUGE latency as cross-check; Roboflow, OCRBench v2, LMArena excluded. Recorded in `../_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01]` Section 5.9.7

## Summary

No benchmark meets all four selection criteria: 1) adds new models in days not months, 2) covers OpenAI, Anthropic, Gemini and xAI, 3) covers Kimi, Qwen, GLM and other open models, 4) measures transcription fidelity. FlowX GAUGE, chosen as primary in IN03 and IN07, fails criteria 1 and 3 as fetched on 2026-12-07.

- **FlowX GAUGE Document OCR**: last change 2026-11-13, 24 days before the read date. Not listed: Claude Fable 5.2 (released 2026-11-09), Gemini 4 Carbon (public 2026-11-10), GPT-6.2 Astra and Sol (2026-11-17), Gemini 4 Neon (2026-11-18). Its own claim "Each major model release is run within days" does not match its changelog. No Kimi, no GLM, Qwen only as local runs. SOCAS: OK (0 of 22 violated, 3 flagged)
- **OpenOCR**: model discovery is automated and covers OpenAI, Anthropic, Gemini, xAI, Qwen, GLM and Kimi. Clean-corpus snapshot published 2026-11-14; hard-corpus measurements continue after that date (e.g. GPT-6.2 Sol and Claude Opus 5.5 measured 2026-11-28). Scoring lags for some models: Kimi K3 and Claude Fable 5.2 are still "awaiting measurement". Its test set (olmOCR-bench rules) is the closest match to the PDF-to-markdown task of `transcribe.md`. SOCAS: OK (0 of 23 violated, 5 flagged)
- **Roboflow RF-OCRv2**: freshest observed. GPT-6.2 and Gemini 4 Neon appear in a leaderboard evaluated 2026-11-27, at most 10 and 9 days after release. Single run per configuration, no interval. Direct page fetch failed (HTTP 429), so scoring rests on search excerpts. SOCAS: PARTIAL FAIL (1 of 22 violated, 1 flagged, 2 NO INFORMATION)
- **OCRBench v2**: self-declared quarterly updates ("We aim to update this benchmark every quarter"), so it fails criterion 1 by its own statement. Task mix is question answering, localization and reasoning, not transcription. SOCAS: OK (0 of 21 violated, 3 flagged)
- **LMArena Vision OCR category**: continuous human preference votes, no ground truth, fidelity not measured. Direct page fetch failed (HTTP 403), so scoring rests on the aggregator page and search excerpts. SOCAS: OK (0 of 21 violated, 3 flagged, 2 NO INFORMATION)

SOCAS flags signs of sloppiness in the published methodology text. It does not rank benchmarks and does not judge fit for our use (SOCAS-AP-10). Selection follows the criteria above, not the SOCAS verdicts.

## Table of Contents

1. [Method and Limits of This Run](#1-method-and-limits-of-this-run)
2. [Freshness and Coverage Probe](#2-freshness-and-coverage-probe)
3. [Methodology Profiles](#3-methodology-profiles)
4. [SOCAS Scoring](#4-socas-scoring)
5. [Fit Against the Selection Criteria](#5-fit-against-the-selection-criteria)
6. [Corrections to Earlier Documents](#6-corrections-to-earlier-documents)
7. [Open Items](#7-open-items)
8. [Sources](#8-sources)

## 1. Method and Limits of This Run

- **Read date**: 2026-12-07. All freshness values are as fetched on this date
- **Labels**: `[VERIFIED]` = the page was opened with the fetch tool and the text was read. `[PARTIAL]` = text seen only in a search-result excerpt of the page. `[ASSUMED]` = no source found. Earlier documents (IN03 to IN07) labelled search-result content `[VERIFIED]`; that label was wrong for those statements
- **Pages read directly**: FlowX methodology and changelog, OpenOCR benchmark page, OCRBench v2 project page, llmbenchmark.ai LMArena page, Hugging Face olmOCR-bench dataset card
- **Pages not readable**: Roboflow `/evals` and `/evals/ocr` (HTTP 429 on three attempts), `arena.ai` OCR leaderboard (HTTP 403). Statements about them rest on search excerpts and carry `[PARTIAL]`
- **Release dates** of models come from vendor pages (OpenAI, Anthropic, Google). Release dates of older models come from the `MODEL_INVENTORY.md` release column read earlier in this session
- **SOCAS rule set**: `SOCAS_RULES.md` plus `SOCAS_WRITING_RULES.md` (`PromptSystemV4.7/skills/write-documents/`). `SOCAS_COMMUNICATION_RULES.md` and `SOCAS-CM-01` were not loaded
- **Scored text**: the published methodology and ranking text of each benchmark, as read. The tables of model scores were not scored

## 2. Freshness and Coverage Probe

### FlowX GAUGE Document OCR

- **Last change**: 2026-11-13 (`ollama-cloud/inkling-2-small:cloud` added). 24 days without a change at the read date [VERIFIED: changelog]
- **Population**: all 42 changelog entries are dated 2026-11-08 to 2026-11-13, including embedding and decision models. The list was created in one batch, so the lag below is release-to-first-listing, not a steady-state cadence [VERIFIED]
- **Release-to-first-listing**:
  - `claude-opus-5-5`: 2026-09-22 → 2026-11-08 = 47 days
  - `gpt-6-luna`: 2026-09-23 → 2026-11-08 = 46 days
  - `gpt-6.1-terra`: 2026-10-08 → 2026-11-08 = 31 days
  - `gemini-4-argon`: 2026-10-13 → 2026-11-08 = 26 days
  - `grok-4.7`: 2026-09-18 → 2026-11-10 = 53 days
- **Not listed at the read date**:
  - `claude-fable-5-2`: released 2026-11-09, 28 days [VERIFIED: Anthropic page excerpt]
  - `gemini-4-carbon`: public 2026-11-10, 27 days [VERIFIED: Google blog excerpt]
  - `gpt-6.2-astra`, `gpt-6.2-sol`: released 2026-11-17, 20 days [VERIFIED: OpenAI page excerpt]
  - `gemini-4-neon`: released 2026-11-18, 19 days [VERIFIED: Google blog excerpt]
- **Stated policy**: "Each major model release is run within days." [VERIFIED: methodology section 10]. The observations above do not match it
- **Coverage**:
  - OpenAI: gpt-5.4, gpt-6-luna, gpt-6.1-sol, gpt-6.1-terra
  - Anthropic: claude-haiku-5-5, claude-opus-5-5, claude-sonnet-5-5
  - Gemini: gemini-3.8-flash, gemini-4-argon
  - xAI: grok-4.3, grok-4.7
  - Mistral: mistral-large-4, mistral-small-2603, two OCR models
  - Open models: only local runs on Ollama (gemma4, qwen3.5:9b, qwen3.8:27b-mlx, mimo-v2.6:9b, muse-glimmer, bonsai-2, ministral-3, PaddleOCR-VL, chandra-ocr-2)
  - Not covered: Kimi, GLM [PARTIAL: models list from search excerpt, consistent with the changelog read directly]

### OpenOCR

- **Rankings page snapshot**: clean-corpus `ocr-shared-11-normalized/v2`, scorer `ocr-shared-11-scorer/v2`, published **2026-11-14**; hard corpus `olmocr-hard-20/v2` [VERIFIED]. The page snapshot is 23 days old, but hard-corpus measurements continue after it (e.g. GPT-6.2 Sol and Claude Opus 5.5 measured 2026-11-28)
- **Population**: 196 canonical models displayed, 178 complete ranked runs, 14 awaiting measurement [VERIFIED]
- **Discovery**: automated from OpenRouter. New canonical models appear within days; hard-corpus scores can lag weeks to months [VERIFIED]
- **Coverage**: OpenAI, Anthropic, Google, xAI, Mistral, Qwen, GLM, Kimi and many open-weight models via OpenRouter [VERIFIED]
- **Awaiting measurement (2026-12-07)**: Claude Fable 5.2, Kimi K3 (Fireworks), Qwen3.8 Max Prime, Kimi K2.6, Kimi K2.7 Code, GPT-4o (2024-11-20), Claude Opus 4.8 and others [VERIFIED]
- **Measurement dates observed**: GPT-6 Luna 2026-10-22; Claude Opus 5.5 and GPT-6.2 Sol 2026-11-28 [VERIFIED]

### Roboflow RF-OCRv2

- **Leaderboard evaluated**: 2026-11-27. Pricing updated 2026-12-06 and 2026-12-07 [PARTIAL: search excerpt]
- **Listed in that leaderboard**: GPT-6.2 Sol and Astra (released 2026-11-17, at most 10 days earlier), Gemini 4 Neon (2026-11-18, at most 9 days), Claude Fable 5.2 (2026-11-09, at most 18 days), Gemini 4 Carbon (public 2026-11-10, at most 17 days). The evaluation date is a batch date, so these are upper bounds [PARTIAL]
- **Coverage**: OpenAI, Anthropic, Gemini, Qwen4 Max, and 36 open-weight models in the "Open-Source OCR Models" list (Muse Spark, Mistral Large 4, MiMo, GLM 5.3 Flash, Qwen3.8 27B, Kimi K3 and others), 58 models on the OCR leaderboard [PARTIAL]
- **Not seen in the excerpts**: xAI Grok. Whether each open-weight model in the list carries an RF-OCRv2 score is `[ASSUMED]`

### OCRBench v2

- **Cadence**: "We aim to update this benchmark every quarter." Leaderboards dated 2026.03, 2026.06, 2026.09 [VERIFIED]
- **New models**: by community submission ("If you have open-source models on Hugging Face or accessible APIs, sharing them with us would greatly help") [VERIFIED]
- **Coverage**: the leaderboard tables are not in the fetched text, so model families cannot be checked [VERIFIED: gap]

### LMArena Vision, OCR category

- **Arena page**: 2026-11-25, 854,323 votes, 126 models [PARTIAL: search excerpt, direct fetch HTTP 403]
- **Aggregator read 2026-12-07**: 85 models with a result; leader Claude Fable 5 (1337), then Gemini 3.8 Flash (1330), Claude Opus 5.5 (1329). Whether Claude Fable 5.2 has a rating is unknown [VERIFIED: llmbenchmark.ai page]
- **Cadence**: votes arrive continuously. How many votes a new model needs before it is listed is `[ASSUMED]`, not checked

## 3. Methodology Profiles

### 3.1 FlowX GAUGE Document OCR

- **Task**: transcribe a document image; score the exact field values found in the output [VERIFIED: [FlowX methodology](https://research.flowx.ai/benchmarks/methodology) A3]
- **Corpus**: 100 synthetic pages from fake data. Five layouts written for the task (invoice, hand-filled form, discharge letter, till receipt, tick-box certificate), three languages (Romanian, English, Slovenian), each page clean, scanned, photographed or faxed. Handwriting is imitated with fonts, "easier to read than real handwriting" [VERIFIED: A1]
- **Reference answers**: the values are drawn first and the page is rendered from them, so the answer key is not a reading of the image [VERIFIED: A2]
- **Metric**: field accuracy = share of a page's known values found in the transcription, averaged over 100 pages. Light normalisation of case, whitespace, markup and number, date and phone formats; diacritics must be right. An error, an empty answer or a cut-off output scores zero [VERIFIED: A3]
- **Uncertainty**: 95% Agresti-Coull interval with the 100 pages as cases; a model is tied with the best when its score is at least the best score minus the best score's margin [VERIFIED: section 05, A3]
- **Runs and settings**: each page runs once; thinking off, or at the lowest level where it cannot be turned off ("minimum thinking"); identical prompts and output budgets; prompt text not published on the page [VERIFIED: A5, section 06]
- **Cost and latency**: list price per 1,000 pages at measured tokens, no caching; API latency is the request round trip [VERIFIED: section 09, A6]
- **Fit for transcription**: the metric checks that known values appear somewhere in the output. It does not check reading order, omissions of other text, or layout. The top 8 models are statistically tied (97.8 to 94.4, margins about ±4 to ±5) [PARTIAL: tie statement from search excerpt], so the benchmark does not separate the leading models

### 3.2 OpenOCR (olmocr-hard-20)

- **Task**: convert hard scanned pages to text; each page has its own rule checks [VERIFIED: [OpenOCR benchmark](https://open-ocr.com/benchmark)]
- **Corpus**: 20 pages, 141 checks, four groups of 5 pages: tables (25 checks), multi-column (21), hard-to-read scans (26), math (69). The 25 + 21 + 26 + 69 sum equals 141 [VERIFIED]. Pages come from AI2 olmOCR-bench, a set of 1,403 PDFs with 7,010 unit tests, licence ODC-BY-1.0 [VERIFIED: [dataset card](https://huggingface.co/datasets/allenai/olmOCR-bench)]
- **Check types**: the four hard groups are Tables (25 checks), Multi-column layouts (21 checks), Hard-to-read scans (26 checks), Math (69 checks). The published page says each page has its own checks and a basic text-presence check does not add to the quality score [VERIFIED]. The olmOCR-bench source set includes text presence, text absence (headers, footers, page numbers), natural reading order, table cell relations and math formula layout [VERIFIED: dataset card], but OpenOCR does not state which of these types appear in the 141 hard checks
- **Selection**: 80 hard pages first; then 20,000 balanced 20-page mixes; the mix that best matched the 80-page results was kept. "Across 400 balanced mixes, the same top model won 99% of the time." [VERIFIED]
- **Metric**: the four group pass rates are averaged; a model that invents text on a blank page loses up to 15 points [VERIFIED]
- **Uncertainty**: 95% confidence range; overlapping ranges share a tier; method of the range not stated [VERIFIED]
- **Run rule**: only complete 20-page runs are ranked; changed images, answers or scoring rules make a new benchmark version [VERIFIED]
- **Second set**: 11 everyday images (typed text, handwriting, receipts, invoices, tables, dense text, one website screenshot) are shown per model but "do not change rank". Ten have a complete answer key; the website screenshot has expected lines [VERIFIED]
- **Fit for transcription**: closest match to the PDF-to-markdown task (reading order, tables, math, absence of page furniture). Limits: only 20 hard pages, so wide intervals (±6 to ±8); the hard quality score does not reflect clean-document performance; the clean corpus is reported separately. The concern that absence checks penalize headers and footers is not supported by the published methodology; the page states page-specific rule checks and does not list blanket absence checks among the 141 hard checks [VERIFIED]

### 3.3 Roboflow RF-OCRv2 (all statements `[PARTIAL]`, search excerpts)

- **Task**: questions about text in real-world images: single value, transcription, structured JSON, text localization with boxes
- **Reference and metric**: ground truth, deterministic scoring; "Overall" of the OCR task and "Overall" of Vision Evals (mean of RF-ODv2 mAP@50 and RF-OCRv2) are different quantities
- **Runs**: "one run per configuration"; low and high reasoning effort reported separately; "A single run does not provide a run-to-run range."
- **Cost and speed**: tokens read from the provider response, cost = tokens times published price at the last price sync, speed = wall-clock per sample
- **Not visible in the excerpts**: number of samples, how the images were selected
- **Fit for transcription**: the transcription sub-score is near the ceiling for the top models (98.1 to 99.1 in the excerpt), so it does not separate them; the other three categories are not transcription. Token, cost and speed per sample are the useful part for token optimization

### 3.4 OCRBench v2

- **Task**: large multimodal models on text recognition, localization, handwritten content extraction and reasoning; English and Chinese [VERIFIED: [project page](https://99franklin.github.io/ocrbench_v2/)]
- **Corpus**: 10,000 human-verified question-answer pairs, 31 scenarios, plus a private test set of 1,500 manually annotated images [VERIFIED]
- **Result stated**: "most LMMs score below 50 (100 in total)" [VERIFIED]
- **Known sensitivity**: with a prompt adapted to the model's box format, Qwen2.5VL-7B reached a text-spotting score of 51.6 on public data, "a significant improvement compared to the default prompt" [VERIFIED]. The default prompt can disadvantage models
- **Fit for transcription**: low. Tasks are question answering, localization and reasoning; full-page transcription is not the unit

### 3.5 LMArena Vision, OCR category

- **Task**: users upload an image and a prompt; two anonymous models answer; the user votes. The OCR category holds conversations tagged as images with text and prompts that ask for the text, for example "extract the article text" [PARTIAL: [Arena blog](https://arena.ai/blog/re-introducing-vision-arena-categories)]
- **Metric**: Bradley-Terry rating from pairwise votes, bootstrapped for intervals in the VisionArena paper (100 resamples) [PARTIAL: [VisionArena paper](https://arxiv.org/pdf/2412.08687)]
- **Selection**: voters opt in; category tagging "isn't required" [PARTIAL]
- **Fit for transcription**: low for fidelity. Votes reward the answer a person prefers, not verbatim text. Useful at most as a preference signal

## 4. SOCAS Scoring

**Context (SOCAS-AP-03)**: content type = public methodology and ranking pages of a benchmark; audience = practitioners who choose models; purpose = justify published scores; stage = final. Field file = writing. One holistic pass, P1 then P2 rules. `self-evaluation`: not applicable (the scoring agent did not write the scored text). Verdict bands were not re-run, so scores are one-run values (SOCAS-AP-10). Severity: LOW = 6, MEDIUM = 4.

Minor notes (score 8) are listed for transparency and are not findings.

### 4.1 FlowX GAUGE methodology

- **LOW** Unqualified Claim (SOCAS-GN-05): "Each major model release is run within days." Methodology, section 10. "Major" and "within days" are not defined; the changelog's last addition is 2026-11-13 and five releases of 2026-11-09 to 2026-11-18 are not listed (section 2). The factual check belongs to `/fact-check`
- **LOW** Significance and Testing Misread (SOCAS-GN-12): "with the 100 pages as cases and each page's score taken as its outcome". Appendix A3. The Agresti-Coull interval is defined for pass/fail outcomes; a page score is a fraction of fields and no reason is given. The tie rule uses only the best score's margin. `[ASSUMED]` assessor judgment, not checked by a statistician
- **LOW** Vague Word Where a Measure Belongs (SOCAS-WR-10): "Identical prompts, output budgets and settings for every vendor." Section 06. Prompt text and budgets are not on the page; "Each case runs several times" gives no count
- **Minor (8)**: GN-01 "Human-checked gold answers replace them before results publish" (section 04) next to published agreement-with-production scores on other tasks; GN-03 "found in the model's transcription" has no stated matching rule; GN-10 "The five layouts were written for this task" without a selection reason; WR-02 list prices without a source; WR-03 no date or author on the page; WR-04 and WR-05 the owner appears only in the footer and in "It mirrors the document-reading step of FlowX document intake"
- **Summary**: violated 0 of 22 applicable; flagged 3; SKIP 7 (GN-11, GN-13, WR-01, WR-06, WR-07, WR-09, WR-11, conditions unmet); web checks: 5 sources (methodology OK, changelog OK, three vendor release pages OK as excerpts); P2 rules: run; **verdict OK**

### 4.2 OpenOCR benchmark page

- **LOW** Unsupported Conclusion (SOCAS-GN-04): "the calibration keeps the result close to the larger test". Section "Built to separate models". The kept mix is "the mix that best matched the 80-page results", then said to match them; no agreement figure is shown
- **LOW** Numbers Without Base (SOCAS-GN-09): "Across 400 balanced mixes, the same top model won 99% of the time." Same section. 400 mixes against 20,000 tried are not reconciled; the top model is unnamed; how the mixes were drawn is not stated
- **LOW** Significance and Testing Misread (SOCAS-GN-12): "We also show a 95% confidence range. When two ranges overlap, they share a tier." Section "Complete runs only". The method of the range is not stated; the 141 checks sit on 20 pages (5 per group)
- **LOW** Missing Date, Author, Version or Scope (SOCAS-WR-03): "If we change an image, an answer, or the scoring rules, it becomes a new benchmark version." Section "A result you can check". The page names no current version, date or author; `olmocr-hard-20/v2` appears only on the ranking page. Presence test, capped at 6 (SOCAS-AP-12)
- **LOW** Undisclosed Commercial Interest (SOCAS-WR-05): "One API, every OCR provider." Page footer. The owner sells access to the engines it ranks (links "Engines", "Pricing", "Compare Engines"); the benchmark text does not say so
- **Checked source (SOCAS-WR-01)**: olmOCR-bench exists, 1,403 PDFs, 7,010 tests, ODC-BY-1.0, matches the page (OK: confirmed)
- **Minor (8)**: GN-01 blank-page penalty is on the rankings page, the benchmark page says "average"; GN-05 "We test the things people actually upload" while the rank uses four hard groups; GN-10 only complete runs are ranked; WR-02 no data link for the 20,000 mixes; WR-04 company named, no person; WR-10 "rough scans"
- **Summary**: violated 0 of 23 applicable; flagged 5; SKIP 6 (GN-11, GN-13, WR-06, WR-07, WR-09, WR-11); web checks: 3 sources (benchmark page OK, dataset card OK, rankings page as excerpt); P2 rules: run; **verdict OK**

### 4.3 Roboflow Vision Evals, OCR (low confidence: excerpts only)

- **MEDIUM** Significance and Testing Misread (SOCAS-GN-12): "Gemini 4 Carbon (high) leads Gemini 4 Neon (high) on OCR score (89.7% vs. 89.2%)." OCR leaderboard headline. A 0.5-point gap is called a lead while the same site says "A single run does not provide a run-to-run range."
- **LOW** Undisclosed Commercial Interest (SOCAS-WR-05): "Best OCR Models 2026: Benchmarked & Free to Try | Roboflow". Page title of the OCR model page. A "Deploy" action sits beside each ranked row; the platform vendor ranks models it also deploys, and the methodology excerpt does not state this
- **NO INFORMATION**: GN-09 (number of samples not in the excerpts), GN-10 (image selection not in the excerpts)
- **Minor (8)**: GN-01 compare page says "LLM-judged accuracy for the rest" while the evals page says "No human votes, no subjective judgment" (retired tasks); GN-02 "Overall" names two quantities; GN-03 "effort" is not defined across vendors; WR-04; WR-10 "real-world images"
- **Summary**: violated 1 of 22 applicable; flagged 1; NO INFORMATION 2; SKIP 7 (GN-11, GN-13, WR-01, WR-06, WR-07, WR-09, WR-11); web checks: not run, 3 direct fetches failed with HTTP 429 (SKIP: inaccessible), search excerpts used; P2 rules: run; **verdict PARTIAL FAIL**. Re-run after a successful fetch (section 7)

### 4.4 OCRBench v2 project page

- **LOW** Unsupported Conclusion (SOCAS-GN-04): "The consistent evaluation trends observed across both public and private test sets validate the OCRBench v2's reliability." Abstract. No statistic is shown (for example rank correlation); consistent trends do not establish reliability
- **LOW** Unqualified Claim (SOCAS-GN-05): "currently the most comprehensive set of tasks". Abstract. Unqualified superlative; the only comparison given is "4X more tasks than the previous multi-scene benchmark"
- **LOW** Vague Word Where a Measure Belongs (SOCAS-WR-10): "a high proportion of difficult samples". Abstract. No number or definition of "difficult"
- **Minor (8)**: GN-10 selection and annotators of the 1,500 private images not stated; WR-02 the 51.6 text-spotting score has no link to a run; WR-03 authors only via the arXiv link, contact email present; WR-04
- **Summary**: violated 0 of 21 applicable; flagged 3; SKIP 8 (GN-11, GN-12, GN-13, WR-01, WR-06, WR-07, WR-09, WR-11); web checks: 1 source (project page OK); the leaderboard tables are not in the fetched text and were not scored; P2 rules: run; **verdict OK**

### 4.5 LMArena Vision OCR (low confidence: aggregator page and excerpts)

- **LOW** Unqualified Claim (SOCAS-GN-05): "The more you vote, the more reliable and representative the leaderboard becomes." Arena FAQ `[PARTIAL]`. "Representative" is unqualified; voters opt in
- **LOW** Biased Counting (SOCAS-GN-10): "Each message can be tagged into one or more categories, though tagging isn't required." Arena categories blog `[PARTIAL]`. OCR category membership depends on optional tagging; counts per category are not stated on the pages seen
- **LOW** Significance and Testing Misread (SOCAS-GN-12): "Claude Fable 5 led with 1337, ahead of Google Gemini 3.8 Flash at 1330." llmbenchmark.ai page. A 7-point lead without an interval. Arena publishes bootstrap intervals (paper); this page shows none. Scored 6 not 4 because the page says results are "shown as published"
- **NO INFORMATION**: WR-05 (commercial relationships of the platform not checked), WR-08 (category definitions come from a blog of 2025-10-03; whether they changed was not checked)
- **Minor (8)**: WR-10 "Frontier"
- **Summary**: violated 0 of 21 applicable; flagged 3; NO INFORMATION 2; SKIP 8 (GN-08, GN-11, GN-13, WR-01, WR-06, WR-07, WR-09, WR-11); web checks: 1 source read (llmbenchmark.ai), 1 inaccessible (arena.ai, HTTP 403), excerpts for the rest; P2 rules: run; **verdict OK**

## 5. Fit Against the Selection Criteria

Criteria from the request: 1) adds models in days, not months; 2) covers OpenAI, Anthropic, Gemini, xAI; 3) ideally covers Kimi, Qwen, GLM and other open models; 4) measures transcription fidelity (from the goal of `transcribe.md`).

- **FlowX GAUGE**: 1 fails (24 days idle, 5 releases missing); 2 meets; 3 fails (no Kimi, no GLM, Qwen local only); 4 partial (field recall, top 8 tied)
- **OpenOCR**: 1 partial (listing in days, scoring can lag weeks to months); 2 meets; 3 meets for Qwen, GLM and Kimi Latest, Kimi K3 unscored; 4 meets best, on 20 hard pages with wide intervals
- **Roboflow RF-OCRv2**: 1 meets (at most 10 days for GPT-6.2 and Gemini 4 Neon, `[PARTIAL]`); 2 partial (Grok not seen); 3 likely (open-weight list names GLM, Qwen, Kimi K3, scores not confirmed); 4 partial (transcription sub-score near ceiling, single run, no page-level task)
- **OCRBench v2**: 1 fails (quarterly by its own statement); 2 and 3 unknown (tables not readable); 4 fails
- **LMArena OCR**: 1 likely meets (continuous votes, listing delay unchecked); 2 and 3 likely (not read); 4 fails (preference, not fidelity)

Reading of the evidence, not a decision: no benchmark meets all four. OpenOCR leads on fidelity and open-model coverage; Roboflow leads on freshness and gives tokens, cost and speed per sample. Choosing one, or a defined pair, follows after the open items in section 7.

## 6. Corrections to Earlier Documents

- `[MDLOCRBMK-IN03]` Recommendation and `[MDLOCRBMK-IN07]` section 1 name FlowX GAUGE as the primary signal. Superseded; applied 2026-12-07 (IN03 recommends OpenOCR, IN07 section 1 marked superseded)
- `[MDLOCRBMK-IN03]` and `[MDLOCRBMK-IN07]` carry `[VERIFIED]` labels on statements that came from search excerpts. Relabel pending; IN03 to IN07 now carry a caveat line
- `[MDLOCRBMK-IN03]` OCRBench entry mixes two benchmarks: the 1,000-question OCRBench (v1) leaderboard of llmlearner.com and OCRBench v2 (10,000 question-answer pairs, 1,500 private images). The listed top scores (950, 927, ...) belong to the v1 leaderboard. Applied 2026-12-07 (entry split)
- `[MDLOCRBMK-IN03]` quotes "major model releases are run within days" as a cadence fact; section 2 does not support it for FlowX. Applied 2026-12-07 (IN02, IN03, IN07 corrected)
- `MODEL_INVENTORY.md` OCR notes and `transcribe.md` edits (model selection rule, `[OCR_DPI]`, image-part parameters) were proposed in `[MDLOCRBMK-IN07]` from FlowX and OpenOCR scores of `[MDLOCRBMK-IN06]` before this probe. A file search on 2026-12-07 found neither in the files: they were never applied. `MODEL_INVENTORY.md` now carries OCR data in the generated `OCR` column instead; the `transcribe.md` proposals remain undecided

## 7. Open Items

- Retry Roboflow `/evals` and `/evals/ocr` after the rate limit clears: sample count, image selection, Grok coverage, scores of Kimi K3, GLM, Qwen
- Read `arena.ai` OCR leaderboard and its methodology in an isolated browser context (HTTP 403 for the fetch tool): model coverage, votes per model, interval column
- Read OCRBench v2 leaderboard rows (likely images) for model coverage
- Run `/fact-check` on the FlowX claim "Each major model release is run within days"
- Repeat the SOCAS scoring for Roboflow and LMArena with full page text
- Done 2026-12-07: defined pair chosen (OpenOCR capability, FlowX latency); `[MDLOCRBMK-IN01]`, `[MDLOCRBMK-IN03]`, `[MDLOCRBMK-IN07]` updated; `MODEL_INVENTORY.md` gets the generated `OCR` column
- Open: decide on the `transcribe.md` proposals of `[MDLOCRBMK-IN07]` section 6
- Open: relabel the search-excerpt statements of IN03 to IN07 from `[VERIFIED]` to `[PARTIAL]`; each affected document carries a caveat line until then

## 8. Sources

- [MDLOCRBMK-SC-FLX-MTHD](https://research.flowx.ai/benchmarks/methodology) | FlowX GAUGE methodology, read
- [MDLOCRBMK-SC-FLX-CHANGELOG](https://research.flowx.ai/benchmarks/changelog) | FlowX GAUGE changelog, read
- [MDLOCRBMK-SC-FLX-MODELS](https://research.flowx.ai/benchmarks/models) | FlowX GAUGE all models, excerpt
- [MDLOCRBMK-SC-FLX-OCR](https://research.flowx.ai/benchmarks/ocr) | FlowX GAUGE Document OCR, excerpt
- [MDLOCRBMK-SC-OPN-MTHD](https://open-ocr.com/benchmark) | OpenOCR benchmark page, read
- [MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings) | OpenOCR rankings, read
- [MDLOCRBMK-SC-OPN-CRPS](https://open-ocr.com/benchmark/corpus) | OpenOCR corpus page, read
- [MDLOCRBMK-SC-OPN-CPRB](https://open-ocr.com/rankings/anthropic/claude-opus-5-5) | OpenOCR Claude Opus 5.5 evidence, read
- [MDLOCRBMK-SC-OPN-G6S](https://open-ocr.com/rankings/openai/gpt-6.2-sol) | OpenOCR GPT-6.2 Sol evidence, read
- [MDLOCRBMK-SC-OPN-G6L](https://open-ocr.com/rankings/openai/gpt-6-luna) | OpenOCR GPT-6 Luna evidence, read
- [MDLOCRBMK-SC-OPN-CHANGELOG](https://open-ocr.com/changelog) | OpenOCR changelog, excerpt
- [MDLOCRBMK-SC-OPN-GLMF](https://open-ocr.com/rankings/z-ai/glm-5.3-flash) | OpenOCR GLM 5.3 Flash evidence, excerpt
- [MDLOCRBMK-SC-OPN-KIMI3](https://open-ocr.com/rankings/moonshotai/kimi-k3) | OpenOCR Kimi K3 evidence, excerpt
- [MDLOCRBMK-SC-HFG-OLM](https://huggingface.co/datasets/allenai/olmOCR-bench) | AI2 olmOCR-bench dataset card, read
- [MDLOCRBMK-SC-RBF-MTHD](https://playground.roboflow.com/evals) | Roboflow Vision Evals, HTTP 429, excerpt
- [MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr) | Roboflow RF-OCRv2, HTTP 429, excerpt
- [MDLOCRBMK-SC-RBF-OPN](https://playground.roboflow.com/models/task/ocr) | Roboflow open-source OCR models, excerpt
- [MDLOCRBMK-SC-OCRB-V2](https://99franklin.github.io/ocrbench_v2/) | OCRBench v2 project page, read
- [MDLOCRBMK-SC-LMA-OCR](https://llmbenchmark.ai/benchmarks/lmarena-vision-ocr) | llmbenchmark.ai LMArena page, read
- [MDLOCRBMK-SC-ARN-OCR](https://arena.ai/leaderboard/chat/vision/ocr) | Arena OCR leaderboard, HTTP 403, excerpt
- [MDLOCRBMK-SC-ARN-FAQ](https://arena.ai/faq/) | Arena FAQ, excerpt
- [MDLOCRBMK-SC-ARN-CAT](https://arena.ai/blog/re-introducing-vision-arena-categories) | Arena vision categories blog, excerpt
- [MDLOCRBMK-SC-ARX-VARENA](https://arxiv.org/pdf/2412.08687) | VisionArena paper, excerpt
- [MDLOCRBMK-SC-ANT-FABLE](https://www.anthropic.com/claude-fable-and-mythos-5-2) | Claude Fable 5.2 release, 2026-11-09, excerpt
- [MDLOCRBMK-SC-OAI-GPT62](https://openai.com/index/introducing-gpt-6-2-astra-sol/) | GPT-6.2 Astra and Sol release, 2026-11-17, excerpt
- [MDLOCRBMK-SC-GOO-NEON](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/) | Gemini 4 Neon release, 2026-11-18, excerpt
- [MDLOCRBMK-SC-GOO-CARBON](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-carbon-now-available/) | Gemini 4 Carbon availability, 2026-11-10, excerpt
- [MDLOCRBMK-SC-CRM-GEM4](https://crewmark.ai/blog/gemini-4-models) | Gemini 4 release dates, secondary source (Hydrogen 2026-11-12), excerpt
- SOCAS rule files: `PromptSystemV4.7/skills/write-documents/SOCAS_RULES.md`, `SOCAS_WRITING_RULES.md`

## Document History

**[2026-12-07 16:30]**
- Added: decision line in the header
- Fixed: section 6 claim that inventory notes and `transcribe.md` edits exist; they were proposed only
- Changed: section 7 decision item closed, two open items added (transcribe.md proposals, relabeling)

**[2026-12-07 13:25]**
- Updated OpenOCR freshness, coverage and methodology with verified fetch results
- Added clean-corpus snapshot date, 196/178 model counts, awaiting-measurement list
- Corrected the header/footer absence-check concern: not supported by published methodology
- Added per-model evidence sources and measurement dates
- Removed completed open item about checking OpenOCR after 2026-11-14

**[2026-12-07 12:50]**
- Initial: methodology profiles, freshness and coverage probe, SOCAS scoring of five benchmarks, fit against selection criteria, corrections to IN03 and IN07, open items
