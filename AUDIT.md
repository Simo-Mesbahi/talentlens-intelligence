# TalentLens · Release review | 30 December 2026

Scope: snapshot release, not a production forecasting service. Internal engineering judgement on a 10-point scale, not an external certification or hiring assessment. The 9.8 target has **not** been reached.

| Dimension | Score | Evidence and next gate |
|---|---:|---|
| Authenticity | 9 | Hashed inputs, cross-checks from raw extracts. Complete and version ESCO, investigate Cedefop rights. |
| Statistical depth | 8 | STL, HAC, median regression, change points. Add panel analysis and multiple-testing safeguards. |
| Forecast validation | 8 | 6 methods, 6 targets, 24 held-out origins. Require new vintages, broader families and separate calibration before operational use. |
| Scientific quality | 8 | Baselines, interval coverage and sensitivity. Incorporate publication lags and independently labelled semantic tests. |
| User experience | 8 | 11 views on desktop and mobile, CSV exports. Improve screen reader navigation, localization and interactive graphs. |
| Performance | 8 | Under 700 KiB of public files before compression. Benchmark time to interaction under throttling and high concurrency. |
| Security | 8 | Static, no account or secret, aggregate exports, response headers. No penetration test or external review. |
| Industrialisation | 7 | Pinned direct dependencies, explicit release gate, CI definition, no live scheduler or hosted Streamlit service. |
| Reproducibility | 8 | Content-addressed warehouse, manifest and code. Refreshing APIs may return new data; archive permitted input vintages and lock transitive dependencies. |
| Documentation | 8 | Research note, methods, limitations and reproduction commands. Add multilingual user guide and change log. |

## Checks actually run
- Local standard-library tests: 9 passed. Streamlit AppTest: all 11 views mounted without exceptions. Headless Chromium: 390 and 1400 px, navigation, selectors, ESCO lookup, CSV download. No physical-device certification.
- Remote public site: 10/10 assets fetched over verified HTTPS with identical bytes. Headers checked. Headless browser remote smoke passed at both widths with the environment proxy and browser certificate exception; separate curl checks did not disable TLS verification.
- Independent pandas audit: validate.py verifies hashes, 246 monthly totals, 210 sector/year salary triples using nearest euro (half up), 1,283 skill counts for each of two half-years, baseline alignment, interval coverage. These are independent implementations on the same source data, not independent data vintages.
- CI workflow supplied. Local results are not evidence of GitHub-hosted execution.

## Forecast sensitivity
Run python validate.py from the release checkout with the matching raw/ cache. See sensitivity.json. Mean paired gain = absolute last-value error minus absolute validation-selected model error. Approximate 95% intervals use 4,000 circular block resamples (six blocks of four months), fixed winner, no refit. Only 24 consecutive test months: the result depends on block length and is descriptive. Pinball at 0.1 and 0.9 scores empirical interval endpoints using rounded stored forecasts, not separately trained quantile models. For vacancy stock the estimated gain is 109.55 positions (29.29 to 199.23). For health and social work, the interval crosses zero. Do not promise forward superiority.
