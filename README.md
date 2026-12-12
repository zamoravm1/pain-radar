# Pain Radar

Pain Radar is a plugin for AI assistants (Claude first; it uses the open Agent
Skills format, so the same skill runs in other assistants) that turns customer
interviews into evidence about one question: **is this problem worth solving?**

You give it interview transcripts. It gives you back a radar page that shows

- **which problems matter**, ranked with one vote per company, so one talkative
  company cannot win;
- **how strong the evidence is**: a problem people raised on their own, with a
  real past episode, counts more than one we asked about or an opinion;
- **five dimensions per problem**: intensity (what it costs), frequency, the
  workaround they use today, reach across companies, and the payment signal;
- **the proof**: every quote is checked word for word against its transcript
  before it goes in;
- **counter-evidence**: "we don't have that problem" lowers a pain instead of
  being forgotten;
- **your hypotheses**, each with a kill criterion, supported or weakened by
  company;
- **your next interviews**: who is missing and which questions close each gap.

The study grows with every batch. Each batch is a round of the loop:

```
interview → pain cards → radar → gaps → next interviews → interview …
```

Method: **The Mom Test** (ask about the last time it happened, never pitch) +
**Lean Startup** (hypotheses with kill criteria, round after round) + a
**company-weighted radar**.

Free, Apache 2.0. Runs where your files are, needs only Python's standard
library, sends nothing anywhere.

## Try it in 10 minutes

1. Install it (below).
2. Use your own transcripts (`.md`, `.txt`, `.docx`, `.pdf`), or the seven
   sample interviews on AI visibility for B2B brands from the Pain Radar page
   (made-up companies and people).
3. Say: **"Build a pain radar from these interviews."**

You get `pain-radar.html` to open in any browser, `radar.md` to paste into
Notion or a doc, and `next-interviews.md` for the next round.

No interviews yet? Say **"Help me plan my first interviews with Pain Radar."**

## Install

### Claude app or claude.ai — upload the skill (no GitHub, 2 minutes)

1. In Claude, open **Settings → Capabilities** and check that **Code execution
   and file creation** is on.
2. Open **Customize → Skills**, click **+**, then **Create skill → Upload a
   skill**.
3. Choose `pain-radar.zip`.
4. Start a new chat, attach your interviews and say "Build a pain radar from
   these interviews."

In a chat, the study lives in Claude's sandbox. At the end Claude hands you
the page and a `pain-radar-study.zip`. Next time, attach that zip with the new
interviews and the radar continues from where it was.

On Team and Enterprise plans an owner may need to enable skills first.

### Claude desktop app, with a folder on your computer

Same upload as above. Then start a chat with your interviews folder connected:
the study (`.painradar/`) and the page (`painradar-output/`) are saved in that
folder and grow there.

### As a plugin, from GitHub (once the repository is published)

- Claude desktop app: **Plugins → Add → Add marketplace → Add from a
  repository**, type `zamoravm1/pain-radar`, then add **Pain Radar**.
- Claude Code:
  ```sh
  /plugin marketplace add zamoravm1/pain-radar
  /plugin install pain-radar@pain-radar
  ```

### Other assistants

The skill folder `skills/pain-radar/` follows the open Agent Skills format
(`SKILL.md` + scripts + references). Assistants that run Python can use it as
is. Microsoft 365 Copilot accepts a `SKILL.md` or skill zip as a personal
skill; where scripts cannot run, the skill falls back to a by-hand radar
marked "quotes not machine-checked".

## What to say

- "Build a pain radar from the interviews in this folder."
- "Add these two calls to the radar."
- "Add a hypothesis: teams will pay for actions that get them cited, not for
  another score. Kill it if the next 3 budget owners prefer monitoring only."
- "Who should I interview next?"
- "Show me the radar for electronics companies only."
- "Prompted pains should count less — change the weight to 0.3."

## Files

```
skills/pain-radar/
  SKILL.md                     the method and workflow
  references/method.md         how a pain card is filled
  references/batch-format.md   the batch file the tool checks
  references/interview-guide.md  30-minute Mom Test guide
  references/weights.json      default weights (each study keeps a copy)
  scripts/radar_tool.py        init · context · check · merge · render
  assets/radar-template.html   the radar page
```

In your folder, Pain Radar writes only `.painradar/` (the study, with backups
and every batch) and `painradar-output/` (what people read). Both get a
`.gitignore`, because they hold names and people's words.

## Privacy

- Pain Radar runs on your computer or in your Claude session. The tool uses
  only Python's standard library and opens no network connection.
- It collects no usage statistics and sends nothing anywhere.
- Your study stays in your folder. `.painradar/` and `painradar-output/` get a
  `.gitignore`, because they hold names and people's words.
- The radar page loads one web font from Google Fonts when it is opened; with
  no connection it falls back to the system font.

## Change it

Pain Radar is meant to be changed by the people who use it. Start with your
study's `.painradar/weights.json`; see [CONTRIBUTING.md](CONTRIBUTING.md) to
propose a change for everyone.

---

Structure inspired by Product Weaver (Apache 2.0); see NOTICE.
