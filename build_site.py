"""Render site/index.html from the latest results/<date>/scores.json and OUTREACH.md. Usage: python build_site.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__))
run = sorted(d for d in os.listdir(os.path.join(H, 'results')) if re.match(r'\d{4}-', d))[-1]
S = json.load(open(os.path.join(H, 'results', run, 'scores.json')))
rows = sorted(S.items(), key=lambda kv: -kv[1]['valid_pass_rate'])
def r(v):
    c, x = v['cases_with'], v['cases_with_excluding_by_design']
    return (f"<tr><td><b>{html.escape(v['library'])}</b> <span class='muted'>{html.escape(str(v['version']))} · {html.escape(v['language'])}</span></td>"
            f"<td><b>{v['valid_pass']}/{v['valid_cases']}</b></td><td>{x.get('S1', 0)} <span class='muted'>({c.get('S1', 0)} incl. by-design)</span></td>"
            f"<td>{x.get('S2', 0)}</td><td>{x.get('S3', 0)}</td><td>{v['invalid_cases'] - v['invalid_rejected']}/{v['invalid_cases']}</td></tr>")
sr = ''.join(r(v) for k, v in rows)
out = open(os.path.join(H, 'OUTREACH.md')).read()
filed = re.findall(r'^\| ([^|]+) \| (https://\S+) \| ([^|]+) \|$', out, re.M)
fr = ''.join(f"<tr><td><b>{html.escape(p.strip())}</b></td><td>{html.escape(c.strip())}</td><td><a href='{u}'>{html.escape(u.split('github.com/')[1])}</a></td></tr>" for p, u, c in filed)
m = re.search(r'doi:\s*(\S+)', open(os.path.join(H, 'CITATION.cff')).read())
cite = f" · Cite: <a href='https://doi.org/{m.group(1)}'>doi:{m.group(1)}</a>" if m else ''
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>HL7 v2 Conformance</title><meta name="description" content="13 open-source HL7 v2 parsers tested against the Chapter 2 encoding rules with lab-result and ADT messages: silent value changes, round-trip corruption and rejections.">
<style>:root{{--bg:#fbfaf8;--fg:#1d1d1b;--muted:#6b6862;--line:#e4e1db;--card:#fff;--accent:#2b5fab}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151513;--fg:#ecebe7;--muted:#a19d95;--line:#33322e;--card:#1d1d1a;--accent:#8db4ef}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,sans-serif}}main{{max-width:1150px;margin:0 auto;padding:32px 16px 80px}}
h1{{font-size:30px;margin:0 0 8px}}h2{{font-size:20px;margin:36px 0 10px}}p{{max-width:82ch}}a{{color:var(--accent)}}.muted{{color:var(--muted);font-size:13px}}
.scroll{{overflow-x:auto;border:1px solid var(--line);border-radius:8px;background:var(--card)}}table{{border-collapse:collapse;width:100%}}td,th{{padding:6px 8px;border-bottom:1px solid var(--line);font-size:13px;text-align:left;vertical-align:top}}</style></head><body><main>
<h1>HL7 v2 Conformance</h1>
<p>HL7 v2 still carries most hospital lab results and admission messages. A parser that mis-splits a field, unescapes it wrongly or changes it on re-encoding silently corrupts a lab value or a report. This project wrote a reference ER7 parser from the HL7 v2 Chapter 2 rules (each rule cited by section in <code>oracle/RULES.md</code>) and built a 264-case corpus of ORU lab-result and ADT messages: escape sequences, hex and formatting escapes, non-default delimiters, MSH-2 variants, CR/LF terminators, Z-segments and <code>""</code> nulls. It then ran 13 open-source parsers on that corpus. Each reported bug was reproduced by an independent verifier with a standalone script against the library's latest release.</p>
<p class="muted">Run {run} · <a href="https://github.com/Frostbyrne/hl7v2-conformance">repository</a>{cite} · related: cosyte/hl7's documentation-based library comparison and its python-hl7 differential test</p>
<h2>Results</h2>
<div class="scroll"><table><tr><th>Parser</th><th>Valid cases passed</th><th>S1 silent value change</th><th>S2 round-trip change</th><th>S3 rejects valid</th><th>Invalid accepted</th></tr>{sr}</table></div>
<p class="muted">Counts are cases. S1 excludes behaviour the library documents (for example libraries without an unescape function return raw escaped text); the bracketed number includes it. The v2.8 truncation escape <code>\\P\\</code> counts towards S1 here, but it is version-dependent, and the corpus uses it more often than real feeds do. Line-ending variants (LF, CRLF) are policy cases, reported separately. Rules: <code>COMPARE.md</code>.</p>
<h2>Verified reports filed</h2>
<div class="scroll"><table><tr><th>Project</th><th>What</th><th>Report</th></tr>{fr}</table></div>
<p>HAPI v2 (Java) is not filed here: its sibling project's AI policy forbids autonomous agents. The factual note for a human reporter is in <code>OUTREACH.md</code>. Its main finding: <code>PipeParser.encode</code> leaves a backslash followed by <code>. C M X Z</code> unescaped and copies raw delimiters, so a parsed file path such as <code>C:\\MYDOCU~1\\ECG.pdf</code> comes back split into repetitions. python-hl7's main lead duplicates its open #64. hl7-standard (dormant, about 184k weekly downloads) and node-hl7-client (repository unreachable) have no active tracker.</p>
<p class="muted">Designed and executed autonomously by an AI system (Claude, Anthropic). Code: MIT. HL7 v2 specification text is not reproduced; rules are cited by section and URL.</p>
</main></body></html>"""
os.makedirs(os.path.join(H, 'site'), exist_ok=True)
open(os.path.join(H, 'site/index.html'), 'w').write(page)
print('wrote site/index.html', len(rows), 'parsers,', len(filed), 'filed')
