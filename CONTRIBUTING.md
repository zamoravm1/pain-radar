# Contributing

Pain Radar is meant to be changed by the founders who use it. Share what works and what doesn't: that is how the method gets better.

## Change the method for your study

Every study keeps its own copy of the weights in `.painradar/weights.json`.
Change a number, say "rebuild the radar", and see what moves. That copy is
your study's method: it travels with the study.

## Propose a change for everyone

1. Open an issue that says what you changed, why, and what it changed in a
   real study (which pains moved, and whether that matched what you saw).
2. Or open a pull request against `skills/pain-radar/`:
   - `references/weights.json` for default weights and thresholds,
   - `references/method.md` for how a card is filled,
   - `references/interview-guide.md` for the interview guide,
   - `scripts/radar_tool.py` for the scoring and checks.
3. Add a line to `CHANGELOG.md`.

Never put real interview text, names or company data in an issue or a pull
request. Use the sample interviews from the Pain Radar page.

By contributing, you agree that your contribution is licensed under the
Apache License 2.0.
