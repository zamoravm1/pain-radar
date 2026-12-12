---
name: pain-radar
description: Validate a startup or business problem from customer interviews with the Pain Radar method (Mom Test + Lean Startup), for founders deciding which problem is worth solving. Turns interview transcripts or notes (md, txt, docx, pdf) into pain cards with verbatim quotes checked against the transcript, scores each pain per company on five dimensions (intensity, frequency, workaround, reach, payment), tracks hypotheses with kill criteria, and says who to interview next and what to ask. Use when someone shares discovery or customer interviews, one-to-one notes, or call transcripts and wants pains extracted, ranked or compared, a problem validated, a pain radar or pain register built or updated, hypotheses checked, or the next interviews planned; also to write hypotheses before interviewing, plan a round of Mom Test interviews, check market signals for the top pains, or write the final decision report; or for "add these interviews to the radar", "rebuild the radar", "what should I do next", "should we build this".
---

# Pain Radar

*Method: The Mom Test + Lean Startup + a company-weighted radar.*

A study is one file, `.painradar/radar.json`, that grows with every batch of interviews. Each run reads new transcripts, fills one **pain card** per problem per interview, and hands the batch to the tool. The tool checks every quote word for word against its transcript and refuses the whole batch if one does not match. Then it scores, and rebuilds the radar page.

The point is not to count mentions. It is to answer, round after round: **is this problem costly, frequent, already being worked around, shared across companies and paid for?** And then: **who do we talk to next, and what do we ask?** Until the team can decide. That is the loop:

```
hypotheses → interviews → pain cards → radar → gaps → next round … → market signals → decision
```

## Files

- `references/method.md` — how to fill a card: emergence, evidence, the five dimensions, the payment signal, counter-evidence, hypotheses. **Read it once per session before your first extraction.**
- `references/batch-format.md` — the batch file the tool takes, with a full example.
- `references/interview-guide.md` — a 30-minute Mom Test guide, for planning interviews.
- `references/market-signals.md` — how to check the top pains against the outside world.
- `references/decision.md` — the final decision report.
- `references/weights.json` — default weights. Each study keeps its own editable copy in `.painradar/weights.json`.
- `scripts/radar_tool.py` — the tool. Python 3.9+, standard library only.

Run the tool from the root of the user's folder (the one holding the interviews):

```
python3 <skill folder>/scripts/radar_tool.py <command>
```

Write the full path every time; do not `cd` into the skill folder. Commands: `init --project NAME --goal "QUESTION"`, `hypothesis --statement TEXT --kill-if TEXT --kind problem|customer|payment|channel`, `context`, `check BATCH`, `merge BATCH`, `render`.

## Pick the path

Look before you ask. Look in the user's folder and at attached files:

| What you find | Do |
|---|---|
| `.painradar/radar.json` and new transcripts | **Add a batch** (below) |
| Transcripts, no study | Ask one question (what problem are you validating?), `init`, then **add a batch** |
| A study, nothing new | Run `context`, then name the one next step from `painradar-output/next-interviews.md` |
| Nothing | **Start with hypotheses.** Ask what problem they believe exists, for whom, and what would prove them wrong. `init`, then add 1–3 hypotheses with `hypothesis`, each with a kill criterion. Then plan the first round: who to talk to and which moment of their work to open with; write `painradar-output/interview-guide.md` from `references/interview-guide.md`. Say that patterns usually need about 40 interviews over several rounds. |

A transcript reads like a conversation or call notes. Skip `.painradar/`, `painradar-output/`, READMEs and code.

## Add a batch

1. **Context.** Run `context`. It lists the processed files (skip them), the companies, the pains with their IDs, and the hypotheses. Reuse existing pains; add a new one only when none fits.
2. **Read each new transcript in full** before writing anything.
3. **Fill the cards**, following `references/method.md`:
   - one card per distinct pain the person describes, with how it came up (`emergence`) and what backs it (`evidence`);
   - the last episode, its cost, how often (a count for the last 3 months), what they do today, what triggers action;
   - 1–3 quotes per card, copied character for character;
   - counter-evidence: "we don't have that problem" is data — record it;
   - the payment card, when the person sees budget or decisions;
   - for each hypothesis the interview touches: supports or weakens, with a quote.
   Never invent: if the transcript does not say it, leave the field out.
