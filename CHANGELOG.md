# Changelog

## 0.2.1 — 2026-12-12

- Hypotheses can now be **killed**: 3+ companies weaken it and few support it.
- README FAQ.

## 0.2.0 — 2026-12-12

- For founders: the loop now starts with hypotheses (`hypothesis` command) and ends with a decision report (`decision.md`).
- Market signals: a guide to check the top pains against competitors, prices, funding and public complaints, kept apart from the scores.
- Reach is now the share of companies that have the pain, so it works on large studies.
- The report page shows the six-step loop.
- `dist/pain-radar.zip`: the skill, ready to upload to Claude.

## 0.1.1 — 2026-12-12

- New radar page design: lighter, larger type, segmented navigation, one radar column, mobile layout.
- Sample interviews moved out of the repository, to the Pain Radar page.
- SECURITY.md and a privacy section.
- Role wording is generic (operator = does the work hands-on).

## 0.1.0 — 2026-12-12

First version.

- One skill, `pain-radar`: plan interviews, add a batch, report, plan the next round.
- Pain cards with emergence (spontaneous, open question, prompted) and evidence (episode, general, hearsay, opinion).
- Quotes checked word for word against the transcript; a refused batch writes nothing; the same transcript twice is skipped.
- One vote per company. Five dimensions: intensity, frequency, workaround, reach, payment (signal 0–5).
- Counter-evidence lowers a pain. Ranks within 10% are a tie.
- Hypotheses with kill criteria, counted per company.
- Gaps → next interviews: who is missing and which past-facts questions to ask.
- Views by sector, company size and role.
- Editable weights per study.
- Outputs: pain-radar.html, radar.md, next-interviews.md.
