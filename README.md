# Pain Radar

**For founders deciding which problem is worth solving.**

Pain Radar is a free plugin for Claude. You give it your customer interview
transcripts. It gives you back a report you can act on: every pain ranked,
every quote checked against what people really said, and the next steps to
close the gaps or move.

It is a base, not a black box. The method, the weights and the interview
guide are plain files you can change, so you can build your own system on
top of it.

## How it works

You run it in rounds until the evidence is strong enough to decide:

1. **Write your hypotheses.** What problem, for whom, and what would prove
   you wrong.
2. **Interview.** 30 minutes, Mom Test style: past facts, never your idea.
3. **Pain cards.** Claude fills one card per pain per interview: the last
   episode, its cost, how often, what they do today, and verbatim quotes,
   each one checked against the transcript.
4. **Radar.** Every pain scored on five dimensions (intensity, frequency,
   workaround, reach, payment), one vote per company. A pain people raise on
   their own, with a real episode, counts most. Counter-evidence counts
   against it.
5. **Report with gaps.** What is still weak, who to talk to next and what to
   ask.
6. **Next round.** Repeat. Patterns usually show after about 40 interviews.
7. **Market signals.** Check the top pains against the outside world:
   competitors, prices, funding, public complaints.
8. **Decide.** A final report: persevere, narrow, pivot, dig deeper or stop,
   with the one experiment to run next.

## What you get

- `pain-radar.html`: the report, with the ranking, pain cards, hypotheses and gaps.
- `radar.md` and `decision.md`: editable reports to paste into Notion,
  Google Docs or Word.
- `next-interviews.md`: who to find and what to ask in the next round.
- `market-signals.md`: the outside-world check, with sources.

## Install

**Claude app or claude.ai (2 minutes, no terminal)**

1. In Claude, open **Settings → Capabilities** and turn on **Code execution
   and file creation**.
2. Download [`pain-radar.zip`](https://github.com/zamoravm1/pain-radar/raw/main/dist/pain-radar.zip).
3. Open **Customize → Skills**, click **+**, then **Create skill → Upload a
   skill**, and choose the zip.
4. Start a chat and say: *"Help me write the hypotheses for my study"* or
   *"Build a pain radar from these interviews"*.

**Claude desktop app, as a plugin**

**Customize → Plugins → Add marketplace**, type `zamoravm1/pain-radar`, then
add **Pain Radar**.

**Claude Code**

```sh
/plugin marketplace add zamoravm1/pain-radar
/plugin install pain-radar@pain-radar
```

**Other assistants**

`skills/pain-radar/` follows the open Agent Skills format. Assistants that
run Python use it as is. Where scripts can't run, the skill builds the radar
by hand and marks it "quotes not machine-checked".

## What to say

- "Help me write the hypotheses for my study."
- "Plan my first round of interviews."
- "Build a pain radar from these interviews."
- "Add these three calls to the radar."
- "Who should I interview next, and what should I ask?"
- "Check the market signals for the top pains."
- "Show me the radar for B2B SaaS companies only."
- "Write the final decision report."

## Make it yours

- **Your weights.** Change any number in your study's `.painradar/weights.json`,
  then say "rebuild the radar".
- **Your guide.** Rewrite `references/interview-guide.md` for your market.
- **Your method.** Fork the repository and change how cards are filled or
  pains are scored.
- **Grow with the community.** Share your doubts, your improvements and your
  experiments with other founders in the
  [community on GitHub](https://github.com/zamoravm1/pain-radar/issues).
  See [CONTRIBUTING.md](CONTRIBUTING.md).

## Files

```
skills/pain-radar/
  SKILL.md                         the method and workflow
  references/method.md             how a pain card is filled
  references/batch-format.md       the batch file the tool checks
  references/interview-guide.md    30-minute Mom Test guide
  references/market-signals.md     how to check the top pains outside
  references/decision.md           the final decision report
  references/weights.json          default weights (each study keeps a copy)
  scripts/radar_tool.py            init · hypothesis · context · check · merge · render
  assets/radar-template.html       the report page
dist/pain-radar.zip                the skill, ready to upload
```

In your folder, Pain Radar writes only `.painradar/` (the study, with backups
and every batch) and `painradar-output/` (what people read).

## Privacy

- Pain Radar runs on your computer or in your Claude session. The tool uses
  only Python's standard library and opens no network connection.
- It collects no usage statistics and sends nothing anywhere.
- `.painradar/` and `painradar-output/` get a `.gitignore`, because they hold
  names and people's words.
- The report page loads one web font from Google Fonts when opened; offline
  it falls back to the system font.
- Market signals use your assistant's web search only when you ask for them.

## FAQ

**How many customer interviews do I need to validate a startup idea?**
Patterns usually start to hold at around 40 interviews, run in rounds of 10
to 15. Pain Radar counts one vote per company, and marks pains heard in fewer
than three companies as thin.

**How do I know if a problem is worth solving?**
When it is costly, frequent, already worked around, shared by many, and
someone already pays to fix it. Pain Radar scores each pain on those five
dimensions and counts counter-evidence against it.

**How is this different from asking an AI to summarise my interviews?**
A summary counts mentions and can polish or invent quotes. Pain Radar checks
every quote word for word against the transcript, counts one vote per
company, separates unprompted pains from prompted ones, records
counter-evidence, and keeps one study that grows round after round.

**Does it work for B2C, marketplaces or internal ventures?**
Yes. The five dimensions apply to any model; change the weights to fit yours.

**Is my interview data private?**
Yes. It runs on your computer or in your own Claude session, opens no network
connection and collects no usage data.

**Is it free?**
Yes, under the Apache 2.0 license. You need Claude with code execution, or
Claude Code, and Python 3.9 or newer.

## Method sources

- [The Mom Test](https://www.momtestbook.com/), by Rob Fitzpatrick: how to ask
  questions people can't lie to you about.
- [Lean Startup principles](https://theleanstartup.com/principles), by Eric Ries:
  build, measure, learn, and validated learning.
- [How to Talk to Users](https://www.youtube.com/watch?v=z1iF1c8w5Lg),
  from Y Combinator's Startup School.

---

Apache 2.0. Structure inspired by Product Weaver (Apache 2.0); see NOTICE.
