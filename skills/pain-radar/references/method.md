# Pain Radar — method

Three ideas, one loop.

- **The Mom Test** (Rob Fitzpatrick): people's opinions about the future are worthless; their past behaviour is evidence. Ask about the last time it happened, what it cost, what they did about it. Never pitch.
- **Lean Startup** (Eric Ries): every round of interviews is an experiment on written hypotheses. Each hypothesis has a kill criterion. You persevere, dig deeper or pivot on evidence, not on enthusiasm.
- **A company-weighted radar**: five dimensions, one vote per company, so a single talkative company cannot win the ranking.

## The pain card

One card per distinct pain per interview. Fill only what the transcript says.

| Field | What goes in | Example |
|---|---|---|
| `pain` | An existing pain ID from `context`, or `new:<key>` | `P2` |
| `emergence` | How it came up (below) | `spontaneous` |
| `evidence` | What backs it (below) | `episode` |
| `episode` | The last time it happened: when, what, who — in one or two sentences | "Last month a prospect said ChatGPT gave him three vendors; we weren't one of them." |
| `cost` | `text`: what it cost; `measured`: true only if they have a figure from a system or report; `eur_year`: a yearly € figure if they gave one | `{"text": "2 days of line stop", "measured": false}` |
| `frequency` | `count_3m`: times in the last three months, as a number; `text`: their words; `routine`: true if it happens on every job / every day | `{"count_3m": 1, "text": "two or three times a year"}` |
| `intensity` | Our reading: `high` (money, safety, a customer or a deal lost), `medium` (hours lost, rework), `low` (annoyance), `unknown` | `high` |
| `workaround` | `text`: what they do today; `spend`: money or FTE spent on it; `tried_to_change`: they tried to fix it | `{"text": "check the answers by hand every Friday", "tried_to_change": true}` |
| `trigger` | What would make them act now (a board question, an audit, a launch) | "the investor asked about it at the board meeting" |
| `went_well` | A time it went well, and what was different | "when the procedure was filmed" |
| `quotes` | 1–3 verbatim quotes | |

### Emergence — how the pain came up

| Value | When | Weight |
|---|---|---|
| `spontaneous` | They raised it before we named the topic: answering "what's the hardest part of your work?" or unprompted | 1.0 |
| `open_question` | It came from an open question about a neutral moment we chose ("when a new person joins…") | 0.7 |
| `prompted` | It came after we named the problem or our hypothesis | 0.4 |

If in doubt between two, pick the weaker one.

### Evidence — what backs it

| Value | When | Weight |
|---|---|---|
| `episode` | A specific past event: when, what happened, who | 1.0 |
| `general` | "It happens", "we always…" — their own experience, no specific case | 0.6 |
| `hearsay` | About other people or other companies ("in the sector everyone…") | 0.3 |
| `opinion` | About the future or a hypothetical ("it would be useful", "I would pay") | 0.2 |

A compliment or "yes I'd use that" is `opinion`. It never strengthens a pain on its own.

## The five dimensions (scored by the tool)

For each pain, the tool takes each company's strongest card, then scores 0, 1 or 2 on:

| Dimension | Some (1) | Strong (2) |
|---|---|---|
| Intensity | a cost stated, or intensity medium/high | a measured cost, a € figure, or high intensity with a cost |
| Frequency | at least once in 3 months, or a frequency in words | 3+ times in 3 months, or routine |
| Workaround | they describe what they do today | they spend money or FTE on it, or tried to change it |
| Reach | the pain is in ≥ 15% of the companies in view | ≥ 33% |
| Payment | payment signal 2 on this pain | payment signal 3+ |

"Some" needs one company. "Strong" needs at least 2 companies at that level: one company alone can never make a dimension strong (except payment, which is rare and decisive).

**Score** = weighted companies × (0.5 + 0.5 × radar / 10). **Verdict**: `strong signal` (weighted ≥ 2.5, radar ≥ 7, some payment), `dig deeper`, `thin` (fewer than 3 companies), `park` (as many companies contradict it as support it).

## Counter-evidence

"We don't have that", "it works fine here", "nobody complains" — record it under `counter` with the pain and a quote. It subtracts from the pain. Never argue with it in the interview, and never drop it from the batch.

## The payment card

Fill it when the person sees spend or decisions. Facts only, never "how much would you pay".

| Field | What |
|---|---|
| `signal` | 0 nothing · 1 says it matters · 2 a budget line or owner exists for it · 3 already paid for a workaround, tool or consultant · 4 asked us for a proposal or price · 5 committed: pilot, LOI or money |
| `pain` | Which pain the signal is about (usually their top one at the end) |
| `who_pays` | Who pays for today's way of handling it, from which budget |
| `bought_before` | What they bought for it, when, how much, how it went |
| `last_decision` | The last similar decision: who proposed, who approved, how long |
| `role_in_decision` | `decides`, `influences`, `uses`, `unknown` |
| `quotes` | optional, checked like the others |

## Top problems, start and end

`top_problems_start`: the problems they listed when first asked, in their order, in a few words each. `top_problems_end`: the list when asked again at the end. A pain that climbs once they talk it through is worth noting; one that disappears is weaker than it looked.

## Next step (commitment)

`next_step`: `{"asked": "...", "response": "...", "advanced": true|false}`. In the Mom Test, a meeting that ends without a commitment (time, an intro, data, money) did not advance. Record it honestly.

## Hypotheses

A hypothesis is a belief we can lose: "B2B marketing teams will pay for actions that get them cited by AI assistants, not for another score." Give it a `kind` (`problem`, `customer`, `payment`, `channel`) and a `kill_if` ("the next 3 budget owners prefer a monitoring-only tool at the same price"). Each interview that touches it records `supports` or `weakens`, with a quote when there is one. Status: `supported` (3+ companies support, few weaken), `killed` (3+ companies weaken, few support: drop it, and say so in the report), `weakened` (2+ weaken and as many as support), else `open`.

## Writing pains

A pain label is short and concrete, in the study's language, about a problem, not a solution: "AI assistants shortlist competitors, not us", not "Need a GEO tool". The `statement` says what gets worse and for whom, measurable if possible: "Buyers get vendor shortlists from AI assistants and the brand is left out, so leads never arrive." A cause ("our content is weak") is not a pain: write what it costs.

Group pains with `cluster` (a few words) when the study grows past ten pains.

## Roles

`role_type` is one of `operator` (does the work hands-on: an SEO specialist, a support agent, a nurse), `technician`, `engineer`, `manager`, `executive`, `buyer`, `expert` (an outside advisor or consultant), `other`. The radar flags when a pain is heard only from managers and never from people who do the work.
