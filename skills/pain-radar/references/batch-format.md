# Batch format

One JSON file per batch, usually `.painradar/batch-next.json`. Run `check` on it, then `merge`. After a merge the tool keeps a copy in `.painradar/batches/round-NN.json` as the audit trail, so you can overwrite `batch-next.json` next time.

```json
{
  "provenance": {"assistant": "Claude", "model": "<model id>", "notes": "Round 3: two marketing leads"},

  "new_pains": [
    {"key": "shortlist", "label": "AI assistants shortlist competitors, not us",
     "statement": "Buyers get vendor shortlists from AI assistants and the brand is left out, so leads never arrive.",
     "cluster": "Visibility"}
  ],

  "new_hypotheses": [
    {"key": "h1", "kind": "problem",
     "statement": "B2B buyers build vendor shortlists in AI assistants, and brands left out lose deals.",
     "kill_if": "Fewer than 2 of the next 5 marketing leads can name a deal where the buyer used an AI shortlist."}
  ],

  "interviews": [
    {
      "key": "giulia",
      "transcript": "interviews/01-giulia.md",
      "date": "2026-11-10",
      "language": "en",
      "person": {"name": "Giulia F.", "role": "CMO", "role_type": "executive"},
      "company": {"name": "Nordlake Analytics", "sector": "B2B SaaS", "size": "medium", "country": "IT"},
      "top_problems_start": ["Inbound demo requests down"],
      "top_problems_end": ["Fewer demos", "Not knowing if AI is the reason", "A score I can't act on"],

      "cards": [
        {
          "pain": "new:shortlist",
          "emergence": "spontaneous",
          "evidence": "episode",
          "episode": "After a board meeting she asked ChatGPT for analytics tools: two competitors listed, her company not.",
          "cost": {"text": "About 40 fewer demos a quarter; estimated", "measured": false, "eur_year": null},
          "frequency": {"count_3m": 6, "text": "Checks every couple of weeks", "routine": false},
          "intensity": "high",
          "workaround": {"text": "Weekly manual checks; a monitoring tool", "spend": "About 400 euro a month", "tried_to_change": true},
          "trigger": "The investor asked about it at the board meeting",
          "went_well": "",
          "quotes": [
            {"text": "I typed it in that evening and we were not there.", "source": "transcript"}
          ]
        }
      ],

      "counter": [
        {"pain": "P4", "note": "Their brand already appears in most answers", "quote": {"text": "...", "source": "transcript"}}
      ],

      "payment": {
        "signal": 3, "pain": "new:shortlist",
        "who_pays": "Marketing budget; above 20k a year the CEO",
        "bought_before": "Monitoring tool, about 400 euro a month",
        "last_decision": "Asked for a 30k 'AI search' line for next year", "role_in_decision": "decides",
        "quotes": [{"text": "For next year I've asked for a line called AI search", "source": "transcript"}]
      },

      "hypotheses": [
        {"id": "new:h1", "effect": "supports", "note": "A prospect's AI shortlist left them out",
         "quote": {"text": "I typed it in that evening and we were not there.", "source": "transcript"}}
      ],

      "next_step": {"asked": "Who else lives this?", "response": "Intro to the SEO specialist", "advanced": true},
      "notes": ""
    }
  ]
}
```

## Rules the tool enforces

- `transcript` is a path from the workspace root to a `.md`, `.txt`, `.docx` or `.pdf` (PDF needs pypdf; otherwise save its text as `.txt` and name that).
- A transcript already in the study is skipped, so the same batch twice adds nothing.
- `pain` is an existing ID (`P3`) or `new:<key>` from `new_pains`. A new pain whose label already exists is refused: cite the ID.
- A hypothesis is an existing ID (`H2`) or `new:<key>` from `new_hypotheses`.
- Enums: `emergence` spontaneous | open_question | prompted · `evidence` episode | general | hearsay | opinion · `intensity` high | medium | low | unknown · `role_type` operator | technician | engineer | manager | executive | buyer | expert | other · `size` micro | small | medium | large | unknown · `role_in_decision` decides | influences | uses | unknown · quote `source` transcript | quoted_in_notes | interviewer_notes · hypothesis `effect` supports | weakens.
- `evidence: "episode"` needs `episode` written out.
- `payment.signal` is a whole number 0–5.
- Every card needs at least one quote; every counter-evidence needs one. Every quote must be in its transcript word for word (spacing, quote marks, dashes, markdown and letter case are ignored).
- Leave out any field the transcript does not support. Never write "unknown" into free text.
- A company with the same name as one already in the study is the same company: its vote is shared.
- One refused item refuses the whole batch. Nothing is written until everything passes.
