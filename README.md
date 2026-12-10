# hl7v2-conformance

**Work in progress.** Cross-parser conformance tests for HL7 Version 2 messages in the traditional "pipe and hat"
encoding (ER7), checked against the encoding rules of HL7 v2 Chapter 2 (delimiters from MSH-1/MSH-2, segment
terminator, repetitions/components/subcomponents, escape sequences, the null value).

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

## Libraries

See `runners/manifest.json` for versions, the API each runner calls, and libraries that were not run (with reasons).

## Running

    python3 corpus/build.py            # regenerate the corpus (asserts it against the oracle)
    gh workflow run run.yml            # run all runners on Actions; download the 'scored' artifact
    python3 score.py <raw dir> <out>   # score runner outputs locally

## License

MIT (`LICENSE`). HL7 and Health Level Seven are trademarks of Health Level Seven International. Rule quotations in
`oracle/RULES.md` are short excerpts for citation.
