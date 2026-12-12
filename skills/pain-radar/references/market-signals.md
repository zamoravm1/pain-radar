# Market signals

Interviews tell you whether a problem is real for the people you met. Market signals tell you whether the outside world agrees. Collect them **after** at least one round of interviews, for the top 3 pains only, and keep them apart from the interview evidence: they never change the radar's scores.

## What to look for, per pain

| Signal | What it tells you | Where to look |
|---|---|---|
| Who already sells a fix | The problem is real enough to pay for; how crowded it is | Search the problem in the buyer's words; review sites (G2, Capterra, Trustpilot); "alternatives to X" pages |
| What they charge | The price range buyers already accept | Pricing pages; public quotes in reviews |
| Who funds it | Whether investors bet on it, and how recently | Funding news; Crunchbase or Dealroom summaries |
| Where people complain | Unprompted pain in public, in the buyer's own words | Reddit, forums, LinkedIn posts, app-store and review-site complaints |
| Search demand | Whether people look for a fix | Search-volume tools if the user has one; otherwise Google autocomplete and "people also ask" |
| What changed recently | A trigger that makes the problem urgent now | Regulation, a platform change, a price shift, a new technology |

## How to write it

Write `painradar-output/market-signals.md` in the user's language:

- one section per pain, with the pain's ID and label;
- each signal as one line: what you found, then the source link and its date;
- a last line per pain, **Reading**: whether the market signals agree with the interviews, contradict them, or say nothing;
- at the end, what you could not find.

Rules:

- Only facts with a source you opened. No source, no line.
- Prefer primary sources (the company's own page, the regulator, the investor's announcement) over aggregators.
- Never paste long passages; say it in your own words.
- Say how fresh each source is. A signal older than two years is marked as old.
- Never let a market signal stand in for an interview. "Competitors exist" does not prove that *these* buyers will pay.
