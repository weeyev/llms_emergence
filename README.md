# LLM Emergence Literature Audit

This repository contains the source corpus, tiered paper audits, and static dashboard for the LLM emergence literature review.

Shared dashboard:

https://weeyev.github.io/llms_emergence/

Open `index.html` for the manuscript overview and LEGO attention figure, `explore.html` to trace the 72 studies from research families to exact route combinations and claim outcomes, or `papers.html` for the searchable catalogue. All three work directly from disk and under a GitHub Pages project path. The archived vetting dashboard is available at `EMERGENCE_AUDIT_DASHBOARD.html`.

The companion uses the final 72-paper ledger in `drafts/appendix_v2/included_72_metadata.tsv`. Each of the 360 criterion decisions is checked against `full_sweep/family_criteria_analysis/paper_evidence.tsv`. The public extract in `catalogue/criterion-evidence.tsv` records the final resolution, controls and source link. PDF page links come from audited line spans in archived text whose hash matches the reviewed version.

Run `python3 catalogue/build.py` to regenerate the three HTML pages, including the five-route evidence matrix. To refresh the evidence extract from the original adjudication, use `python3 catalogue/build.py --reconciliation /path/to/criterion_reconciliation.csv`. The site serves static HTML, local fonts, CSS and vanilla JavaScript. The typography and masthead draw on [Seewoo Lee’s EPFL Packathon](https://seewoo5.github.io/EPFL-Packathon-2026/).

Core report files:

- `FINAL_REPORT.md`
- `FINAL_PAPER_LEVELS.md`
- `LEVEL1_SURPRISE_AUDIT.md`
- `GUTH_MENARD_CRITERIA_AUDIT.md`
- `RAINBOW_JMLR_CRITERIA_AUDIT.md`
- `research_sources/FINAL_PAPER_LEVELS.tsv`
- `research_sources/FINAL_PAPER_LEVELS.json`

The audit treats Level 1 as a review-priority label, not a verified-emergence conclusion. Final acceptance depends on full-paper checks for methodological fit, source availability, claim specificity, evidence grounding, and whether the paper supports compact causal or predictive structure rather than only broad capability scaling.
