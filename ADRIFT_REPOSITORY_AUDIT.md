# ADRIFT repository audit

15 December 2026 · [Mani2815/adrift](https://github.com/Mani2815/adrift) · `main`

**Research synchronization verified through `a02ad44`.** GitHub reported the same full commit ID after a fast-forward push. This report adds one file to that snapshot. Its own commit is available in [report history](https://github.com/Mani2815/adrift/commits/main/ADRIFT_REPOSITORY_AUDIT.md). Coverage is limited to readable local material.

## Scope and accounting

The initial fetch found only `main`, with 504 tracked paths across five commits ending at `5c429f9`. The local branch had two additional documentation commits, one unstaged Protocol B change, no staged edits and no ordinary untracked files. The verified origin was the HTTPS URL above. A separate clone preserved the original working tree.

Discovery covered Desktop, Documents, Downloads, research projects, conference and build folders, accessible hidden workspaces, editor history, backups, shared user storage and local software roots. Filename and content checks included ADRIFT, ICDDS, paper 1332, drift detection, recovery, PPO, CICIDS-2017, SHAP, protocols A and B, Wilcoxon and camera-ready variants. The search considered 46,889 candidate files including 129 PDFs and 212 ZIP or Office containers. Text inspection was bounded to the first 2 MB per ordinary file and 1.5 MB of selected archive members under 15 MB. PDF text extraction and archive inspection did not cover image-only text, nested or locked archives. No project-specific notebook or slide deck was identified.

| Project inventory before synchronization | Count |
|---|---:|
| Research workspace files and selected external artifacts hashed in full | 1,122 |
| Distinct SHA-256 values | 760 |
| Paths matching existing GitHub content | 519 |
| Distinct content matches | 283 |
| Distinct local content absent from the original branch tip | 477 |
| Source files incorporated, including 41 byte-identical imports and 57 adapted files | 98 |
| Additional local copies of missing content excluded | 126 |
| Unique exclusions | 379 |

The 379 comprise 256 build, draft or diagnostic artifacts, 47 editorial or superseded reviews, 52 other drafts, references, templates or private items, 11 dataset files, 10 intermediate checkpoints and three database contents. Counts use content identity, so repeated database files collapse. The private path-level inventory stays outside Git. It excludes dependency trees, caches, credential files, third-party paper collections and unrelated keyword hits.

## What changed

The [research diff](https://github.com/Mani2815/adrift/compare/5c429f9...a02ad44) lists every path. Including this report, 103 paths were added and nine updated, with no deletions. No previously tracked experimental result was modified.

- Restored 50 technical reports, including phase 1–3 validation, [historical analyses](docs/history/) and threshold, latency and experiment provenance. Older reports reflect their original workspace layouts.
- Added [five plotting scripts](evaluation/figure_scripts/), [eight legacy analysis scripts](evaluation/legacy_analysis/), five publication figure files, 11 distinct draft figures, an earlier MTTR configuration and 13 compressed telemetry files. Three logs had private directory prefixes removed. CSV observations were preserved.
- Added the [accepted author manuscript, source and bibliography](paper/) with author authorization. Removed email addresses, added the IEEE notice and linked the shared SHAP asset. Excluded PDF eXpress files, submission receipts, signed forms, superseded versions and third-party templates. A publication DOI and Xplore landing page remain unverified. Update the citation when available under the [IEEE posting policy](https://conferences.ieeeauthorcenter.ieee.org/author-ethics/guidelines-and-policies/post-publication-policies/).
- Updated the README, reproduction instructions, dependencies, ignore rules, Protocol B runner, regression tests and release records. Added independent [research hashes](docs/RESEARCH_SHA256SUMS) and [dataset hashes](docs/DATASET_SHA256SUMS).
- Excluded environment files, service state, caches, intermediate checkpoints and raw or processed dataset copies without confirmed redistribution rights. Reviewed the ignored telemetry separately. Scanned outgoing content including decompressed logs and extracted PDF text for credentials, private keys, tokens, addresses and private paths. A numeric PDF match was a Kafka version. No unresolved credential match remained. The largest changed file was 3,042,249 bytes, below [GitHub limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

## Validation and remaining uncertainty

- The original clean snapshot failed two checks requiring external reports and a manuscript. The revised suite passed 47 tests with 14 dependency warnings and four skips. Three live Docker tests lacked an available consumer. The optional historical manuscript test passed separately against the private source. No live restart was verified.
- The [paired regression](tests/test_archived_crn.py) verified 140 valid 250-event trials, 70 matched streams and 58 ties. Rule success averaged 96.11% and PPO 97.11%. The two-sided Wilcoxon result was W = 28 and p = 0.3845. The difference was not statistically significant.
- The later author source and conference PDF both score injected faults with no trigger as failures. The local runner now matches this 0% rule. The [earlier release manifest](docs/CAMERA_READY_RELEASE_MANIFEST.json) records 100%. All 140 archived rows had triggers, so no archived value changed.
- Eleven of 14 repository hashes in that historical manifest matched. The raw trials, overall summary and Wilcoxon CSV for run `20261012T230042Z` differed even after line-ending checks. The local and original GitHub CSVs agreed. The two older manuscript hashes also differed from later files. The reason remains unresolved. The 30 observed repository checksums all verified. These checks establish current file identity, without authenticating the historical release.
- All 13 recovered Python scripts ran after path and compatibility fixes. The isolated legacy MTTR rerun completed 140 trials after a headless retry. Its validation output was kept separate. The SHAP cross-seed and sensitivity PNGs reproduced byte-for-byte. Three other historical plot outputs differed, including a temporal plot now driven by the archived CSV. No historical figures were overwritten.
- TeX compiled to six pages with 20 bibliography entries, spacing warnings and no unresolved citations. Extracted text from the original source build matched the author PDF. The public PDF was checked for the rights notice and removal of contact addresses.
- Some protected system and cloud folders, including OneDrive, were inaccessible. The walker recorded 550 directory errors and 41 file exceptions, including encrypted archives and Office lock files. No further clearly permitted research artifact was identified in the classified inventory. Files outside that coverage may remain local.

## Commit trail

- [`4c3c62f`](https://github.com/Mani2815/adrift/commit/4c3c62f21f14e2f7804a69b5bf03bfeada1a9503) docs: record final two corrections and updated checksums in release audit
- [`8a5b45b`](https://github.com/Mani2815/adrift/commit/8a5b45b865f4cdc160e1818a205f43f6a0940d00) docs: synchronize release manifest with final checksums and targeted corrections
- [`1858ae3`](https://github.com/Mani2815/adrift/commit/1858ae39338cd8043abb623a3c43af1735361024) Align Protocol B zero-trigger scoring with the later author revision and verify paired results
- [`0d7a3f7`](https://github.com/Mani2815/adrift/commit/0d7a3f7ea18e9953448663e5a724381aebedecab) Recover phase reports and technical provenance, verify archived checksums and optional manuscript
- [`e7ace8f`](https://github.com/Mani2815/adrift/commit/e7ace8f7579b73cb55a01ffbd0dac9fa05389824) Archive historical telemetry and figures with portable plotting and isolated MTTR analysis
- [`a02ad44`](https://github.com/Mani2815/adrift/commit/a02ad44a49432343dacc316fd746dfb758dd12fe) Publish the accepted author manuscript and bibliography with dataset fingerprints and reproduction guide
