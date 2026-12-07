# INFO: OpenOCR Leaderboard Metrics, Speed and Cost Normalization

**Doc ID**: MDLOCRBMK-IN09
**Goal**: Capture every OpenOCR leaderboard metric in one compact notation and define how OpenOCR measures speed and cost, so values can be normalized
**Timeline**: Created 2026-12-07, Updated 2 times (2026-12-07 - 2026-12-07)
**Depends on**: `_INFO_MDLOCRBMK-03_BenchmarkLandscape.md [MDLOCRBMK-IN03]`, `_INFO_MDLOCRBMK-06_ModelScores.md [MDLOCRBMK-IN06]`, `_INFO_MDLOCRBMK-08_MethodologyFreshnessSocas.md [MDLOCRBMK-IN08]`
**Used by**: `../_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01]` Section 5.9 (final OCR design: registry `ocr` object, inventory `OCR` column)

## Summary

- **Speed definition**: "average end-to-end time per page through OpenOCR, including network overhead" [VERIFIED] ([MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings)). Wall-clock latency of one request, not throughput.
- **Speed corpus**: the hard-only models have "no reported clean score or clean-run latency" [VERIFIED]. So speed comes from the 11-image clean run, not from the 20 hard pages [PARTIAL: inferred from that sentence]. Local engines and models without a clean run show `-`
- **Not disclosed**: repetitions, concurrency, warm or cold start, reasoning effort, mean or median, client region [VERIFIED gap]
- **Speed cannot be converted across routes**: GPT-6 Luna latency ranges 2.1 s to 26.3 s per page across three benchmarks (section 4)
- **Cost definition**: page-billed engines have a fixed price per page. Token-billed models carry an estimate for a "standard page" of about 1,800 characters (about 600 output tokens) [VERIFIED] ([MDLOCRBMK-SC-OPN-DENSE](https://open-ocr.com/why-dense-pages-cost-more))
- **Cost spread on real pages**: one model's price varied 6.5 times between its sparsest 10% and densest 1% of pages [VERIFIED]
- **Notation** (user-defined, first draft): `ScNN.N` scans, `MaNN.N` math, `TaNN.N` tables, `CoNN.N` columns, `SpNN.Ns` seconds per 100 pages, `$NN.N` dollars per 100 pages
- **Two further leaderboard columns** exist: `Blank page` and `Basics`. Proposed codes `BlNN`, `BaNN` (section 1)
- **Final display** (inventory `OCR` column, LLMCAPCLS-IN01 Section 5.9.5): scores and seconds as rounded integers, cost with two decimals, order `Sc Ma Ta Co Bl Ba Sp $ Fx`, e.g. `Sc62 Ma0 Ta80 Co81 Bl100 Ba99 Sp480s $1.43* Fx260s`; `<$0.01` below $0.005

## 1. Captured Leaderboard Rows

Source: leaderboard screenshot supplied by the user, 2026-12-07, rows 1 to 6 [VERIFIED: image read]. The leaderboard shows category values as integers; evidence pages show decimals (e.g. 61.5). `.0` below means "rounded by the leaderboard".

```text
Rank Model                      Quality     Compact notation
---- -------------------------- ----------- -------------------------------------------------------------
1    Mistral OCR 4.1            84.0 ±6.3   Sc69.0 Ma80.0 Ta92.0 Co95.0 Sp120.0s  $0.4   Bl100 Ba95
2    LightOnOCR-3 1B (local)    83.6 ±6.6   Sc65.0 Ma74.0 Ta100.0 Co95.0 Sp-       $0.3   Bl100 Ba-
3    PaddleOCR-VL 1.6 (local)   79.5 ±7.1   Sc65.0 Ma70.0 Ta88.0 Co95.0 Sp-        $1.0   Bl100 Ba-
4    Datalab Convert (accurate) 78.2 ±7.1   Sc58.0 Ma72.0 Ta92.0 Co90.0 Sp2590.0s  $1.0   Bl100 Ba96
5    Qwen3.7 Flash              70.2 ±7.5   Sc73.0 Ma72.0 Ta40.0 Co95.0 Sp1520.0s  $0.02* Bl100 Ba97
6    Ministral 8B 2512          69.7 ±7.7   Sc62.0 Ma67.0 Ta84.0 Co67.0 Sp230.0s   $0.01* Bl100 Ba96
```

- `Sp` = leaderboard seconds per page times 100. Examples: 1.2 s gives 120.0 s; 25.9 s gives 2590.0 s; 15.2 s gives 1520.0 s; 2.3 s gives 230.0 s
- `$` = price per page times 100. Examples: $0.004 gives $0.4; $0.01 gives $1.0; $0.000161 gives $0.0161; $0.000142 gives $0.0142
- `*` = token-billed estimate. Ministral 8B is marked "benchmark reference"
- **Format limit**: `$NN.N` cannot show $0.0161 or $0.0142. Both would print as `$0.0`. Resolved: the registry stores the exact per-page price; the inventory shows two decimals (`$0.02`) and `<$0.01` below $0.005
- `Basics` is not defined on the pages read. The benchmark page says the basic check "only asks whether a model returned text" and "does not add to its quality score" [VERIFIED]. `Ba` is therefore probably the pass rate of that check [ASSUMED]
- **Rows 1 to 6 match** the values in `[MDLOCRBMK-IN06]` (Quality, Sc, Ma, Ta, Co). The fetch tool returns model names but no table numbers, so other rows can only come from screenshots or evidence pages

## 2. How OpenOCR Measures Speed

- **Stated definition**: "Speed is average end-to-end time per page through OpenOCR, including network overhead." [VERIFIED] ([MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings))
- **Per-document latency** is shown on evidence pages, measured 2026-09-23: Claude Opus 5.5, Grocery Receipt 5.8 s; GPT-6 Luna, Grocery Receipt 9.8 s [VERIFIED] ([MDLOCRBMK-SC-OPN-CPRB](https://open-ocr.com/rankings/anthropic/claude-opus-5.5), [MDLOCRBMK-SC-OPN-G6L](https://open-ocr.com/rankings/openai/gpt-6-luna))
- **Corpus**: clean-run latency of the 11 images (receipts, handwriting, invoices, tables, dense text, one screenshot) [PARTIAL: inferred]
- **Route**: "provider shown is where that result was measured" (via Mistral, via OpenRouter, via Datalab, local) [VERIFIED]
- **Not disclosed**: runs per page, parallel requests, warm or cold, reasoning effort, mean or median, time-outs and truncated outputs, client location [VERIFIED gap]
- **Consequence**: `Sp` is a latency of one provider route on easy pages. It says nothing about our route, our effort level or complex pages

## 3. How OpenOCR Measures Cost

- **Page-billed engine**: fixed price per page, independent of text density; pages per dollar is the reciprocal [VERIFIED] ([MDLOCRBMK-SC-OPN-WCP](https://open-ocr.com/what-is-a-page))
- **Token-billed model** (marked `*`): standard page of about 1,800 characters including spaces; measured input tokens per model, typical reasoning tokens added, 600 output tokens priced at current rates [VERIFIED] ([MDLOCRBMK-SC-OPN-DENSE](https://open-ocr.com/why-dense-pages-cost-more))
- **Real spread** for Gemini 3.1 Flash Lite over 62,102 pages: $0.00048 (sparsest 10%), $0.00091 (median), $0.00162 (densest 10%), $0.0031 (densest 1%) [VERIFIED]
- **Reasoning models**: o4-mini median page about $0.026, with 2,272 of 3,447 output tokens hidden reasoning [VERIFIED]
- **Admission rule**: models with a reference cost above $0.10 per page are not benchmarked [VERIFIED]

## 4. Normalization Rules (proposed)

Cross-benchmark latency of one model shows why speed cannot be converted:

```text
Model        Benchmark / setting                 Latency per page
-----------  ----------------------------------  ----------------
GPT-6 Luna   OpenOCR, Grocery Receipt            9.8 s
GPT-6 Luna   FlowX, minimum thinking             2.1 s [VERIFIED, IN06]
GPT-6 Luna   Roboflow, low effort                9.31 s [PARTIAL, IN06]
GPT-6 Luna   Roboflow, high effort               26.3 s [PARTIAL, IN06]
```

- **N1** `Sp` = 100 times seconds per page. Label it "sequential-equivalent latency". Parallel requests make real throughput higher
- **N2** Store the route (`via Mistral`, `via OpenRouter`) and scope ("clean-11 mean") with every `Sp` value
- **N3** Compare `Sp` only inside OpenOCR. Cross-benchmark conversion is not defensible (12.5 times spread for one model)
- **N4** Reasoning effort is unknown for OpenOCR rows. Do not scale `Sp` by effort
- **N5** Optional own calibration: time 3 one-page requests per current model on our route and effort. Cost is cents per model. It measures latency only, not quality [ASSUMED: not tested]
- **N6** `$` = 100 times per-page price. For token-billed models keep the `*` and note that dense pages cost 2 to 6 times more

## 4a. Reliability of Speed Data by Source

```text
Source               Speed definition disclosed   Repeats / load            Effort controlled   OCR images
-------------------  ---------------------------  ------------------------  ------------------  ----------
Artificial Analysis  yes (4 metrics)              every 6 h, concurrent,    reasoning tokens    not stated
                                                  median per run, 5-day     counted in speed    (text prompts)
                                                  average of run medians
FlowX GAUGE          yes (API round trip incl.    OCR: each page runs once  thinking off or     yes (100 pages)
                     network and queue)                                     minimum, reported
Roboflow RF-OCRv2    partly (wall-clock/sample)   one run per configuration low and high       yes
                                                                            reported separately
OpenOCR              one sentence only            not stated                not stated          yes (clean 11)
OCRBench v2, LMArena none                         -                         -                   -
```

- **Artificial Analysis**: output speed = output tokens including reasoning per second over the full request; also time to first answer token and end-to-end time. Benchmark runs every 6 hours under concurrent load from Google Cloud us-central1; a failed request counts as speed 0 [VERIFIED] ([MDLOCRBMK-SC-AA-PERF](https://artificialanalysis.ai/methodology/performance-benchmarking)). Workloads are text prompts; image input is not mentioned [VERIFIED gap]. Model coverage of our current registry models was not checked
- **FlowX**: "API latency is the request round trip, including network and queue"; Document OCR: "Each page runs once"; general models thinking off, six models at lowest level; identical prompts and output budgets; 80 of 100 pages reuse runs from set v5 [VERIFIED] ([MDLOCRBMK-SC-FLX-MTHD](https://research.flowx.ai/benchmarks/methodology)). No percentile, no concurrency statement
- **Roboflow**: wall-clock per sample, low and high effort separate, one run per configuration [PARTIAL: excerpts; page returned HTTP 429 again on 2026-12-07]
- **Estimate for OCR page time** from two sources [ASSUMED: not tested]: page time = time to first token + output tokens / output speed. Output tokens per page come from the cost basis (about 600 for a standard page); speed from Artificial Analysis

## 5. SOCAS Screen (light pass)

`SOCAS_RULES.md` was not loaded for this document; the screen below is a manual pass.

- **LOW** Vague Word Where a Measure Belongs (SOCAS-WR-10): "average end-to-end time per page". No mean or median, no run count, no concurrency
- **LOW** Undisclosed Commercial Interest (SOCAS-WR-05): OpenOCR sells access to the engines it ranks (Pricing, Playground); the speed and cost text does not say so

## 6. Exclusions

- Roboflow and FlowX latency figures are used only as cross-checks in section 4
- No timing calls were made; every value is read from OpenOCR pages or the user's screenshot
- No `Sp` or `$` values for models outside rows 1 to 6 are claimed

## 7. Open Items

- Confirm that leaderboard `Sp` equals the mean of the clean-run latencies (compare one evidence page against its row)
- Done 2026-12-07: map OpenOCR and FlowX model names to registry `model_id` values. `match-ocr-benchmarks.py` matches by exact ID or token set with vendor stripping and a numeric guard, no name map (LLMCAPCLS-IN01 Section 5.9.3)
- Done 2026-12-07: CSV location and workflow. Dated CSVs and `[DATE]_OCR-Match.json` go into the run folder; the fetch runs in every model inventory update (`_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` Prompt 4, merge in Prompt 7)

## 8. Data Acquisition Test (2026-12-07)

Goal: download both sources with curl, no optimization, parse to CSV. Script: `_poc/fetch_ocr_sources.py` (Python standard library plus `curl.exe`); output `_poc/output/[YYYY-MM-DD]/*.csv`; raw files `_download_gitignore/[YYYY-MM-DD]/`. Two consecutive runs produced identical row counts [TESTED].

```text
Source    URL                                          Format  Size      Rows   Content
--------  -------------------------------------------  ------  --------  -----  --------------------------------------------
OpenOCR   https://open-ocr.com/rankings                HTML    986 KB    178    Rank, Quality, Sc, Ma, Ta, Co, Speed, Price, Bl, Ba
OpenOCR   https://api.open-ocr.com/v1/engines          JSON    210 KB    217    price, benchmark{hard_score, easy_score, ci, measured_at}
OpenOCR   https://api.open-ocr.com/v1/models           JSON    91 KB     189    same data grouped per canonical model
FlowX     https://research.flowx.ai/benchmarks/models  HTML    278 KB    190    all tasks; task ocr.document: score, latency, cost
```

- **OpenOCR JSON API**: public, no key needed (`GET /v1/engines`, `GET /v1/models`) [TESTED]. Carries `hard_score`, `easy_score` (clean 11), `ci` and exact `measured_at`, but not the four category scores, speed or blank-page values. Those exist only in the HTML table [TESTED]
- **OpenOCR other machine-readable data**: `/llms.txt` lists `/api/engines-list`, `/api/providers-list` and per-engine `/api/engines/:id/latency-history` and `uptime-history` [VERIFIED: file read]. History endpoints were not downloaded [ASSUMED: they hold time series of latency]
- **OpenOCR robots.txt**: `Allow: /` for the pages fetched [VERIFIED]
- **OpenOCR HTML**: server-rendered table (195 `<tr>`), no embedded JSON, no CSV export (`/rankings.csv` returns 404) [TESTED]
- **FlowX**: server-rendered HTML tables (240 `<tr>`), no JSON, no CSV; no public repository holds GAUGE data (GitHub search for the benchmark returned 0 results; org `flowx-ai` has 17 repositories, none a benchmark). The GAUGE harness is announced "once the benchmark has launched" [TESTED, VERIFIED]
- **FlowX units**: latency appears as `2.6 s` and `329 ms`; the parser converts both to seconds [TESTED]
- **Parser limits**: OpenOCR model cell carries annotations (`Fails easy pages`) that end up in `route`; two rows (`Anthropic Claude Haiku Latest`) have no vendor; both are kept as shown [TESTED]
- **Value checks**: rows 1 to 6 match the screenshot of section 1 [TESTED]. Claude Opus 5.5 now reads Sc62 Ma0 Ta80 Co81 Sp480s, estimated `$1.43` per 100 pages (page cost `$0.0143`, token estimate); the figure `$0.0182` in earlier session notes belongs to Gemini 4 Argon
- **Cross-source speed, current models** (seconds per page): GPT-6 Luna OpenOCR 7.9 / FlowX 2.1; Claude Opus 5.5 OpenOCR 4.8 / FlowX 2.6 (minimum thinking); Gemini 4 Argon OpenOCR 3.5 / FlowX 7.5 (minimum thinking). Direction differs per model, which confirms N3 [TESTED]
- **Blank page and Basics matter**: OpenOCR marks `Qwen3.6 Flash` with `Fails easy pages` and values Bl33, Ba51 while its quality is 39.0 [TESTED]

## Sources

- [MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings) | OpenOCR rankings and methodology, read
- [MDLOCRBMK-SC-OPN-MTHD](https://open-ocr.com/benchmark) | OpenOCR benchmark page, read
- [MDLOCRBMK-SC-OPN-WCP](https://open-ocr.com/what-is-a-page) | What counts as a page, read
- [MDLOCRBMK-SC-OPN-DENSE](https://open-ocr.com/why-dense-pages-cost-more) | Why a dense page can cost more, read
- [MDLOCRBMK-SC-OPN-HALL](https://open-ocr.com/hallucinationbench) | HallucinationBench, listed only (chunks not read)
- [MDLOCRBMK-SC-AA-PERF](https://artificialanalysis.ai/methodology/performance-benchmarking) | Artificial Analysis performance methodology, read
- [MDLOCRBMK-SC-OPN-API](https://api.open-ocr.com/v1/engines) | OpenOCR engines JSON, downloaded
- [MDLOCRBMK-SC-OPN-LLMS](https://open-ocr.com/llms.txt) | OpenOCR machine-readable index, read
- [MDLOCRBMK-SC-FLX-MODELS](https://research.flowx.ai/benchmarks/models) | FlowX GAUGE all models, downloaded
- [MDLOCRBMK-SC-GH-FLOWX](https://api.github.com/orgs/flowx-ai/repos) | FlowX GitHub organization repositories, checked
- [MDLOCRBMK-SC-FLX-MTHD](https://research.flowx.ai/benchmarks/methodology) | FlowX GAUGE methodology, re-read sections 06 to 09, A5, A6
- [MDLOCRBMK-SC-OPN-CPRB](https://open-ocr.com/rankings/anthropic/claude-opus-5.5) | Claude Opus 5.5 evidence, read
- [MDLOCRBMK-SC-OPN-G6L](https://open-ocr.com/rankings/openai/gpt-6-luna) | GPT-6 Luna evidence, read
- User screenshot of the OpenOCR leaderboard, 2026-12-07, rows 1 to 6

## Document History

**[2026-12-07 16:30]**
- Added: final display format in Summary, Used by reference to LLMCAPCLS-IN01 Section 5.9
- Changed: format-limit bullet marked resolved; two open items closed (name mapping, CSV location and workflow)

**[2026-12-07 14:00]**
- Added: section 8 data acquisition test (curl download of OpenOCR and FlowX GAUGE, CSV parsing, findings)
- Changed: open items

**[2026-12-07 13:55]**
- Initial: leaderboard rows 1 to 6 in compact notation, speed and cost definitions, normalization rules, light SOCAS screen