4. **Quote exactly.** Copy the shortest span that carries the point. Never stitch spans or fix grammar. Spacing, curly quotes, dashes and case do not matter to the check; words do. Tag the source: `transcript`, `quoted_in_notes` (their words in quotes inside notes), or `interviewer_notes` (our paraphrase, weaker).
5. **Write the batch** as `.painradar/batch-next.json` (format in `references/batch-format.md`), run `check`, fix what it names, then `merge`. A refused merge writes nothing: fix and send the same file again. When a quote is refused, the message shows the closest text in the transcript, so the fix is usually one edit.
6. **Show the radar.** `merge` rebuilds `painradar-output/pain-radar.html` (the page to open), `radar.md` (paste into Notion or a doc) and `next-interviews.md`. Open the HTML for the user if your host can; otherwise give it as a file.

## Report

Write in the user's language, short, facts first:

- one line on what changed (round N, interviews added, new pains);
- the top 3 pains: label, companies, verdict, and the one fact that drives it (e.g. "3 companies, 2 raised it unprompted, a 2-day stop in each");
- movements in the ranking and any pain that became a tie;
- hypotheses that changed status;
- the biggest gap and the next interviews: who to find, 2–3 questions;
- that the page holds names and quotes, so they decide who sees it;
- end with one line: `Next: …` — one step, in words they can say.

Never call a pain "validated". Say "strong signal", "dig deeper", "thin" (fewer than 3 companies) or "park". Never call the score a probability. Ranks within 10% are a tie.

## Hypotheses (the Lean part)

When the user states a belief ("teams will pay for actions that get them cited, not for another score"), add it as a hypothesis in the next batch under `new_hypotheses`, with `kill_if`: what we would have to hear to drop it. If the study has none after the first batch, propose two or three from the strongest pains and ask the user to confirm them. Every later interview that touches a hypothesis records supports or weakens. Status is counted per company.

## Market signals

After a round, when the user asks ("check the market", "is anyone already selling this?"), follow `references/market-signals.md` for the top 3 pains and write `painradar-output/market-signals.md`. Use web search; cite every line. Market signals sit next to the radar and never change its scores.

## Decide

When the user asks for the final report or a decision, run `context`, read `painradar-output/radar.md`, `next-interviews.md` and `market-signals.md` if it exists, then write `painradar-output/decision.md` following `references/decision.md`. It is the editable report a team pastes into Notion or Docs. The decision is never stronger than the radar's verdicts. Under about 40 interviews, say the study is still early.

## Changing the method

Weights and thresholds live in `.painradar/weights.json`. When the user wants to change how pains score ("prompted pains should count less", "payment should weigh double"), edit that file, run `render`, and say in one line what moved. That file is the study's own method: it travels with the study.

## In a chat with uploaded files (claude.ai, Claude app)

When there is no folder of the user's and the transcripts are uploaded to the chat, work in a fresh folder in your sandbox (copy the uploads into `interviews/`). The sandbox is gone after the chat, so at the end give the user two files: `painradar-output/pain-radar.html` and a zip of `.painradar/` named `pain-radar-study.zip`. Tell them: "Next time, attach the study zip with the new interviews and the radar continues." When they attach a zip that holds `radar.json`, unpack it so `.painradar/radar.json` exists, then add the batch.

## Without a shell or Python

If no command can run (some chat hosts), say so in one line, then do the method by hand: fill the cards and show the radar as a table, scored with `references/weights.json`. Mark it clearly: "quotes not machine-checked". Do not pretend the tool ran.

## Privacy

The study holds names and people's words. It stays in the user's folder; `.painradar/` and `painradar-output/` get a `.gitignore` so they are not committed by accident. Before suggesting anyone share the page, say what is in it.
