#!/usr/bin/env python3
"""Score runner outputs against the oracle's expectations in corpus/cases.jsonl.

    python3 -I score.py <raw dir with <runner>.jsonl files> <out dir>

Writes to <out dir>:
  scores.json   per-runner counts (the numbers behind SUMMARY.md)
  details.csv   one row per (runner, case, finding) that is not a pass: class, reason, path, expected, got
  matrix.csv    one row per case, one column per runner: pass | S1 | S2 | S3 | S4 | policy-reject | - (no output)
  SUMMARY.md    scores table and disagreement clusters
Classes (COMPARE.md):
  S1  a silently wrong value at a target path (mis-split, wrong unescape, dropped data)
  S2  round-trip corruption (re-encoded message does not carry the same data)
  S3  crash or rejection of a valid message (parse error, encode error, timeout, no output)
  S4  accepts an invalid message
A finding the runner's library documents as its behaviour is marked by_design (runners/manifest.json).
"""
import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "oracle"))
import er7  # noqa: E402

SEVERITY = {"S3": 4, "S1": 3, "S2": 2, "S4": 1, "P": 0}


def load_cases():
    with open(os.path.join(HERE, "corpus", "cases.jsonl"), encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def load_manifest():
    with open(os.path.join(HERE, "runners", "manifest.json"), encoding="utf-8") as fh:
        return json.load(fh)


def term_policy(c):
    return "strict" if c["terminator"] == "CR" else "lenient"


# ---------------------------------------------------------------------------------------------------------------------
# values


def classify_value(p, got):
    """-> None (match) | ('alt', name) | ('S1', reason)."""
    exp = p["expected"]
    if exp == '""' and got in (None, ""):
        return ("S1", "null-collapsed")
    if got is None:
        got_n = ""
        if exp != "":
            return ("S1", "missing")
    else:
        got_n = got
    if got_n == exp:
        return None
    for name, v in (p.get("accept") or {}).items():
        if got_n == v:
            return ("alt", name)
    if exp == '""' and got_n == "":
        return ("S1", "null-collapsed")
    if got_n == p["raw"] and p["raw"] != exp:
        return ("S1", "raw-escaped")
    if got_n == "" and exp != "":
        return ("S1", "empty")
    if exp.startswith(got_n):
        return ("S1", "truncated")
    if got_n.startswith(exp):
        return ("S1", "extra-text")
    return ("S1", "wrong")


# ---------------------------------------------------------------------------------------------------------------------
# round trip


def _decoder(m, render=False):
    d = m.delimiters

    def dec(raw):
        v = er7.unescape(raw, d, m.charset, "decode")
        if render and d.escape:
            e = d.escape
            v = re.sub(re.escape(e) + r"\.br" + re.escape(e), "\n", v)
            v = v.replace(f"{e}H{e}", "").replace(f"{e}N{e}", "")
            v = v.replace("\r\n", "\n").replace("\r", "\n")
        return v
    return dec


def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            if x[0] != y[0]:
                return f"segment {i + 1}: {x[0]} vs {y[0]}"
            for j, (f1, f2) in enumerate(zip(x[1], y[1])):
                if f1 != f2:
                    fn = j + (3 if x[0] == "MSH" else 1)
                    return f"{x[0]}-{fn}: {json.dumps(f1, ensure_ascii=False)[:120]} vs {json.dumps(f2, ensure_ascii=False)[:120]}"
            return f"{x[0]}: {len(x[1])} vs {len(y[1])} fields"
    return f"{len(a)} vs {len(b)} segments"


def classify_roundtrip(c, rt):
    """-> (None | 'S2', reason, detail)."""
    if rt is None:
        return "S2", "no-roundtrip", ""
    m1 = er7.parse(c["message"], term_policy(c))
    tag = None
    try:
        m2 = er7.parse(rt, "strict")
    except er7.ER7Error:
        try:
            m2 = er7.parse(rt, "lenient")
            tag = "terminator"
        except er7.ER7Error as e:
            return "S2", "unparseable", str(e)
    s1 = er7.structure(m1, _decoder(m1))
    s2 = er7.structure(m2, _decoder(m2))
    note = "delimiters-changed" if m1.delimiters != m2.delimiters else ""
    if s1 == s2:
        if tag and c["terminator"] != "CR":
            return None, "kept-input-terminator", ""
        if tag:
            return "S2", "terminator-only", "segments end with LF/CRLF instead of CR"
        return None, note, ""
    if er7.structure(m1, _decoder(m1, True)) == er7.structure(m2, _decoder(m2, True)):
        return "S2", "escape-form" + ("+terminator" if tag else ""), first_diff(s1, s2)
    return "S2", "data" + ("+terminator" if tag else ""), first_diff(s1, s2)


# ---------------------------------------------------------------------------------------------------------------------


def by_design(manifest_entry, f):
    for rule in manifest_entry.get("by_design", []):
        if rule.get("class") and rule["class"] != f["class"]:
            continue
        if rule.get("reason") and not re.fullmatch(rule["reason"], f["reason"].split(":")[0]):
            continue
        if rule.get("category") and not re.fullmatch(rule["category"], f["category"]):
            continue
        if rule.get("case") and not re.fullmatch(rule["case"], f["case"]):
            continue
        if rule.get("got") and not re.search(rule["got"], f.get("got") or ""):
            continue
        if rule.get("expected") and not re.search(rule["expected"], f.get("expected") or ""):
            continue
        return rule.get("note", "by design")
    return ""


def escape_char(c):
    if c["kind"] == "invalid":
        return None
    try:
        return er7.read_delimiters(c["message"])[0].escape
    except er7.ER7Error:
        return None


def score_runner(name, cases, outs, manifest_entry):
    findings, status = [], {}
    alts = collections.Counter()
    for c in cases:
        r = outs.get(c["id"])
        fs = []

        def add(cls, reason, path="", expected="", got="", detail=""):
            fs.append(dict(runner=name, case=c["id"], kind=c["kind"], category=c["category"], cls=cls, reason=reason,
                           path=path, expected=expected, got=got, detail=detail))
        if c["kind"] == "invalid":
            if r is None:
                add("S3", "no-output")
            elif r.get("ok"):
                add("S4", "accepted", detail=c.get("oracle_error", ""))
        elif r is None:
            add("S3", "no-output")
        elif not r.get("ok"):
            if c["kind"] == "policy":
                status[c["id"]] = "policy-reject"
            else:
                add("S3", "timeout" if r.get("phase") == "timeout" else "rejected", detail=(r.get("error") or "")[:300])
        else:
            vals = r.get("values") or {}
            unsupported = set(r.get("unsupported") or [])
            for p in c["paths"]:
                if p["path"] in unsupported:  # the library has no accessor for this path (runner says so)
                    continue
                got = vals.get(p["path"])
                k = classify_value(p, got)
                if k is None:
                    continue
                if k[0] == "alt":
                    alts[k[1]] += 1
                    continue
                err = (r.get("path_errors") or {}).get(p["path"], "")
                reason = k[1] if not err else "accessor-error"
                e = c.get("escape_char")
                if e and f"{e}P{e}" in p["raw"] and not err:
                    reason += ":P-escape"  # the value holds \P\ (v2.8+ truncation character escape)
                add("S1", reason, p["path"], p["expected"], got, err)
            if r.get("roundtrip_unsupported"):  # the library has no encoder for a parsed message
                pass
            elif r.get("phase") == "encode":
                add("S3", "encode-error", detail=(r.get("error") or "")[:300])
            else:
                cls, reason, detail = classify_roundtrip(c, r.get("roundtrip"))
                if cls:
                    add(cls, reason, detail=detail)
        for f in fs:
            f["class"] = f.pop("cls")
            if c["kind"] == "policy" and f["class"] in ("S1", "S2"):
                # policy cases (LF/CRLF terminators, no final CR, malformed or undefined escape sequences): the
                # standard does not define the lenient reading the oracle uses, so a different reading is reported
                # as policy-divergent (P), not as S1/S2
                f["class"] = "P"
            f["by_design"] = by_design(manifest_entry, f)
        findings.extend(fs)
        if c["id"] not in status:
            if fs:
                status[c["id"]] = max((f["class"] for f in fs), key=lambda x: SEVERITY[x])
            else:
                status[c["id"]] = "pass"
    return findings, status, alts


def main():
    raw_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    cases = load_cases()
    for c in cases:
        c["escape_char"] = escape_char(c)
    manifest = load_manifest()
    runners = sorted(f[:-6] for f in os.listdir(raw_dir) if f.endswith(".jsonl"))
    all_findings, scores, matrix = [], {}, {}
    for name in runners:
        if name.startswith("_"):
            continue
        outs = {}
        with open(os.path.join(raw_dir, name + ".jsonl"), encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    o = json.loads(line)
                    outs[o["id"]] = o
        me = manifest.get(name, {})
        findings, status, alts = score_runner(name, cases, outs, me)
        all_findings.extend(findings)
        matrix[name] = status
        by_kind = collections.Counter()
        for c in cases:
            by_kind[(c["kind"], status[c["id"]])] += 1
        n_valid = sum(1 for c in cases if c["kind"] == "valid")
        n_policy = sum(1 for c in cases if c["kind"] == "policy")
        n_invalid = sum(1 for c in cases if c["kind"] == "invalid")
        cls_cases = collections.Counter()
        cls_cases_bug = collections.Counter()
        seen = set()
        for f in findings:
            key = (f["case"], f["class"])
            if key in seen:
                continue
            seen.add(key)
            cls_cases[f["class"]] += 1
        seen = set()
        for f in findings:
            key = (f["case"], f["class"])
            if f["by_design"] or key in seen:
                continue
            seen.add(key)
            cls_cases_bug[f["class"]] += 1
        s1_paths = sum(1 for f in findings if f["class"] == "S1")
        n_paths = sum(len(c["paths"]) for c in cases if c["kind"] != "invalid")
        valid_pass = by_kind[("valid", "pass")]
        design_cases = len({f["case"] for f in findings if f["by_design"]})
        clean_cases = sum(1 for c in cases if c["kind"] != "invalid" and status[c["id"]] != "pass"
                          and all(f["by_design"] for f in findings if f["case"] == c["id"]))
        scores[name] = dict(
            library=me.get("library", name), version=me.get("version", ""), language=me.get("language", ""),
            valid_cases=n_valid, valid_pass=valid_pass, valid_pass_rate=round(valid_pass / n_valid, 4) if n_valid else None,
            policy_cases=n_policy, policy_pass=by_kind[("policy", "pass")], policy_reject=by_kind[("policy", "policy-reject")],
            invalid_cases=n_invalid, invalid_rejected=by_kind[("invalid", "pass")],
            cases_with=dict(cls_cases), cases_with_excluding_by_design=dict(cls_cases_bug),
            s1_paths=s1_paths, paths=n_paths, cases_only_by_design=clean_cases, cases_with_by_design=design_cases,
            accepted_alternatives=dict(alts),
            ran=len(outs))
    with open(os.path.join(out_dir, "scores.json"), "w", encoding="utf-8") as fh:
        json.dump(scores, fh, indent=1)
    cols = ["runner", "case", "kind", "category", "class", "reason", "path", "expected", "got", "detail", "by_design"]
    with open(os.path.join(out_dir, "details.csv"), "w", newline="", encoding="utf-8", errors="backslashreplace") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for f in all_findings:
            row = {k: f.get(k, "") for k in cols}
            for k in ("expected", "got"):
                v = row[k]
                if v is None:
                    row[k] = "<null>"
                elif len(v) > 300:
                    row[k] = v[:300] + f"...[{len(v)} chars]"
            w.writerow(row)
    with open(os.path.join(out_dir, "matrix.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["case", "kind", "category"] + runners)
        for c in cases:
            w.writerow([c["id"], c["kind"], c["category"]] + [matrix[n].get(c["id"], "-") for n in runners])
    write_summary(out_dir, cases, scores, all_findings, runners, matrix)


def esc(s, n=80):
    s = "" if s is None else str(s)
    s = s.replace("\r", "\\r").replace("\n", "\\n").replace("|", "\\|")
    return s if len(s) <= n else s[:n] + "…"


def write_summary(out_dir, cases, scores, findings, runners, matrix):
    L = ["# Summary", "",
         f"{len(cases)} cases: {sum(c['kind'] == 'valid' for c in cases)} valid, "
         f"{sum(c['kind'] == 'policy' for c in cases)} policy (LF/CRLF terminators, missing final CR, malformed escapes), "
         f"{sum(c['kind'] == 'invalid' for c in cases)} invalid. Classes: S1 wrong value at a target path, S2 round-trip "
         "corruption, S3 crash/rejection of a valid message, S4 accepts an invalid message. Counts are cases (a case "
         "can be in several classes); 'excl. by design' leaves out findings the library documents as its behaviour.", "",
         "| runner | library | version | valid pass | S1 cases | S2 cases | S3 cases | S4 (invalid accepted) | policy: pass / reject | S1 (excl. by design) | S2 (excl.) | S3 (excl.) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in runners:
        s = scores[n]
        cw, cb = s["cases_with"], s["cases_with_excluding_by_design"]
        L.append(f"| `{n}` | {s['library']} | {s['version']} | {s['valid_pass']}/{s['valid_cases']} "
                 f"| {cw.get('S1', 0)} | {cw.get('S2', 0)} | {cw.get('S3', 0)} | {cw.get('S4', 0)}/{s['invalid_cases']} "
                 f"| {s['policy_pass']} / {s['policy_reject']} of {s['policy_cases']} | {cb.get('S1', 0)} | {cb.get('S2', 0)} | {cb.get('S3', 0)} |")
    byid = {c["id"]: c for c in cases}
    sets = ["std", "std5", "alt", "star", "min3", "min2"]
    L += ["", "## Valid cases passed, by delimiter set", "",
          "`std` = `MSH|^~\\&`, `std5` = `MSH|^~\\&#` (v2.7+ truncation character), `alt` = `MSH|!@$%^` (every encoding "
          "character moved), `star` = `MSH*^~\\&` (non-default field separator), `min3` = `MSH|^~\\`, `min2` = `MSH|^~`.", "",
          "| runner | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
    for n in runners:
        row = []
        for d in sets:
            cs = [c for c in cases if c["kind"] == "valid" and c["delimiters"] == d]
            ok = sum(1 for c in cs if matrix[n].get(c["id"]) == "pass")
            row.append(f"{ok}/{len(cs)}")
        L.append(f"| `{n}` | " + " | ".join(row) + " |")
    L += ["", "## Policy cases: how each library reads them", "",
          "pass = read as the oracle's lenient reading; reject = parse error (allowed); P = read differently (e.g. an LF "
          "message read as one MSH segment, which is the literal reading of 'the segment terminator is always CR').", "",
          "| runner | LF: pass / reject / P | CRLF: pass / reject / P | no final CR | malformed escapes |", "|---|---|---|---|---|"]
    for n in runners:
        def trip(sel):
            cs = [c for c in cases if c["kind"] == "policy" and sel(c)]
            st = [matrix[n].get(c["id"]) for c in cs]
            return f"{st.count('pass')} / {st.count('policy-reject')} / {st.count('P')} of {len(cs)}"
        L.append(f"| `{n}` | {trip(lambda c: c['terminator'] == 'LF')} | {trip(lambda c: c['terminator'] == 'CRLF')} "
                 f"| {trip(lambda c: c['policy'] == 'no-final-terminator')} | {trip(lambda c: c['policy'] == 'malformed-escape')} |")
    cats = sorted({c["category"] for c in cases if c["kind"] != "invalid"})
    L += ["", "## Valid and policy cases passed, by category", "",
          "| runner | " + " | ".join(cats) + " |", "|---|" + "---|" * len(cats)]
    for n in runners:
        row = []
        for cat in cats:
            cs = [c for c in cases if c["kind"] != "invalid" and c["category"] == cat]
            ok = sum(1 for c in cs if matrix[n].get(c["id"]) in ("pass", "policy-reject"))
            row.append(f"{ok}/{len(cs)}")
        L.append(f"| `{n}` | " + " | ".join(row) + " |")
    L += ["", "## Disagreement clusters", "",
          "Grouped by runner, class and reason; the categories and delimiter sets it occurs in, and one example. A "
          "policy-reject (a parser refusing an LF/CRLF or malformed-escape message) is not a finding. Full list: "
          "`details.csv`.", ""]
    groups = collections.defaultdict(list)
    for f in findings:
        groups[(f["runner"], f["class"], f["reason"], bool(f["by_design"]))].append(f)
    for n in runners:
        gs = [(k, v) for k, v in groups.items() if k[0] == n]
        if not gs:
            continue
        L += [f"### {n}", "", "| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |",
              "|---|---|---|---|---|---|---|---|---|"]
        gs.sort(key=lambda kv: (kv[0][3], -SEVERITY[kv[0][1]], -len({f['case'] for f in kv[1]})))
        for (r, cls, reason, bd), fs in gs:
            ncase = len({f["case"] for f in fs})
            cc = collections.Counter(f["category"] for f in {f["case"]: f for f in fs}.values())
            dc = collections.Counter(byid[f["case"]]["delimiters"] for f in {f["case"]: f for f in fs}.values())
            ex = fs[0]
            got = ex["got"] if ex["class"] == "S1" else ex["detail"]
            L.append(f"| {cls} | {reason} | {ncase} | {', '.join(f'{k} {v}' for k, v in cc.most_common(4))} "
                     f"| {', '.join(f'{k} {v}' for k, v in dc.most_common())} | `{ex['case']}` {ex['path']} "
                     f"| `{esc(ex['expected'])}` | `{esc(got)}` | {esc(ex['by_design'], 70)} |")
        L.append("")
    with open(os.path.join(out_dir, "SUMMARY.md"), "w", encoding="utf-8", errors="backslashreplace") as fh:
        fh.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
