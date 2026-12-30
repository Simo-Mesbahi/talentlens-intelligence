# TalentLens Intelligence
**Luxembourg and Europe · Labour market research · December 2026 snapshot**

[Interactive dashboard](https://talentlens-intelligence.savsc-assistant.workers.dev/) · [Research note](https://talentlens-intelligence.savsc-assistant.workers.dev/report.html) · [Provenance](manifest.json)

Independent analysis by Mohammed El Mesbahi. No individual profiles, candidate scores, live tracking or hiring recommendations. The public site runs directly from exported aggregates on Cloudflare Workers Static Assets. **Streamlit is a separate local Python application**, not a hosted backend. English by default. [Français](https://talentlens-intelligence.savsc-assistant.workers.dev/?lang=fr) and [Deutsch](https://talentlens-intelligence.savsc-assistant.workers.dev/?lang=de) cover the dashboard and research note. Original occupation and skill labels, public data keys and technical names are retained. LB and NL are navigation and headline options, with English fallback. The language travels in the link and can be changed without clearing filters. Local Streamlit supports EN/FR/DE. Run python languages.py http://127.0.0.1:8796 against a running site for the locale checks.

## Research release 1.1
- [Skill explorer](https://talentlens-intelligence.savsc-assistant.workers.dev/#view-8) • 4,112 observed concepts, 20,560 directed MiniLM neighbours. Interpretable link to the EC concept. This is a precomputed graph, not a hosted LLM. Labels for 113 frequent skills include translations where available.
- [Forecast lab](https://talentlens-intelligence.savsc-assistant.workers.dev/#view-4) • 9 methods, 6 targets, 73 monthly origins each, including December forecast. 24 selection, 24 calibration, 24 test. All final fits ran without convergence warnings after training-window scaling for ETS/SARIMA. The procedure was improved after viewing the first retrospective study; this is not a fresh holdout. Vacancy MAE: **235.8** vs persistence **350.7**. Nominal 80% empirical coverage: **83.3%** (20/24). Coverage varies by series; health and social work reaches only 66.7%.
- [Earnings](https://talentlens-intelligence.savsc-assistant.workers.dev/#view-5) • Eurostat nama_10_fte, 2010–2025, current EUR, annual average full-time adjusted salary per employee. Five geographies, not interchangeable with national industry means. Source and hash in public/earnings.json.
- Initial dashboard loads only core and sector data. The neural graph loads only on demand. The application bundles no third-party runtime scripts.

### Replicate the extensions
After installing requirements and obtaining the pinned ADEM data, run:
~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python pay.py
python semantic.py
python forward.py
python tests.py
python test_app.py
~~~
semantic.py needs raw/skills.csv and aliases.json; no private endpoint. The released aliases are official ESCO English alternatives, one per sampled URI with an alternative; this is not a random sample of all concepts. Both public checkpoints are downloaded on demand and checked against SHA-256. CPU ONNX: [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [multilingual-e5-small quantized](https://huggingface.co/Xenova/multilingual-e5-small). Token limit 64, masked mean pooling, L2 normalization. E5 inputs have query/passage prefixes. FAISS IndexFlatIP for MiniLM neighbours, exhaustive normalized dot products for retrieval. Five methods on 104 English aliases against 4,112 English labels. Hybrid uses equal parts cosine and char TF-IDF. 2,000 query bootstrap draws per method, not paired significance tests. MiniLM hit 78/104, TF-IDF 57/104. Click a label to explore; similarity is not co-occurrence. Counts below ten suppressed.

forward.py uses released monthly observations, not private raw files. Selection MAE Dec 2020–Nov 2022; absolute residual calibration Dec 2022–Nov 2024 (20th order statistic); rolling test Dec 2024–Nov 2026. Fixed model definitions and random seeds in code. For SARIMA(1,0,0)(0,1,0)[12] the seasonal difference is reversed manually. MASE denominator uses pre-selection history. Pinball losses score both endpoints. Gain vs last observation with 4,000 four-month circular bootstrap draws. Forecast trace rows are time ordered from Dec 2020 to Dec 2026, columns in scores order. Only contemporaneously available lag directions, but revised data and exploratory sector selection remain limitations.

### Initial release (retained for replication)
The following six-model comparison, 113-concept lexical benchmark, sensitivity.json and validate.py describe the original control, **not** the expanded analysis. The new forecast panel uses forward.json rather than the historic data.json model key. ESCO response bytes may change even when URIs and labels do not. Refreshed manifest matches the latest local payloads; original manifest remains in Git history.

## Original findings
- November 2026: 5,961 open Emploi positions, 2,810 new positions and 20,433 available resident jobseekers. Monthly stocks are not flows.
- “Work in teams” gained 2.38 percentage points of ad share H1 2025 to H1 2026 even as tagged ads fell from 3,325 to 2,866. The changing denominator matters.
- Six one-step models × six targets × 24 test months. ETS won validation on all six but **not** test MAE on two. Vacancy stock MAE was 241 vs 351 for persistence. Do not extrapolate accuracy from one series.
- TF-IDF ranked English ESCO aliases slightly better than the hybrid on NDCG@5 (0.682 vs 0.677). Weak separation in sector clustering does not support a definitive sector taxonomy.

## Run the snapshot
Python 3.12, Linux (libgomp for LightGBM). Use an isolated environment. Requirements pin direct dependencies only.
~~~sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python tests.py
python test_app.py
streamlit run streamlit_app.py
# OR static server
python -m http.server 8796 --directory public --bind 127.0.0.1
~~~
For UI tests: install Playwright and Chromium, then run bash check.sh (set CHROME to the executable if needed). Browser checks exercise all 11 views, lookup, occupation, forecast, pay and download on 390 and 1400 pixel screens. CI checks the snapshot using the standard library and JS syntax. No timed refresh or unattended paid resources.

## Rebuild research locally
Run in a new directory from a clean checkout. Expect more than 500 MB of downloads, additional disk for DuckDB and several minutes of CPU work. No service keys.
~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python ingest.py
python runmodels.py
python export.py
python tests.py
python test_app.py
~~~
Raw is bronze, cleaned Parquet and occupation/skill facts are silver, DuckDB marts and public aggregate JSON are gold. Only aggregates belong in public. Downloaded files never belong in Git. ingest.py --refresh keeps older raw payloads by hash. Each input set creates a local warehouse/<digest> with a manifest; compare hashes with manifest.json before making snapshot claims. Eurostat, STATEC and ESCO live responses may change. ESCO uses the first 120 skills by raw frequency with successful URI-checked responses only (113 for this snapshot). Missing endpoints are not filled. Keep the original cache to reproduce the exact ESCO coverage. Refresh ESCO separately with python esco.py before ingestion. The static report and snapshot assertions are deliberately date-specific: review and update manually on a new vintage. Never publish warehouse or raw, including vacancy IDs.

## Sources and interpretation
- [ADEM](https://data.public.lu/fr/datasets/chiffres-cles-de-ladem/) CC0. Emploi only, June 2006–Nov 2026; neither Interim nor Mesure. Aggregate available resident jobseekers by month, map 28/29 February to common month end. Compare stock and inflow with sector breakdowns Jan 2014–Nov 2026: zero mismatch months. Skill extract Jan 2022–Jun 2026 is a **different population**. 1,355,544 records / 137,063 vacancy IDs. Exclude 15,822 null skill rows and 48,986 exact duplicate projections; keep missing-skill vacancies in share denominators. ROME occupations: ≥50 ads; top ten labels with ≥10 ads each. Pair mining: exact frequent pairs across top 100 skills, ≥300 co-occurrences, lift >1.4; Louvain weighted by lift, seed 4. Not a NACE-to-occupation crosswalk.
- [STATEC DF_C1202](https://data.public.lu/fr/datasets/population-et-emploi-marche-du-travail-salaires/) CC0 catalogue, LUSTAT SDMX. 2005–2025 gross full-time annual mean EUR by economic activity and sex. Overlapping aggregates. No median, personal salary, adjusted pay-gap or real purchasing power inference.
- [Eurostat une_rt_m](https://ec.europa.eu/eurostat/databrowser/view/une_rt_m/default/table?lang=en) Jan 2015–Oct 2026, updated Dec 22. Total ages and sex, SA, PC_ACT. Extracted and transformed; [reuse policy](https://ec.europa.eu/eurostat/about-us/policies/copyright). The EU aggregate is not an average of the four countries. Only reported values are charted. Flags available from original JSON.
- [European Commission ESCO](https://esco.ec.europa.eu/en/use-esco) preferred labels and concept IDs, retrieved Dec 30 via public API, adapted for search; EU reuse decision 2011/833/EU. EN, FR, DE, NL where available. Observed ADEM links are not official occupation mappings. No claim to full ESCO coverage. [Cedefop Skills-OVATE](https://www.cedefop.europa.eu/en/tools/skills-online-vacancies) was reviewed but not merged: separate online ad coverage and no validated reusable extract in this build. No synthetic substitutions.
- Only the clearly labelled **Synthetic Product Analytics Lab** simulates events: 2,400 users, six cohorts, randomized A/B activation probabilities .56/.60, paid probability .25 conditional on activation, geometric attrition .13 and €10 per active week capped at eight weeks. Two-sided pooled z test. Not observed sales or CLV.

## Scientific design and limitations
See [research.py](research.py) for full parameters. Monthly expanding windows end strictly before each target. Validation origins predict Dec 2022–Nov 2024, test Dec 2024–Nov 2026. Fixed ranking criterion validation MAE. Last, lag-12, trailing 3, additive Holt-Winters (period 12), ARIMA(1,1,1), LightGBM (12 lags, 50 rounds, 7 leaves, seed 81). Final December forecast uses data through November. MASE scale uses pre-validation seasonal differences; forecast band uses validation absolute errors, clipped at zero. Selection and interval calibration share validation data. No guaranteed coverage or independent prospective validation. No skills forecasts due to short coverage. Sector forecast targets selected by full-period volume; absent sector months treated as zero, exploratory only.

Annual percentage changes share overlapping periods: OLS HAC(12), 95% asymptotic confidence intervals, median regression and exclusion of 2020. Breaks are three fixed binary splits, not confirmed structural change. Cluster input: log1p monthly new positions standardised separately by sector, volume >500, PCA retaining 90% variance, four-group K-means/Ward/diagonal GMM, HDBSCAN min size 3 if valid. ARI uses 20 random 85% subsets conditional on the same PCA. Not population inference.

ESCO evaluation uses one non-identical English alias per available skill (104 queries), one relevant URI, char 3–5 TF-IDF, BM25 and equal-weight sum with normalised BM25. Ties use URI order; scores ≤0 do not earn credit. The box searches labels and surfaces precomputed neural neighbours. No independent user judgements, validated hierarchical forecasts, full multilingual UI or public Python hosting. These remain extensions, not results.

## Release
Run tests before release. Deploy only public/ with the supplied wrangler.jsonc and a free Workers Static Assets project named talentlens-intelligence. Inspect diff, content, source licences, quotas and CSP first. Manual release gate; no deployment tokens in the repo. No database subscription required.

### Release integrity and first forward observation
Run python release_check.py after installing dependencies. release-lock.json freezes all public files and headers. Do not overwrite the historical release when refreshing. The new snapshot contains a **December 2026 nowcast**, made near the end of the reference month, before the official release, not a start-of-month prospective forecast. After ADEM publishes the next long series, pass a local copy of the new offres-series.csv to python prospective.py. Preserve the source hash, first reported actuals and revisions. The scorer checks the prior release and refuses missing or ambiguous months. One observation is not a calibration study. Never replace the frozen November baseline with a later revision.
