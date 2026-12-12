# hl7v2-conformance

Cross-parser conformance tests for HL7 Version 2 messages in the traditional "pipe and hat"
encoding (ER7), checked against the encoding rules of HL7 v2 Chapter 2 (delimiters from MSH-1/MSH-2, segment
terminator, repetitions/components/subcomponents, escape sequences, the null value).


Results page: https://frostbyrne.github.io/hl7v2-conformance/ · Scores: [`results/SUMMARY.md`](results/SUMMARY.md) · Reports filed: [`OUTREACH.md`](OUTREACH.md)

## Upstream fixes

- **FastHL7**: unknown/odd escape sequences fixed and **released in 11.1.0** ([1e0ffd7](https://github.com/wokket/FastHL7/commit/1e0ffd75306581621054e05be72c5e0321c3bd9a), [#57](https://github.com/wokket/FastHL7/issues/57)); the matrix now runs 11.1.0 (204 → 222 of 222 valid cases).
- **panates hl7v2**: `\P\` and escape round-trip fixes **released in 2.4.0** ([#104](https://github.com/panates/node-hl7v2/issues/104)); the matrix now runs 2.4.1 (193 → 215 of 222 valid cases).
- **nHapi**: `\P\` decoding and escape-going-live on encode fixed in [#945](https://github.com/nHapiNET/nHapi/pull/945) (merged; awaiting a release) ([#942](https://github.com/nHapiNET/nHapi/issues/942)).
- **rust-hl7**: escape decoding fixed and **released in 0.6.0** ([5fe8a06](https://github.com/wokket/rust-hl7/commit/5fe8a06d), [#48](https://github.com/wokket/rust-hl7/issues/48)); the matrix now runs 0.6.0 (183 → 208 of 222 valid cases).

## Verified findings (2026-12-10)

Each was reproduced with a standalone script against the library's latest release; documented behaviour and the version-dependent
`\P\` escape are kept apart.

- **HAPI v2 2.6.0**: `PipeParser.encode` leaves a backslash followed by `. C M X Z` unescaped and copies raw delimiters, so a parsed
  path such as `C:\MYDOCU~1\ECG.pdf` comes back split into repetitions. Not filed (AI policy of the sibling project); see `OUTREACH.md`.
- **nHapi**: escaped escape sequences become live sequences on encode; `\P\` decoded as the letter P ([#942](https://github.com/nHapiNET/nHapi/issues/942)).
- **redox-hl7-v2**: sequential unescape (`\E\F\E\` decodes to a raw field separator); a non-default escape character is ignored ([#16](https://github.com/RedoxEngine/redox-hl7-v2/issues/16)).
- **hl7-parser (Rust)**: a segment with no fields truncates the rest of the message; the builder double-escapes; a 5-char MSH-2 shifts MSH fields ([#2](https://github.com/hamaluik/hl7-parser/issues/2)).
- **panates hl7v2**, **rust-hl7**, **simple-hl7**, **Medplum** and **hl7apy**: escaping, delimiter and round-trip defects, listed in `OUTREACH.md`.

> This repository was built by an AI agent (Claude, by Anthropic) working for the repository owner. The oracle, the
> corpus, the runners and the analysis are machine-written and may contain mistakes. Every number links back to raw
> per-case output in `results/`; please check a result there before relying on it, and open an issue if a runner
> calls a library the wrong way.

## What is here

| path | what |
|---|---|
| `oracle/er7.py`, `oracle/RULES.md` | reference ER7 parser/encoder; every rule cited to a Chapter 2 section |
| `corpus/build.py` → `corpus/cases.jsonl`, `corpus/msg/*.hl7` | ORU^R01 lab results and ADT^A01 messages with targeted edge cases; expected values per target path and expected round-trip text |
| `runners/` | one runner per library, each using the library's documented API (`runners/manifest.json`) |
| `.github/workflows/run.yml`, `ci/run.sh` | runs every runner on GitHub Actions (at most 2 jobs at a time) |
| `score.py`, `COMPARE.md` | scoring against the oracle and the comparison rules |
| `results/<date>/` | raw runner output, `scores.json`, `details.csv`, `matrix.csv`, `SUMMARY.md` |

## Corpus

Cases are written in several delimiter sets (`MSH|^~\&`, `MSH|^~\&#`, `MSH|!@$%^`, `MSH*^~\&`, `MSH|^~\`, `MSH|^~`):
lab values containing `& ^ ~ | \`, data that looks like an escape sequence (`\E\F\E\`), `\F\ \S\ \T\ \R\ \E\ \P\`,
`\Xhh\` hex (ASCII, CRLF, UTF-8 bytes), `\.br\` and other FT formatting codes, `\H\`/`\N\`, `\Z..\`, `\C..\`,
unknown and malformed sequences, `""` null versus empty, trailing empty fields/components/repetitions/subcomponents,
30 repeated OBX, NTE free text, Z-segments, an 80 000-character field, UTF-8 names (Latin, Greek, CJK, astral), LF and
CRLF terminators (policy cases), and invalid messages (bad MSH-2, bad segment IDs, empty segments).

Each finding is classed **S1** (silently wrong value at a target path), **S2** (round-trip corruption), **S3**
(crash/rejection of a valid message) or **S4** (accepts an invalid message). Behaviour a library documents, or that
follows from it having no unescape function, is reported as *by design*, separately.

## First results (2026-12-10, [`results/SUMMARY.md`](results/SUMMARY.md))

| library | lang | version | valid cases passed | S1 cases (excl. by design) | S2 cases | S3 cases | invalid accepted (S4) |
|---|---|---|---|---|---|---|---|
| FastHL7 (FastHl7) | C# | 11.1.0 | **222/222** | 0 (0) | n/a (no encoder) | 0 | 9/10 |
| FastHL7, fix commit [1e0ffd7](https://github.com/wokket/FastHL7/commit/1e0ffd75306581621054e05be72c5e0321c3bd9a) (built from source; superseded by 11.1.0) | C# | 11.0.0+1e0ffd7 | **222/222** | 0 (0) | n/a (no encoder) | 0 | 9/10 |
| node-hl7-client | JavaScript | 4.2.0 | 199/222 | 23 (23) | 0 | 0 | 9/10 |
| python-hl7 (hl7) | Python | 0.6.0 | 197/222 | 25 (2) | 0 | 0 | 7/10 |
| nHapi | C# | 3.2.4 | 196/222 | 14 (14) | 23 | 3 | 3/10 |
| HAPI v2 (ca.uhn.hapi) | Java | 2.6.0 | 194/222 | 14 (14) | 25 | 3 | 4/10 |
| hl7v2 (panates/node-hl7v2) | JavaScript | 2.4.1 | 215/222 | 0 (0) | 7 | 0 | 9/10 |
| rust-hl7 (rusthl7 crate) | Rust | 0.6.0 | 208/222 | 14 (14) | 0 | 0 | 9/10 |
| @redox-opensource/redox-hl7-v2 | JavaScript | 2.0.0 | 157/222 | 50 (42) | 65 | 0 | 8/10 |
| @medplum/core Hl7Message | TypeScript | 5.2.18 | 100/222 | 122 (4) | 0 | 0 | 9/10 |
| github.com/lenaten/hl7 | Go | v0.0.0-20181009090854-63 | 68/222 | 150 (99) | 0 | 4 | 9/10 |
| hl7apy | Python | 1.3.5 | 63/222 | 118 (0) | 54 | 3 | 4/10 |
| hl7-standard | JavaScript | 1.0.4 | 47/222 | 174 (108) | 112 | 0 | 7/10 |
| simple-hl7 | JavaScript | 3.3.0 | 46/222 | 176 (112) | 111 | 0 | 10/10 |
| hl7-parser (Rust crate) | Rust | 0.3.0 | 34/222 | 131 (131) | 181 | 0 | 9/10 |

Counts are cases out of 222 valid, 32 policy and 10 invalid cases; a case can be in several classes. "excl. by design"
leaves out raw escaped values from libraries that have no unescape function, and other documented behaviour
(`runners/manifest.json`). Clusters that look like real defects (each checked against the library's own output in
`results/2026-12-10/details.csv`; none reported upstream yet):

* `\P\` (the truncation-character escape, defined from v2.8) is decoded as the letter `P` by HAPI 2.6.0, nHapi 3.2.4
  hl7v2 2.3.6 and FastHL7 11.0.0, left encoded by node-hl7-client and redox-hl7-v2, and garbled by rust-hl7 0.5.0 (`f\P\g` read `ff\Pg`; 0.6.0 keeps it as written), so in a v2.8 message with
  `MSH|^~\&#` the value `abcde\P\` reads `abcdeP` instead of `abcde#`.
* Re-encoding turns literal text that looks like an escape sequence into a real one: HAPI, nHapi and hl7v2 read
  `\E\X41\E\` correctly as the text `\X41\` but write it back unescaped, so it re-reads as `A`; hl7v2 also writes a
  decoded `\X0D0A\` as a raw CR LF, which splits the segment. hl7apy and redox-hl7-v2 do the opposite (`\X41\` becomes
  `\E\X41\E\` on output).
* redox-hl7-v2 unescapes with fixed `\F\ \S\ \R\ \T\ \E\` replacements in sequence, so `\E\F\E\` (the text `\F\`)
  becomes `\E|E\`, and with a non-default escape character nothing is unescaped.
* hl7-parser 0.3.0 (Rust) mis-reads a five-character MSH-2 (every MSH field after it shifts by one) and its
  `MessageBuilder::from(&message)` escapes already-escaped text again (`A\T\B` is written `A\E\T\E\B`).
* hl7-standard and simple-hl7 ignore MSH-1/MSH-2 and always split on `|^~\&`; lenaten/hl7 (Go) slices UTF-8 by
  character count (`Müller` reads `Müll`) and keeps the CR in a segment's last field.
* MSH-2 itself: node-hl7-client returns `""` for `MSH.2`; @medplum/core reads only four encoding characters
  (`^~\&#` reads `^~\&`); python-hl7 splits on `&` even when MSH-2 declares no subcomponent separator (`MSH|^~\`).
* (Fixed upstream, released in 11.1.0, #57.) FastHL7 11.0.0's `Unescape` drops the escape characters around any sequence it does not decode, instead of keeping
  the sequence: `\.sp2\` reads `.sp2`, `\.in+4\` reads `.in+4`, `\C2842\` reads `C2842`, `\P\` reads `P` (its
  documentation only promises that `\H\`, `\N\` and `\Z..\` are kept). On policy cases it reads `\X414\` as `A`,
  `\x41\` as `x41`, an unterminated `\F` as `F`, and throws `IndexOutOfRangeException` on an empty sequence (`a\\b`).
  It has no encoder, so it has no round-trip score.
* HAPI, nHapi and hl7apy reject the 2- and 3-character MSH-2 that v2.5.1 allows (Figure 2-1).

## Libraries

See `runners/manifest.json` for versions, the API each runner calls, and libraries that were not run (with reasons).

## Running

    python3 corpus/build.py            # regenerate the corpus (asserts it against the oracle)
    gh workflow run run.yml            # run all runners on Actions; download the 'scored' artifact
    python3 score.py <raw dir> <out>   # score runner outputs locally

## License

MIT (`LICENSE`). HL7 and Health Level Seven are trademarks of Health Level Seven International. Rule quotations in
`oracle/RULES.md` are short excerpts for citation.
