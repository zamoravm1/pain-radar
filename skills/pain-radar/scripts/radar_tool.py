#!/usr/bin/env python3
"""Pain Radar tool: keeps a problem-validation study that grows with every batch of interviews.

Commands (run from the root of the workspace):
  init     --project NAME [--goal TEXT] [--language CODE]
  context  print the study as it is now, for the assistant
  merge    BATCH.json   check and fold a batch of interviews into the study (all or nothing)
  render   rebuild the outputs in painradar-output/
  hypothesis --statement TEXT [--kill-if TEXT] [--kind problem|customer|payment|channel]
  check    BATCH.json   run every check of merge without writing

Standard library only. Python 3.9+.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile
from xml.etree import ElementTree

VERSION = "0.2.1"
STUDY = ".painradar"
OUTPUT = "painradar-output"
KB = os.path.join(STUDY, "radar.json")
HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
DEFAULT_WEIGHTS = os.path.join(SKILL, "references", "weights.json")
TEMPLATE = os.path.join(SKILL, "assets", "radar-template.html")

EMERGENCE = ("spontaneous", "open_question", "prompted")
EVIDENCE = ("episode", "general", "hearsay", "opinion")
INTENSITY = ("high", "medium", "low", "unknown")
SOURCES = ("transcript", "quoted_in_notes", "interviewer_notes")
ROLE_TYPES = ("operator", "technician", "engineer", "manager", "executive", "buyer", "expert", "other")
SIZES = ("micro", "small", "medium", "large", "unknown")
DECISION_ROLES = ("decides", "influences", "uses", "unknown")
EFFECTS = ("supports", "weakens")
DIMS = ("intensity", "frequency", "workaround", "reach", "payment")


class RadarError(Exception):
    pass


# ---------- text ----------
_CHARS = [("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("„", '"'), ("«", '"'),
          ("»", '"'), ("–", "-"), ("—", "-"), ("…", "..."), (" ", " "), (" ", " "),
          ("​", ""), ("﻿", ""), ("­", "")]
_MARKERS = re.compile(r"^[ \t]*(?:>+[ \t]?|[-*+•][ \t]+|#{1,6}[ \t]+)", re.MULTILINE)


def norm(text: str) -> str:
    """Normalize for quote matching: plain quotes and dashes, no markdown markers, single spaces, lower case."""
    for old, new in _CHARS:
        text = text.replace(old, new)
    text = _MARKERS.sub("", text)
    text = re.sub(r"[*_]+", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def read_docx(path: str) -> str:
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as archive:
        data = archive.read("word/document.xml")
    if b"<!DOCTYPE" in data:
        raise RadarError(f"{path}: unexpected DOCTYPE in the Word file")
    root = ElementTree.fromstring(data)
    lines = []
    for para in root.iter(f"{ns}p"):
        lines.append("".join(t.text or "" for t in para.iter(f"{ns}t")))
    return "\n".join(lines)


def read_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in (".md", ".markdown", ".txt", ""):
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read()
    if ext == ".docx":
        return read_docx(path)
    if ext == ".pdf":
        try:
            from pypdf import PdfReader  # optional
        except ImportError:
            raise RadarError(f"{path}: reading a PDF needs pypdf. Save the PDF's text word for word as a .txt file "
                             "next to it and name that file in the batch instead.") from None
        return "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
    raise RadarError(f"{path}: unsupported transcript type (use .md, .txt, .docx or .pdf)")


def closest(text: str, quote: str) -> str:
    if not text or not quote:
        return ""
    m = difflib.SequenceMatcher(None, text, quote, autojunk=False)
    b = m.find_longest_match(0, len(text), 0, len(quote))
    if b.size < max(10, len(quote) // 4):
        return ""
    start = max(0, b.a - b.b)
    return text[start:start + len(quote) + 15]


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def today() -> str:
    return dt.date.today().isoformat()


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


# ---------- study files ----------
def load_kb() -> dict:
    if not os.path.exists(KB):
        raise RadarError(f"No study here. Run: init --project NAME (from the folder that holds the interviews). "
                         f"Looked for {KB} in {os.getcwd()}")
    with open(KB, encoding="utf-8") as handle:
        return json.load(handle)


def save_kb(kb: dict) -> None:
    os.makedirs(os.path.join(STUDY, "backups"), exist_ok=True)
    if os.path.exists(KB):
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        shutil.copy2(KB, os.path.join(STUDY, "backups", f"radar-{stamp}.json"))
        backups = sorted(os.listdir(os.path.join(STUDY, "backups")))
        for old in backups[:-20]:
            os.remove(os.path.join(STUDY, "backups", old))
    kb["meta"]["updated"] = now()
    kb["meta"]["tool_version"] = VERSION
    tmp = KB + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(kb, handle, ensure_ascii=False, indent=1)
    os.replace(tmp, KB)


def load_weights() -> dict:
    local = os.path.join(STUDY, "weights.json")
    path = local if os.path.exists(local) else DEFAULT_WEIGHTS
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def next_id(items: list, prefix: str) -> str:
    nums = [int(x["id"][len(prefix):]) for x in items if str(x.get("id", "")).startswith(prefix)
            and x["id"][len(prefix):].isdigit()]
    return f"{prefix}{(max(nums) + 1) if nums else 1}"


# ---------- init ----------
def cmd_init(args) -> None:
    if os.path.exists(KB):
        raise RadarError(f"A study already exists in {KB}. Use context or merge.")
    os.makedirs(os.path.join(STUDY, "transcripts"), exist_ok=True)
    os.makedirs(os.path.join(STUDY, "batches"), exist_ok=True)
    shutil.copy2(DEFAULT_WEIGHTS, os.path.join(STUDY, "weights.json"))
    with open(os.path.join(STUDY, ".gitignore"), "w") as handle:
        handle.write("*\n")
    kb = {
        "meta": {"project": args.project, "goal": args.goal or "", "language": args.language or "en",
                 "created": now(), "updated": now(), "tool_version": VERSION, "round": 0, "last_ranks": {}},
        "hypotheses": [], "pains": [], "companies": [], "interviews": [], "log": [],
    }
    save_kb(kb)
    print(f"ok: study '{args.project}' started in {STUDY}/ (weights in {STUDY}/weights.json, editable)")


# ---------- hypotheses before the first interview ----------
def cmd_hypothesis(args) -> None:
    kb = load_kb()
    if args.kind not in ("problem", "customer", "payment", "channel"):
        raise RadarError("kind must be problem, customer, payment or channel")
    if any(norm(h["statement"]) == norm(args.statement) for h in kb["hypotheses"]):
        raise RadarError("that hypothesis already exists")
    hid = next_id(kb["hypotheses"], "H")
    kb["hypotheses"].append({"id": hid, "statement": args.statement, "kind": args.kind,
                             "kill_if": args.kill_if or "", "created_round": kb["meta"].get("round", 0), "evidence": []})
    save_kb(kb)
    print(f"ok: {hid} added — {args.statement}")
    if kb["interviews"]:
        render(kb, load_weights())


# ---------- context ----------
def cmd_context(args) -> None:
    kb = load_kb()
    w = load_weights()
    res = score(kb, w)
    m = kb["meta"]
    print(f"STUDY: {m['project']} | goal: {m.get('goal') or '-'} | language: {m['language']} | round {m['round']}")
    print(f"INTERVIEWS: {len(kb['interviews'])} | COMPANIES: {len(kb['companies'])}")
    print("PROCESSED (sha256 prefix, file):")
    for i in kb["interviews"]:
        print(f"  {i['id']} {i['sha256'][:10]} {i['source_file']} | {i['person'].get('name', '?')} "
              f"({i['person'].get('role_type')}) @ {company_name(kb, i['company'])}")
    print("COMPANIES:")
    for c in kb["companies"]:
        print(f"  {c['id']} {c['name']} | {c.get('sector', '?')} | {c.get('size', '?')}")
    print("PAINS (id | label | cluster | statement) — reuse these ids; add new ones only when none fits:")
    for p in kb["pains"]:
        r = res["all"]["pains"].get(p["id"], {})
        print(f"  {p['id']} | {p['label']} | {p.get('cluster', '-')} | {p.get('statement', '')} "
              f"| companies {r.get('companies', 0)} score {r.get('score', 0)}")
    print("HYPOTHESES:")
    for h in kb["hypotheses"]:
        st = res["hypotheses"].get(h["id"], {})
        print(f"  {h['id']} [{h.get('kind', 'problem')}] {h['statement']} | status {st.get('status')} "
              f"(+{st.get('supports', 0)} / -{st.get('weakens', 0)} companies)")
    print("WEIGHTS FILE:", os.path.join(STUDY, "weights.json") if os.path.exists(os.path.join(STUDY, "weights.json"))
          else DEFAULT_WEIGHTS)


def company_name(kb: dict, cid: str) -> str:
    for c in kb["companies"]:
        if c["id"] == cid:
            return c["name"]
    return "?"


# ---------- merge ----------
def check_batch(kb: dict, batch: dict) -> tuple[list, list, dict]:
    """Return (errors, skipped, prepared) — prepared holds what merge will write."""
    errors, skipped = [], []
    pains_by_id = {p["id"]: p for p in kb["pains"]}
    new_pains = {}
    for np_ in batch.get("new_pains", []):
        key = np_.get("key")
        if not key or not np_.get("label"):
            errors.append("new_pains: every new pain needs a key and a label")
            continue
        if key in new_pains:
            errors.append(f"new_pains: key '{key}' used twice")
        if any(norm(p["label"]) == norm(np_["label"]) for p in kb["pains"]):
            errors.append(f"new_pains: '{np_['label']}' already exists as a pain — cite its id instead")
        new_pains[key] = np_
    hyp_ids = {h["id"] for h in kb["hypotheses"]}
    new_hyps = {h.get("key"): h for h in batch.get("new_hypotheses", []) if h.get("key")}
    for h in batch.get("new_hypotheses", []):
        if not h.get("key") or not h.get("statement"):
            errors.append("new_hypotheses: every hypothesis needs a key and a statement")

    def pain_ref(ref: str, where: str) -> None:
        if ref in pains_by_id:
            return
        if isinstance(ref, str) and ref.startswith("new:") and ref[4:] in new_pains:
            return
        errors.append(f"{where}: pain '{ref}' is neither an existing id nor a new:<key> from new_pains")

    seen_sha = {i["sha256"] for i in kb["interviews"]}
    prepared = []
    used_keys = set()
    for n, it in enumerate(batch.get("interviews", []), 1):
        tag = f"interview {n} ({it.get('key', '?')})"
        path = it.get("transcript")
        if not it.get("key"):
            errors.append(f"{tag}: needs a key (a short name for this interview in the batch)")
        if it.get("key") in used_keys:
            errors.append(f"{tag}: key used twice")
        used_keys.add(it.get("key"))
        if not path or not os.path.exists(path):
            errors.append(f"{tag}: transcript file not found: {path}")
            continue
        raw = read_text(path)
        digest = sha(raw)
        if digest in seen_sha:
            skipped.append(f"{it.get('key')}: {path} is already in the study — skipped")
            continue
        text = norm(raw)
        person = it.get("person") or {}
        if person.get("role_type") not in ROLE_TYPES:
            errors.append(f"{tag}: person.role_type must be one of {ROLE_TYPES}")
        comp = it.get("company") or {}
        if not comp.get("name") and not comp.get("id"):
            errors.append(f"{tag}: company needs a name (or an existing id)")
        if comp.get("size", "unknown") not in SIZES:
            errors.append(f"{tag}: company.size must be one of {SIZES}")

        def quote_ok(q: dict, where: str) -> None:
            if not isinstance(q, dict) or not q.get("text"):
                errors.append(f"{tag} {where}: a quote needs text")
                return
            if q.get("source", "transcript") not in SOURCES:
                errors.append(f"{tag} {where}: quote source must be one of {SOURCES}")
            nq = norm(q["text"])
            if len(nq) < 8:
                errors.append(f"{tag} {where}: quote too short to check: «{q['text']}»")
            elif nq not in text:
                near = closest(text, nq)
                hint = f" Closest in the transcript: «{near}»" if near else ""
                errors.append(f"{tag} {where}: quote not found word for word in {path}: «{q['text']}».{hint}")

        cards = it.get("cards") or []
        for c_n, card in enumerate(cards, 1):
            where = f"card {c_n}"
            pain_ref(card.get("pain"), f"{tag} {where}")
            if card.get("emergence") not in EMERGENCE:
                errors.append(f"{tag} {where}: emergence must be one of {EMERGENCE}")
            if card.get("evidence") not in EVIDENCE:
                errors.append(f"{tag} {where}: evidence must be one of {EVIDENCE}")
            if card.get("intensity", "unknown") not in INTENSITY:
                errors.append(f"{tag} {where}: intensity must be one of {INTENSITY}")
            fr = card.get("frequency") or {}
            if fr.get("count_3m") is not None and not isinstance(fr.get("count_3m"), (int, float)):
                errors.append(f"{tag} {where}: frequency.count_3m must be a number or null")
            if card.get("evidence") == "episode" and not (card.get("episode") or "").strip():
                errors.append(f"{tag} {where}: evidence 'episode' needs the episode written out")
            qs = card.get("quotes") or []
            if not qs:
                errors.append(f"{tag} {where}: every card needs at least one quote")
            for q in qs:
                quote_ok(q, where)
        for x_n, ce in enumerate(it.get("counter") or [], 1):
            pain_ref(ce.get("pain"), f"{tag} counter {x_n}")
            if not ce.get("quote"):
                errors.append(f"{tag} counter {x_n}: counter-evidence needs a quote")
            else:
                quote_ok(ce["quote"], f"counter {x_n}")
        pay = it.get("payment")
        if pay:
            sig = pay.get("signal")
            if not isinstance(sig, int) or not 0 <= sig <= 5:
                errors.append(f"{tag} payment: signal must be a whole number 0-5")
            if pay.get("pain"):
                pain_ref(pay["pain"], f"{tag} payment")
            if pay.get("role_in_decision", "unknown") not in DECISION_ROLES:
                errors.append(f"{tag} payment: role_in_decision must be one of {DECISION_ROLES}")
            for q in pay.get("quotes") or []:
                quote_ok(q, "payment")
        for h_n, he in enumerate(it.get("hypotheses") or [], 1):
            hid = he.get("id")
            if hid not in hyp_ids and not (str(hid).startswith("new:") and hid[4:] in new_hyps):
                errors.append(f"{tag} hypothesis {h_n}: '{hid}' is neither an existing id nor new:<key>")
            if he.get("effect") not in EFFECTS:
                errors.append(f"{tag} hypothesis {h_n}: effect must be one of {EFFECTS}")
            if he.get("quote"):
                quote_ok(he["quote"], f"hypothesis {h_n}")
        prepared.append((it, raw, digest))
        seen_sha.add(digest)
    if not batch.get("interviews"):
        errors.append("the batch holds no interviews")
    return errors, skipped, {"new_pains": new_pains, "new_hyps": new_hyps, "items": prepared}


def cmd_check(args) -> None:
    kb = load_kb()
    batch = read_batch(args.batch)
    errors, skipped, prep = check_batch(kb, batch)
    for s in skipped:
        print("skipped:", s)
    if errors:
        print(f"REFUSED: {len(errors)} problem(s). Nothing written.")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print(f"ok: {len(prep['items'])} interview(s) would be added")


def read_batch(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except json.JSONDecodeError as exc:
        raise RadarError(f"{path} is not valid JSON: {exc}") from None


def cmd_merge(args) -> None:
    kb = load_kb()
    batch = read_batch(args.batch)
    errors, skipped, prep = check_batch(kb, batch)
    for s in skipped:
        print("skipped:", s)
    if skipped and not prep["items"]:
        print("nothing new: every transcript in this batch is already in the study")
        return
    if errors:
        print(f"REFUSED: {len(errors)} problem(s). Nothing written. Fix them and send the same batch again.")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    if not prep["items"]:
        print("nothing new: every transcript in this batch is already in the study")
        return
    w = load_weights()
    kb["meta"]["last_ranks"] = {pid: r["rank"] for pid, r in score(kb, w)["all"]["pains"].items()}
    kb["meta"]["round"] = kb["meta"].get("round", 0) + 1
    rnd = kb["meta"]["round"]
    key_to_pain = {}
    for key, np_ in prep["new_pains"].items():
        pid = next_id(kb["pains"], "P")
        kb["pains"].append({"id": pid, "label": np_["label"], "statement": np_.get("statement", ""),
                            "cluster": np_.get("cluster", ""), "created_round": rnd})
        key_to_pain["new:" + key] = pid
    key_to_hyp = {}
    for key, nh in prep["new_hyps"].items():
        hid = next_id(kb["hypotheses"], "H")
        kb["hypotheses"].append({"id": hid, "statement": nh["statement"], "kind": nh.get("kind", "problem"),
                                 "kill_if": nh.get("kill_if", ""), "created_round": rnd, "evidence": []})
        key_to_hyp["new:" + key] = hid
    res_p = lambda ref: key_to_pain.get(ref, ref)  # noqa: E731
    added = []
    for it, raw, digest in prep["items"]:
        comp = it["company"]
        cid = comp.get("id")
        if not cid:
            match = [c for c in kb["companies"] if norm(c["name"]) == norm(comp["name"])]
            if match:
                cid = match[0]["id"]
                for k in ("sector", "size", "country", "type"):
                    if comp.get(k) and not match[0].get(k):
                        match[0][k] = comp[k]
            else:
                cid = next_id(kb["companies"], "C")
                kb["companies"].append({"id": cid, "name": comp["name"], "sector": comp.get("sector", ""),
                                        "size": comp.get("size", "unknown"), "country": comp.get("country", ""),
                                        "type": comp.get("type", "")})
        iid = next_id(kb["interviews"], "I")
        base = re.sub(r"[^A-Za-z0-9._-]+", "-", os.path.splitext(os.path.basename(it["transcript"]))[0])
        copy_name = f"{iid}-{base}.txt"
        with open(os.path.join(STUDY, "transcripts", copy_name), "w", encoding="utf-8") as handle:
            handle.write(raw)
        cards = []
        for c in it.get("cards") or []:
            c = dict(c)
            c["pain"] = res_p(c["pain"])
            cards.append(c)
        counter = []
        for ce in it.get("counter") or []:
            ce = dict(ce)
            ce["pain"] = res_p(ce["pain"])
            counter.append(ce)
        pay = dict(it["payment"]) if it.get("payment") else None
        if pay and pay.get("pain"):
            pay["pain"] = res_p(pay["pain"])
        kb["interviews"].append({
            "id": iid, "key": it["key"], "source_file": it["transcript"], "copy": copy_name, "sha256": digest,
            "date": it.get("date", ""), "language": it.get("language", ""), "round": rnd,
            "person": it.get("person", {}), "company": cid,
            "top_problems_start": it.get("top_problems_start", []), "top_problems_end": it.get("top_problems_end", []),
            "cards": cards, "counter": counter, "payment": pay, "next_step": it.get("next_step"),
            "notes": it.get("notes", ""),
        })
        for he in it.get("hypotheses") or []:
            hid = key_to_hyp.get(he["id"], he["id"])
            for h in kb["hypotheses"]:
                if h["id"] == hid:
                    h["evidence"].append({"interview": iid, "company": cid, "effect": he["effect"],
                                          "note": he.get("note", ""), "quote": he.get("quote")})
        added.append(f"{iid} {it['person'].get('name', '?')} @ {comp.get('name', cid)}")
    kb["log"].append({"round": rnd, "at": now(), "added": added, "provenance": batch.get("provenance", {})})
    save_kb(kb)
    shutil.copy2(args.batch, os.path.join(STUDY, "batches", f"round-{rnd:02d}.json"))
    print(f"ok: round {rnd} — added {len(added)} interview(s), {len(key_to_pain)} new pain(s), "
          f"{len(key_to_hyp)} new hypothesis(es)")
    for a in added:
        print("  +", a)
    render(kb, w)


# ---------- scoring ----------
def level_reached(values: list, n_needed: int) -> int:
    """2 when at least n_needed companies reach strong; 1 when any company reaches some; else 0."""
    if sum(1 for v in values if v >= 2) >= n_needed:
        return 2
    return 1 if any(v >= 1 for v in values) else 0


def score(kb: dict, w: dict, flt=None) -> dict:
    """Score every pain on the interviews that pass flt(interview, company)."""
    comps = {c["id"]: c for c in kb["companies"]}
    its = [i for i in kb["interviews"] if not flt or flt(i, comps.get(i["company"], {}))]
    all_companies = {i["company"] for i in its}
    n_comp = max(1, len(all_companies))
    em, ev = w["emergence"], w["evidence"]
    th, dw = w["thresholds"], w["dimension_weights"]
    out = {}
    for p in kb["pains"]:
        pid = p["id"]
        best = {}  # company -> (strength, card, interview)
        counter_c = set()
        pay_by_c = {}
        roles = set()
        for i in its:
            for c in i["cards"]:
                if c["pain"] != pid:
                    continue
                s = em.get(c["emergence"], 0) * ev.get(c["evidence"], 0)
                if i["company"] not in best or s > best[i["company"]][0]:
                    best[i["company"]] = (s, c, i)
                roles.add(i["person"].get("role_type", "other"))
            for ce in i.get("counter") or []:
                if ce["pain"] == pid:
                    counter_c.add(i["company"])
            pay = i.get("payment")
            if pay and pay.get("pain") == pid:
                pay_by_c[i["company"]] = max(pay_by_c.get(i["company"], 0), pay.get("signal", 0))
        support = sum(v[0] for v in best.values())
        net = max(0.0, support - w["counter_penalty"] * len(counter_c))
        need = min(th["companies_for_level"], max(1, len(best)))
        # per-company levels, from every card of that company for this pain
        lv = {"intensity": [], "frequency": [], "workaround": []}
        for cid in best:
            cards = [c for i in its if i["company"] == cid for c in i["cards"] if c["pain"] == pid]
            li = lf = lw = 0
            for c in cards:
                cost = c.get("cost") or {}
                has_cost = bool((cost.get("text") or "").strip())
                if cost.get("measured") or (c.get("intensity") == "high" and has_cost) or cost.get("eur_year"):
                    li = max(li, 2)
                elif c.get("intensity") in ("high", "medium") or has_cost:
                    li = max(li, 1)
                fr = c.get("frequency") or {}
                cnt = fr.get("count_3m")
                if (cnt is not None and cnt >= th["frequency_strong_count_3m"]) or fr.get("routine"):
                    lf = max(lf, 2)
                elif (cnt is not None and cnt >= 1) or (fr.get("text") or "").strip():
                    lf = max(lf, 1)
                wa = c.get("workaround") or {}
                if (wa.get("spend") or "").strip() or wa.get("tried_to_change"):
                    lw = max(lw, 2)
                elif (wa.get("text") or "").strip():
                    lw = max(lw, 1)
            lv["intensity"].append(li)
            lv["frequency"].append(lf)
            lv["workaround"].append(lw)
        dims = {k: level_reached(v, need) for k, v in lv.items()}
        if len(best) < th["companies_for_level"]:  # one company alone shows "some", never "strong"
            dims = {k: min(v, 1) for k, v in dims.items()}
        reach = len(best) / n_comp
        dims["reach"] = 2 if reach >= th["reach_strong"] else 1 if reach >= th["reach_some"] else 0
        mp = max(pay_by_c.values()) if pay_by_c else 0
        dims["payment"] = 2 if mp >= th["payment_strong"] else 1 if mp >= th["payment_some"] else 0
        radar = sum(dims[d] * dw.get(d, 1) for d in DIMS)
        radar_max = sum(2 * dw.get(d, 1) for d in DIMS)
        sc = round(net * (0.5 + 0.5 * radar / radar_max), 2) if radar_max else round(net, 2)
        spont = sum(1 for v in best.values() if v[1]["emergence"] == "spontaneous")
        episodes = sum(1 for v in best.values() if v[1]["evidence"] == "episode")
        n_support = len(best)
        if n_support == 0:
            verdict = "no evidence"
        elif len(counter_c) >= n_support and len(counter_c) >= 1:
            verdict = "park"
        elif n_support < th["companies_for_verdict"]:
            verdict = "thin"
        elif net >= th["strong_net"] and radar >= th["strong_radar"] and dims["payment"] >= 1:
            verdict = "strong signal"
        else:
            verdict = "dig deeper"
        out[pid] = {"companies": n_support, "weighted": round(net, 2), "support_raw": round(support, 2),
                    "counter": len(counter_c), "spontaneous": spont, "episodes": episodes, "dims": dims,
                    "radar": radar, "radar_max": radar_max, "score": sc, "verdict": verdict,
                    "roles": sorted(roles), "payment_max": mp, "reach_share": round(reach, 2)}
    ranked = sorted(out.items(), key=lambda kv: (-kv[1]["score"], -kv[1]["companies"], kv[0]))
    prev = None
    rank = 0
    for n, (pid, r) in enumerate(ranked, 1):
        if prev is None or r["score"] < prev * (1 - w["tie_margin"]):
            rank = n
            prev = r["score"]
        r["rank"] = rank
    for r in out.values():
        r["tie"] = sum(1 for x in out.values() if x["rank"] == r["rank"]) > 1
    hyp = {}
    for h in kb["hypotheses"]:
        sup = {e["company"] for e in h["evidence"] if e["effect"] == "supports"
               and any(i["id"] == e["interview"] for i in its)}
        wk = {e["company"] for e in h["evidence"] if e["effect"] == "weakens"
              and any(i["id"] == e["interview"] for i in its)}
        if len(sup) >= th["hypothesis_supported"] and len(wk) * 3 <= len(sup):
            status = "supported"
        elif len(wk) >= th["hypothesis_supported"] and len(sup) * 3 <= len(wk):
            status = "killed"
        elif len(wk) >= 2 and len(wk) >= len(sup):
            status = "weakened"
        else:
            status = "open"
        hyp[h["id"]] = {"supports": len(sup), "weakens": len(wk), "status": status}
    return {"all": {"pains": out, "n_interviews": len(its), "n_companies": len(all_companies)}, "hypotheses": hyp}


# ---------- gaps and next interviews (the loop) ----------
QUESTIONS = {
    "intensity": "What did the last time cost: hours, money, rework, a customer? Measured or estimated?",
    "frequency": "How many times did it happen in the last three months?",
    "workaround": "What do you do today to handle it? Who, with what tools — and what does that cost?",
    "reach": "Who else, in other companies like yours, lives this problem directly? Could you introduce us?",
    "payment": "Who pays for the way you handle it today, and from which budget? What did you last buy for it?",
}
FRONTLINE = {"operator", "technician"}


def gaps(kb: dict, res: dict, top: int = 5) -> list:
    out = []
    pains = {p["id"]: p for p in kb["pains"]}
    ranked = sorted(res["all"]["pains"].items(), key=lambda kv: (kv[1]["rank"], kv[0]))
    for pid, r in ranked[:top]:
        if r["companies"] == 0:
            continue
        missing = [d for d in DIMS if r["dims"][d] < 2]
        who = []
        if not FRONTLINE & set(r["roles"]):
            who.append("someone who does the work hands-on (operator, technician or specialist), not only managers")
        if r["dims"]["payment"] < 2:
            who.append("the person who owns the budget for this area")
        if r["companies"] < 3:
            more = 3 - r["companies"]
            who.append(f"{more} more {'company that lives' if more == 1 else 'companies that live'} this problem")
        if r["spontaneous"] == 0:
            who.append("people who bring it up before we ask (open with a neutral moment)")
        out.append({"pain": pid, "label": pains[pid]["label"], "verdict": r["verdict"],
                    "missing": missing, "questions": [QUESTIONS[d] for d in missing][:3], "who": who})
    return out


# ---------- render ----------
def segments(kb: dict) -> dict:
    comps = {c["id"]: c for c in kb["companies"]}
    seg = {}
    for c in kb["companies"]:
        if c.get("sector"):
            seg.setdefault("sector:" + c["sector"], ("Sector", c["sector"]))
        if c.get("size") and c["size"] != "unknown":
            seg.setdefault("size:" + c["size"], ("Size", c["size"]))
    for i in kb["interviews"]:
        rt = i["person"].get("role_type")
        if rt:
            seg.setdefault("role:" + rt, ("Role", rt))
    _ = comps
    return seg


def seg_filter(key: str):
    kind, val = key.split(":", 1)
    if kind == "sector":
        return lambda i, c: c.get("sector") == val
    if kind == "size":
        return lambda i, c: c.get("size") == val
    return lambda i, c: i["person"].get("role_type") == val


def render(kb: dict, w: dict) -> None:
    os.makedirs(OUTPUT, exist_ok=True)
    with open(os.path.join(OUTPUT, ".gitignore"), "w") as handle:
        handle.write("*\n")
    res = score(kb, w)
    segs = {"all": {"label": "All interviews", "kind": "", "pains": res["all"]["pains"],
                    "n_interviews": res["all"]["n_interviews"], "n_companies": res["all"]["n_companies"]}}
    for key, (kind, val) in segments(kb).items():
        s = score(kb, w, seg_filter(key))["all"]
        segs[key] = {"label": val, "kind": kind, "pains": s["pains"], "n_interviews": s["n_interviews"],
                     "n_companies": s["n_companies"]}
    gp = gaps(kb, res)
    data = {"kb": kb, "segments": segs, "hypotheses": res["hypotheses"], "gaps": gp, "weights": w,
            "built": now(), "version": VERSION}
    with open(TEMPLATE, encoding="utf-8") as handle:
        tpl = handle.read()
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = tpl.replace("/*__DATA__*/null", blob)
    with open(os.path.join(OUTPUT, "pain-radar.html"), "w", encoding="utf-8") as handle:
        handle.write(html)
    write_md(kb, res, gp)
    print(f"built: {OUTPUT}/pain-radar.html, {OUTPUT}/radar.md, {OUTPUT}/next-interviews.md")


def write_md(kb: dict, res: dict, gp: list) -> None:
    pains = {p["id"]: p for p in kb["pains"]}
    r_all = res["all"]
    last = kb["meta"].get("last_ranks", {})
    L = [f"# Pain Radar — {kb['meta']['project']}", "",
         f"Round {kb['meta']['round']} · {r_all['n_interviews']} interviews · {r_all['n_companies']} companies · "
         f"built {now()[:16].replace('T', ' ')}", ""]
    if kb["meta"].get("goal"):
        L += [f"**Question:** {kb['meta']['goal']}", ""]
    L += ["## Ranking", "",
          "Score = weighted companies × (0.5 + 0.5 × radar/10). One vote per company; spontaneous episodes weigh "
          "most. Ranks within 10% are a tie (≈).", "",
          "| Rank | Pain | Companies | Weighted | Radar /10 | Int | Freq | Work | Reach | Pay | Counter | Verdict |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    dot = {0: "○", 1: "◐", 2: "●"}
    for pid, r in sorted(r_all["pains"].items(), key=lambda kv: (kv[1]["rank"], kv[0])):
        mv = ""
        if pid in last:
            d = last[pid] - r["rank"]
            mv = f" ▲{d}" if d > 0 else f" ▼{-d}" if d < 0 else ""
        elif kb["meta"]["round"] > 1:
            mv = " new"
        d_ = r["dims"]
        L.append(f"| {'≈' if r['tie'] else ''}{r['rank']}{mv} | {pid} · {pains[pid]['label']} | {r['companies']} | "
                 f"{r['weighted']} | {r['radar']} | {dot[d_['intensity']]} | {dot[d_['frequency']]} | "
                 f"{dot[d_['workaround']]} | {dot[d_['reach']]} | {dot[d_['payment']]} | {r['counter']} | "
                 f"{r['verdict']} |")
    L += ["", "● strong · ◐ some · ○ none", "", "## Hypotheses", ""]
    for h in kb["hypotheses"]:
        s = res["hypotheses"][h["id"]]
        L.append(f"- **{h['id']} — {s['status']}** (+{s['supports']} / −{s['weakens']} companies): {h['statement']}"
                 + (f" · Kill if: {h['kill_if']}" if h.get("kill_if") else ""))
    with open(os.path.join(OUTPUT, "radar.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(L) + "\n")
    G = [f"# Next interviews — {kb['meta']['project']}", "",
         "The loop: interview → pain cards → radar → gaps → next interviews. Each block closes one gap.", ""]
    for g in gp:
        G += [f"## {g['pain']} · {g['label']} ({g['verdict']})", ""]
        if g["who"]:
            G.append("**Who to find:** " + "; ".join(g["who"]) + ".")
        if g["questions"]:
            G += ["", "**Ask (past facts only, never our idea):**"] + [f"- {q}" for q in g["questions"]]
        G.append("")
    open_h = [h for h in kb["hypotheses"] if res["hypotheses"][h["id"]]["status"] == "open"]
    if open_h:
        G += ["## Open hypotheses", ""] + [f"- {h['id']}: {h['statement']}"
                                            + (f" — kill if: {h['kill_if']}" if h.get("kill_if") else "")
                                            for h in open_h]
    with open(os.path.join(OUTPUT, "next-interviews.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(G) + "\n")


def cmd_render(args) -> None:
    render(load_kb(), load_weights())


def main() -> None:
    ap = argparse.ArgumentParser(prog="radar_tool")
    ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("init")
    a.add_argument("--project", required=True)
    a.add_argument("--goal")
    a.add_argument("--language")
    a.set_defaults(fn=cmd_init)
    sub.add_parser("context").set_defaults(fn=cmd_context)
    m = sub.add_parser("merge")
    m.add_argument("batch")
    m.set_defaults(fn=cmd_merge)
    c = sub.add_parser("check")
    c.add_argument("batch")
    c.set_defaults(fn=cmd_check)
    sub.add_parser("render").set_defaults(fn=cmd_render)
    h = sub.add_parser("hypothesis")
    h.add_argument("--statement", required=True)
    h.add_argument("--kill-if", dest="kill_if")
    h.add_argument("--kind", default="problem")
    h.set_defaults(fn=cmd_hypothesis)
    args = ap.parse_args()
    try:
        args.fn(args)
    except RadarError as exc:
        print("error:", exc)
        sys.exit(2)


if __name__ == "__main__":
    main()
