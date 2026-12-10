# How results are compared

Everything here is implemented in `score.py`, using the reference parser `oracle/er7.py` (rules: `oracle/RULES.md`).

## What each runner reports

Every runner reads `corpus/cases.jsonl` and writes one JSON line per case:
`{id, runner, ok, phase, values: {path: string|null}, path_errors, unsupported, roundtrip, roundtrip_unsupported, error, ms}`.

* `ok=false` means the library raised while parsing (`phase`: `parse`, `timeout`, `panic`).
* `values` holds, for each target path of the case, the value the library's own accessor returns, passed through
  the library's own unescape function when it has one and the accessor does not already decode. `null` means the
  segment is absent or the accessor raised (`path_errors` then says why).
* `unsupported` lists paths the library has no accessor for (e.g. hl7-standard does not store MSH-1); they are skipped.
* `roundtrip` is the library's own re-encoding of the parsed message. Libraries with no encoder for a parsed
  message set `roundtrip_unsupported`; their round trip is not scored.

## Paths

A path is `SEG(occurrence)-field(repetition).component.subcomponent`, all 1-based, e.g. `OBX(2)-5(1).1.1` is the
first subcomponent of the first component of the first repetition of OBX-5 in the second OBX segment. MSH-1 is the
field separator and MSH-2 the encoding characters (HL7 numbering). Every target path is a leaf, so a library that
returns a whole component or field for a leaf query is reading the wrong thing.

## Value comparison (S1)

The oracle's value is the subcomponent's raw text with escape sequences decoded (RULES.md R10-R17): delimiter
escapes always decoded; `\Xhh\` decoded; formatting, highlighting, local and character-set escapes kept as written;
unknown and malformed sequences kept as written. A value matches if it equals that, or one of the named alternatives
the case lists (`accept`): hex kept raw, `\.br\` rendered as LF / CRLF / CR, `\H\`/`\N\` removed, and a few
case-specific ones; and, for any value, the value with trailing spaces removed (ST: "trailing blanks optional",
TX: "trailing spaces should be removed", RULES.md R22). `null` and `""` both mean "absent" and match an absent element.

A non-matching value is an S1 finding with a reason: `raw-escaped` (the value is the undecoded ER7 text),
`null-collapsed` (the HL7 null `""` came back empty), `missing`/`empty` (nothing returned), `truncated`,
`extra-text`, `wrong`, `accessor-error`.

## Round trip (S2)

The library's output is parsed by the oracle (CR terminators; if that fails, leniently with LF/CRLF) and compared with
the oracle's parse of the input, field by field, after (a) dropping trailing empty repetitions, components,
subcomponents and fields (the sender rules say not to send them, R20), (b) decoding escape sequences with each
message's own delimiters, so `\T\` and a re-chosen delimiter set compare equal. MSH-1 and MSH-2 are compared through
the data they delimit, not as text. Reasons: `data` (a value changed, moved or was dropped), `escape-form` (equal only
after also rendering `\.br\` and removing `\H\`/`\N\`), `unparseable`, `terminator-only` (segments end with LF/CRLF
for a CR input; for an LF/CRLF input, keeping the input's terminator is not a finding).

## Policy-divergent (P)

Policy cases are messages the standard does not fully define: LF or CRLF segment terminators (R1 says CR, always),
no CR after the last segment, and escape sequences that are malformed or undefined for the message's version
(`\Q\`, `\\`, lower-case `\x41\`, odd-length hex, a lone escape character, `\P\` in a v2.5.1 message). A library may
reject them (`policy-reject`). If it reads one differently from the oracle's lenient reading (e.g. an LF message read
as a single MSH segment, the literal reading of R1), the value and round-trip differences are reported as class `P`
(informational), not S1/S2. SUMMARY.md has a table of how each library reads each kind of policy case.

## S3 and S4

S3: `ok=false` on a valid case, an encode exception, a timeout (20 s per case) or no output line. S4: `ok=true` on an
invalid case (the oracle's reason is in `detail`). For *policy* cases (LF/CRLF terminators, no final CR, malformed
escapes) a rejection is `policy-reject` and not a finding; if the library accepts the message, its values are
compared with the lenient reading.

## By design

`runners/manifest.json` lists, per library, behaviours the library documents (or, for "no unescape API", has by
construction). Findings matching them are kept in `details.csv` with the note in `by_design`, and the summary table
reports counts with and without them.
