# Summary

264 cases: 222 valid, 32 policy (LF/CRLF terminators, missing final CR, malformed escapes), 10 invalid. Classes: S1 wrong value at a target path, S2 round-trip corruption, S3 crash/rejection of a valid message, S4 accepts an invalid message. Counts are cases (a case can be in several classes); 'excl. by design' leaves out findings the library documents as its behaviour.

| runner | library | version | valid pass | S1 cases | S2 cases | S3 cases | S4 (invalid accepted) | policy: pass / reject | S1 (excl. by design) | S2 (excl.) | S3 (excl.) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `fasthl7` | FastHL7 (FastHl7) | 11.0.0 | 204/222 | 18 | 0 | 0 | 9/10 | 24 / 0 of 32 | 18 | 0 | 0 |
| `fasthl7-main` | FastHL7 (FastHl7) | 11.0.0 + 1e0ffd7 (unreleased) | 222/222 | 0 | 0 | 0 | 9/10 | 31 / 0 of 32 | 0 | 0 | 0 |
| `hapi` | HAPI v2 (ca.uhn.hapi) | 2.6.0 | 194/222 | 14 | 25 | 3 | 4/10 | 15 / 0 of 32 | 14 | 25 | 3 |
| `hl7-parser` | hl7-parser (Rust crate) | 0.3.0 | 34/222 | 131 | 181 | 0 | 9/10 | 1 / 0 of 32 | 131 | 181 | 0 |
| `hl7-standard` | hl7-standard | 1.0.4 | 47/222 | 174 | 112 | 0 | 7/10 | 22 / 0 of 32 | 108 | 112 | 0 |
| `hl7apy` | hl7apy | 1.3.5 | 63/222 | 118 | 54 | 3 | 4/10 | 10 / 10 of 32 | 0 | 54 | 3 |
| `hl7v2` | hl7v2 (panates/node-hl7v2) | 2.3.6 | 193/222 | 14 | 29 | 0 | 9/10 | 24 / 0 of 32 | 14 | 29 | 0 |
| `lenaten-hl7` | github.com/lenaten/hl7 | v0.0.0-20181009090854-63c5c49a56d9 | 68/222 | 150 | 0 | 4 | 9/10 | 5 / 0 of 32 | 99 | 0 | 4 |
| `medplum` | @medplum/core Hl7Message | 5.2.18 | 100/222 | 122 | 0 | 0 | 9/10 | 24 / 0 of 32 | 4 | 0 | 0 |
| `nhapi` | nHapi | 3.2.4 (models V251, V28; nHapi.Base 3.2.3) | 196/222 | 14 | 23 | 3 | 3/10 | 15 / 0 of 32 | 14 | 23 | 3 |
| `node-hl7-client` | node-hl7-client | 4.2.0 | 199/222 | 23 | 0 | 0 | 9/10 | 31 / 0 of 32 | 23 | 0 | 0 |
| `python-hl7` | python-hl7 (hl7) | 0.6.0 | 197/222 | 25 | 0 | 0 | 7/10 | 4 / 0 of 32 | 2 | 0 | 0 |
| `redox-hl7-v2` | @redox-opensource/redox-hl7-v2 | 2.0.0 | 157/222 | 50 | 65 | 0 | 8/10 | 27 / 0 of 32 | 42 | 57 | 0 |
| `rust-hl7` | rust-hl7 (rusthl7 crate) | 0.5.0 | 183/222 | 39 | 0 | 0 | 9/10 | 7 / 0 of 32 | 39 | 0 | 0 |
| `simple-hl7` | simple-hl7 | 3.3.0 | 46/222 | 176 | 111 | 0 | 10/10 | 8 / 0 of 32 | 112 | 111 | 0 |

## Valid cases passed, by delimiter set

`std` = `MSH|^~\&`, `std5` = `MSH|^~\&#` (v2.7+ truncation character), `alt` = `MSH|!@$%^` (every encoding character moved), `star` = `MSH*^~\&` (non-default field separator), `min3` = `MSH|^~\`, `min2` = `MSH|^~`.

| runner | std | std5 | alt | star | min3 | min2 |
|---|---|---|---|---|---|---|
| `fasthl7` | 59/62 | 48/53 | 48/58 | 46/46 | 2/2 | 1/1 |
| `fasthl7-main` | 62/62 | 53/53 | 58/58 | 46/46 | 2/2 | 1/1 |
| `hapi` | 58/62 | 46/53 | 46/58 | 44/46 | 0/2 | 0/1 |
| `hl7-parser` | 19/62 | 0/53 | 0/58 | 15/46 | 0/2 | 0/1 |
| `hl7-standard` | 29/62 | 18/53 | 0/58 | 0/46 | 0/2 | 0/1 |
| `hl7apy` | 26/62 | 5/53 | 16/58 | 16/46 | 0/2 | 0/1 |
| `hl7v2` | 59/62 | 45/53 | 46/58 | 43/46 | 0/2 | 0/1 |
| `lenaten-hl7` | 20/62 | 11/53 | 24/58 | 12/46 | 1/2 | 0/1 |
| `medplum` | 30/62 | 18/53 | 32/58 | 19/46 | 1/2 | 0/1 |
| `nhapi` | 59/62 | 46/53 | 47/58 | 44/46 | 0/2 | 0/1 |
| `node-hl7-client` | 59/62 | 47/53 | 47/58 | 45/46 | 1/2 | 0/1 |
| `python-hl7` | 57/62 | 47/53 | 46/58 | 46/46 | 0/2 | 1/1 |
| `redox-hl7-v2` | 50/62 | 39/53 | 27/58 | 38/46 | 2/2 | 1/1 |
| `rust-hl7` | 57/62 | 46/53 | 33/58 | 45/46 | 2/2 | 0/1 |
| `simple-hl7` | 28/62 | 17/53 | 0/58 | 0/46 | 0/2 | 1/1 |

## Policy cases: how each library reads them

pass = read as the oracle's lenient reading; reject = parse error (allowed); P = read differently (e.g. an LF message read as one MSH segment, which is the literal reading of 'the segment terminator is always CR').

| runner | LF: pass / reject / P | CRLF: pass / reject / P | no final CR | malformed escapes |
|---|---|---|---|---|
| `fasthl7` | 10 / 0 / 0 of 10 | 10 / 0 / 0 of 10 | 3 / 0 / 0 of 3 | 1 / 0 / 8 of 9 |
| `fasthl7-main` | 10 / 0 / 0 of 10 | 10 / 0 / 0 of 10 | 3 / 0 / 0 of 3 | 8 / 0 / 1 of 9 |
| `hapi` | 0 / 0 / 10 of 10 | 10 / 0 / 0 of 10 | 3 / 0 / 0 of 3 | 2 / 0 / 7 of 9 |
| `hl7-parser` | 0 / 0 / 10 of 10 | 0 / 0 / 10 of 10 | 1 / 0 / 2 of 3 | 0 / 0 / 9 of 9 |
| `hl7-standard` | 7 / 0 / 3 of 10 | 7 / 0 / 3 of 10 | 1 / 0 / 2 of 3 | 7 / 0 / 2 of 9 |
| `hl7apy` | 0 / 0 / 10 of 10 | 0 / 10 / 0 of 10 | 1 / 0 / 2 of 3 | 9 / 0 / 0 of 9 |
| `hl7v2` | 9 / 0 / 1 of 10 | 9 / 0 / 1 of 10 | 3 / 0 / 0 of 3 | 3 / 0 / 6 of 9 |
| `lenaten-hl7` | 0 / 0 / 10 of 10 | 0 / 0 / 10 of 10 | 0 / 0 / 3 of 3 | 5 / 0 / 4 of 9 |
| `medplum` | 7 / 0 / 3 of 10 | 7 / 0 / 3 of 10 | 1 / 0 / 2 of 3 | 9 / 0 / 0 of 9 |
| `nhapi` | 0 / 0 / 10 of 10 | 10 / 0 / 0 of 10 | 3 / 0 / 0 of 3 | 2 / 0 / 7 of 9 |
| `node-hl7-client` | 10 / 0 / 0 of 10 | 10 / 0 / 0 of 10 | 3 / 0 / 0 of 3 | 8 / 0 / 1 of 9 |
| `python-hl7` | 0 / 0 / 10 of 10 | 0 / 0 / 10 of 10 | 3 / 0 / 0 of 3 | 1 / 0 / 8 of 9 |
| `redox-hl7-v2` | 8 / 0 / 2 of 10 | 8 / 0 / 2 of 10 | 2 / 0 / 1 of 3 | 9 / 0 / 0 of 9 |
| `rust-hl7` | 0 / 0 / 10 of 10 | 0 / 0 / 10 of 10 | 3 / 0 / 0 of 3 | 4 / 0 / 5 of 9 |
| `simple-hl7` | 0 / 0 / 10 of 10 | 0 / 0 / 10 of 10 | 1 / 0 / 2 of 3 | 7 / 0 / 2 of 9 |

## Valid and policy cases passed, by category

| runner | delimiter-in-data | delimiters | escape-delimiter | escape-formatting | escape-hex | escape-lookalike | escape-malformed | escape-other | escape-truncation | long-field | null | structure | trailing-empty | unicode | z-segment |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `fasthl7` | 52/59 | 7/7 | 45/45 | 12/15 | 17/17 | 16/16 | 1/8 | 2/3 | 2/7 | 2/3 | 11/11 | 14/14 | 16/16 | 21/22 | 10/11 |
| `fasthl7-main` | 59/59 | 7/7 | 45/45 | 15/15 | 17/17 | 16/16 | 7/8 | 3/3 | 7/7 | 3/3 | 11/11 | 14/14 | 16/16 | 22/22 | 11/11 |
| `hapi` | 51/59 | 4/7 | 40/45 | 14/15 | 16/17 | 13/16 | 2/8 | 3/3 | 1/7 | 1/3 | 10/11 | 12/14 | 15/16 | 20/22 | 7/11 |
| `hl7-parser` | 7/59 | 0/7 | 0/45 | 2/15 | 0/17 | 0/16 | 0/8 | 0/3 | 0/7 | 1/3 | 5/11 | 5/14 | 7/16 | 8/22 | 0/11 |
| `hl7-standard` | 4/59 | 1/7 | 0/45 | 8/15 | 10/17 | 0/16 | 6/8 | 2/3 | 2/7 | 1/3 | 7/11 | 9/14 | 9/16 | 10/22 | 0/11 |
| `hl7apy` | 16/59 | 4/7 | 1/45 | 11/15 | 1/17 | 1/16 | 8/8 | 3/3 | 1/7 | 1/3 | 7/11 | 10/14 | 8/16 | 9/22 | 2/11 |
| `hl7v2` | 52/59 | 4/7 | 41/45 | 15/15 | 10/17 | 13/16 | 3/8 | 3/3 | 2/7 | 2/3 | 11/11 | 14/14 | 16/16 | 21/22 | 10/11 |
| `lenaten-hl7` | 13/59 | 5/7 | 0/45 | 8/15 | 11/17 | 1/16 | 5/8 | 3/3 | 2/7 | 1/3 | 4/11 | 10/14 | 10/16 | 0/22 | 0/11 |
| `medplum` | 15/59 | 3/7 | 0/45 | 12/15 | 17/17 | 1/16 | 8/8 | 3/3 | 3/7 | 1/3 | 11/11 | 14/14 | 16/16 | 18/22 | 2/11 |
| `nhapi` | 51/59 | 4/7 | 40/45 | 14/15 | 16/17 | 13/16 | 2/8 | 3/3 | 2/7 | 2/3 | 10/11 | 12/14 | 15/16 | 20/22 | 7/11 |
| `node-hl7-client` | 52/59 | 1/7 | 45/45 | 15/15 | 17/17 | 16/16 | 7/8 | 0/3 | 3/7 | 2/3 | 11/11 | 14/14 | 16/16 | 21/22 | 10/11 |
| `python-hl7` | 50/59 | 5/7 | 43/45 | 7/15 | 15/17 | 16/16 | 1/8 | 0/3 | 2/7 | 2/3 | 9/11 | 10/14 | 14/16 | 19/22 | 8/11 |
| `redox-hl7-v2` | 49/59 | 7/7 | 28/45 | 14/15 | 0/17 | 9/16 | 8/8 | 3/3 | 3/7 | 1/3 | 11/11 | 14/14 | 16/16 | 21/22 | 0/11 |
| `rust-hl7` | 47/59 | 6/7 | 32/45 | 5/15 | 15/17 | 16/16 | 4/8 | 2/3 | 2/7 | 2/3 | 9/11 | 10/14 | 14/16 | 19/22 | 7/11 |
| `simple-hl7` | 4/59 | 3/7 | 0/45 | 6/15 | 8/17 | 0/16 | 6/8 | 2/3 | 2/7 | 1/3 | 5/11 | 3/14 | 5/16 | 8/22 | 1/11 |

## Disagreement clusters

Grouped by runner, class and reason; the categories and delimiter sets it occurs in, and one example. A policy-reject (a parser refusing an LF/CRLF or malformed-escape message) is not a finding. Full list: `details.csv`.

### fasthl7

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | wrong:P-escape | 14 | delimiter-in-data 7, escape-truncation 4, z-segment 1, long-field 1 | alt 9, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5P2 cells` |  |
| S1 | wrong | 4 | escape-formatting 3, escape-other 1 | std 3, alt 1 | `oru-fmt-fig23.std` OBX(2)-5(1).1.1 | `\.in+4\\.ti-4\ 1. Normal.\.br\\.ti-4\ 2. Minimal ground glass.\.in-4\` | `.in+4.ti-4 1. Normal.\n.ti-4 2. Minimal ground glass..in-4` |  |
| P | wrong | 6 | escape-malformed 6 | std 4, alt 2 | `oru-hex-lower.std` OBX(2)-5(1).1.1 | `\x41\` | `` |  |
| P | wrong:P-escape | 1 | escape-truncation 1 | std 1 | `oru-esc-P-v25.std` OBX(2)-5(1).1.1 | `abcde\P\` | `` |  |
| P | accessor-error | 1 | escape-malformed 1 | std 1 | `oru-empty-esc.std` OBX(2)-5(1).1.1 | `a\\b` | `IndexOutOfRangeException: Index was outside the bounds of the array.` |  |
| S4 | accepted | 9 | invalid 9 | std 9 | `invalid-msh2-dup`  | `` | `delimiters are not all different` | documented: 'it makes no attempt to validate messages against the spec… |

### fasthl7-main

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| P | wrong | 1 | escape-malformed 1 | std 1 | `oru-hex-odd.std` OBX(2)-5(1).1.1 | `\X414\` | `` |  |
| S4 | accepted | 9 | invalid 9 | std 9 | `invalid-msh2-dup`  | `` | `delimiters are not all different` | documented: 'it makes no attempt to validate messages against the spec… |

### hapi

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S3 | rejected | 3 | delimiters 3 | min3 2, min2 1 | `adt-min2.min2`  | `` | `HL7Exception: Invalid or incomplete encoding characters - MSH-2 is ^~` |  |
| S1 | wrong:P-escape | 14 | delimiter-in-data 7, escape-truncation 4, z-segment 1, long-field 1 | alt 9, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5P2 cells` |  |
| S2 | data | 25 | delimiter-in-data 7, escape-truncation 5, escape-delimiter 4, escape-lookalike 3 | alt 12, std5 7, std 4, star 2 | `oru-caret.alt`  | `` | `OBX-5: [[["5^2 cells"]]] vs [[["5P2 cells"]]]` |  |
| S4 | accepted | 4 | invalid 4 | std 4 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | missing | 10 | structure 2, delimiter-in-data 1, escape-delimiter 1, escape-hex 1 | std 10 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | unparseable | 10 | structure 2, delimiter-in-data 1, escape-delimiter 1, escape-hex 1 | std 10 | `oru-amp.std.lf`  | `` | `empty segment at position 9` |  |
| P | data | 7 | escape-malformed 6, escape-truncation 1 | std 5, alt 2 | `oru-esc-P-v25.std`  | `` | `OBX-5: [[["abcde\\P\\"]]] vs [[["abcdeP"]]]` |  |
| P | wrong | 6 | escape-malformed 6 | std 4, alt 2 | `oru-hex-lower.std` OBX(2)-5(1).1.1 | `\x41\` | `` |  |
| P | wrong:P-escape | 1 | escape-truncation 1 | std 1 | `oru-esc-P-v25.std` OBX(2)-5(1).1.1 | `abcde\P\` | `` |  |
| P | null-collapsed | 1 | null 1 | std 1 | `adt-null.std.lf` PID(1)-8(1).1.1 | `""` | `` |  |

### hl7-parser

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | wrong | 125 | delimiter-in-data 28, escape-delimiter 22, escape-hex 15, unicode 12 | alt 58, std5 53, std 10, star 4 | `oru-amp.std5` MSH(1)-10(1).1.1 | `C1` | `ORU` |  |
| S1 | empty | 114 | delimiter-in-data 28, escape-delimiter 22, unicode 10, escape-hex 8 | alt 58, std5 53, min3 2, min2 1 | `oru-amp.std5` MSH(1)-9(1).1.1 | `ORU` | `` |  |
| S1 | wrong:P-escape | 14 | delimiter-in-data 7, escape-truncation 4, z-segment 1, long-field 1 | alt 9, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5P2 cells` |  |
| S1 | truncated | 5 | delimiters 5 | std 1, std5 1, alt 1, star 1, min3 1 | `oru-msh-delims.std` MSH(1)-2(1).1.1 | `^~\&` | `^~` |  |
| S1 | missing | 2 | z-segment 2 | std 1, alt 1 | `adt-bare-segment.std` ZZ1(1)-1(1).1.1 | `a` | `` |  |
| S2 | data | 181 | delimiter-in-data 49, escape-delimiter 43, escape-lookalike 16, escape-hex 15 | alt 58, std5 53, std 37, star 30, min3 2, min2 1 | `oru-amp.std`  | `` | `OBX-5: [[["A&B Labs"]]] vs [[["A\\T\\B Labs"]]]` |  |
| S4 | accepted | 9 | invalid 9 | std 9 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | data | 24 | structure 4, delimiter-in-data 3, z-segment 3, escape-malformed 2 | std 22, alt 2 | `oru-unknown-Q.alt`  | `` | `MSH-3: [[["LAB"]]] vs [[["^"]]]` |  |
| P | missing | 20 | structure 4, delimiter-in-data 2, escape-delimiter 2, escape-hex 2 | std 20 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | wrong | 7 | escape-malformed 7 | std 5, alt 2 | `oru-hex-lower.std` OBX(2)-5(1).1.1 | `\x41\` | `` |  |
| P | empty | 2 | escape-malformed 2 | alt 2 | `oru-unknown-Q.alt` MSH(1)-9(1).1.1 | `ORU` | `` |  |
| P | truncated | 2 | escape-malformed 2 | std 1, alt 1 | `oru-unterminated.std` OBX(2)-5(1).1.1 | `50 mg\F` | `` |  |
| P | null-collapsed | 2 | null 2 | std 2 | `adt-null.std.lf` PID(1)-8(1).1.1 | `""` | `` |  |
| P | wrong:P-escape | 1 | escape-truncation 1 | std 1 | `oru-esc-P-v25.std` OBX(2)-5(1).1.1 | `abcde\P\` | `` |  |

### hl7-standard

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | missing | 104 | delimiter-in-data 28, escape-delimiter 21, unicode 10, escape-hex 7 | alt 58, star 46 | `oru-amp.alt` MSH(1)-9(1).2.1 | `R01` | `` |  |
| S1 | extra-text | 60 | delimiter-in-data 14, escape-delimiter 11, unicode 5, escape-hex 4 | alt 58, min2 1, min3 1 | `oru-amp.alt` MSH(1)-9(1).1.1 | `ORU` | `ORU!R01!ORU_R01` |  |
| S1 | truncated | 9 | delimiters 3, delimiter-in-data 2, escape-lookalike 1, escape-truncation 1 | alt 6, min3 2, std5 1 | `oru-amp.alt` OBX(2)-5(1).1.1 | `A&B Labs` | `A` |  |
| S1 | wrong | 5 | escape-delimiter 1, trailing-empty 1, structure 1, z-segment 1 | alt 5 | `oru-esc-in-subcomp.alt` OBX(4)-3(1).1.1 | `A%B` | `A$T$B%C!Name $S$ x!L` |  |
| S1 | null-collapsed | 2 | null 2 | star 1, alt 1 | `adt-null.star` PID(1)-8(1).1.1 | `""` | `` |  |
| S1 | missing:P-escape | 2 | z-segment 1, unicode 1 | alt 2 | `adt-zseg.alt` ZPV(1)-2(1).2.1 | `A&B^C` | `` |  |
| S1 | empty | 1 | delimiter-in-data 1 | alt 1 | `oru-tilde.alt` OBX(2)-5(1).1.1 | `~7.5 approx` | `` |  |
| S1 | wrong:P-escape | 1 | delimiter-in-data 1 | alt 1 | `oru-allchars.alt` OBX(2)-5(1).1.1 | `a\|b^c~d\e&f#g` | `a$F$b$P$c` |  |
| S1 | truncated:P-escape | 1 | long-field 1 | alt 1 | `oru-long.alt` OBX(2)-5(1).1.1 | `Line 00000: the quick brown fox & the lazy dog ^ ok. Line 00001: the quick brown…` | `Line 00000: the quick brown fox ` |  |
| S2 | data | 66 | delimiter-in-data 17, escape-delimiter 11, escape-truncation 5, unicode 5 | alt 58, std5 5, min3 2, std 1 | `oru-amp.alt`  | `` | `MSH-4: [[["ACME"], ["1.2.3.4"], ["ISO"]]] vs [[["ACME!1.2.3.4!ISO"]]]` |  |
| S2 | unparseable | 46 | delimiter-in-data 14, escape-delimiter 10, escape-lookalike 5, unicode 5 | star 46 | `oru-amp.star`  | `` | `message does not start with MSH` |  |
| S4 | accepted | 7 | invalid 7 | std 7 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | raw-escaped | 8 | delimiter-in-data 3, z-segment 3, escape-delimiter 2 | std 8 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | extra-text | 2 | escape-malformed 2 | alt 2 | `oru-unknown-Q.alt` MSH(1)-9(1).1.1 | `ORU` | `` |  |
| P | missing | 2 | escape-malformed 2 | alt 2 | `oru-unknown-Q.alt` MSH(1)-9(1).2.1 | `R01` | `` |  |
| P | data | 2 | escape-malformed 2 | alt 2 | `oru-unknown-Q.alt`  | `` | `MSH-4: [[["ACME"], ["1.2.3.4"], ["ISO"]]] vs [[["ACME!1.2.3.4!ISO"]]]` |  |
| S1 | raw-escaped | 78 | escape-delimiter 32, delimiter-in-data 24, escape-lookalike 10, z-segment 5 | std 32, std5 29, alt 16, min3 1 | `oru-amp.std` OBX(2)-5(1).1.1 | `A&B Labs` | `A\T\B Labs` | no unescape API: values are the ER7 text |
| S1 | raw-escaped:P-escape | 10 | delimiter-in-data 6, escape-truncation 4 | alt 5, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5$P$2 cells` | no unescape API: values are the ER7 text |

### hl7apy

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S3 | rejected | 3 | delimiters 3 | min3 2, min2 1 | `adt-min2.min2`  | `` | `InvalidEncodingChars: Invalid encoding chars: Missing required encoding chars` |  |
| S2 | data | 54 | escape-hex 15, unicode 10, delimiter-in-data 7, trailing-empty 7 | alt 26, std5 21, std 4, star 3 | `oru-caret.alt`  | `` | `OBX-5: [[["5^2 cells"]]] vs [[["5$P$2 cells"]]]` |  |
| S4 | accepted | 4 | invalid 4 | std 4 | `invalid-msh2-letter`  | `` | `invalid delimiter 'A'` |  |
| P | missing | 10 | structure 2, delimiter-in-data 1, escape-delimiter 1, escape-hex 1 | std 10 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | data+terminator | 10 | structure 2, delimiter-in-data 1, escape-delimiter 1, escape-hex 1 | std 10 | `oru-amp.std.lf`  | `` | `PID-4: [] vs [[["Doe"], ["John"], ["Q"], ["Jr"]]]` |  |
| P | raw-escaped | 2 | delimiter-in-data 1, z-segment 1 | std 2 | `oru-amp.std.nofinal` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | null-collapsed | 1 | null 1 | std 1 | `adt-null.std.lf` PID(1)-8(1).1.1 | `""` | `` |  |
| S1 | raw-escaped | 105 | escape-delimiter 43, delimiter-in-data 34, escape-lookalike 15, z-segment 6 | std 32, std5 29, star 27, alt 17 | `oru-amp.std` OBX(2)-5(1).1.1 | `A&B Labs` | `A\T\B Labs` | no unescape API for parsed values: hl7apy keeps the ER7 text |
| S1 | raw-escaped:P-escape | 14 | delimiter-in-data 7, escape-truncation 4, z-segment 1, long-field 1 | alt 9, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5$P$2 cells` | no unescape API for parsed values: hl7apy keeps the ER7 text |

### hl7v2

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | wrong:P-escape | 14 | delimiter-in-data 7, escape-truncation 4, z-segment 1, long-field 1 | alt 9, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5P2 cells` |  |
| S2 | data | 22 | delimiter-in-data 7, escape-delimiter 4, escape-truncation 4, escape-lookalike 3 | alt 11, std5 7, std 2, star 2 | `oru-caret.alt`  | `` | `OBX-5: [[["5^2 cells"]]] vs [[["5P2 cells"]]]` |  |
| S2 | unparseable | 7 | escape-hex 4, delimiters 3 | min3 2, std 1, std5 1, alt 1, star 1, min2 1 | `oru-hex-crlf.std`  | `` | `segment 8: invalid segment ID 'line2'` |  |
| S4 | accepted | 9 | invalid 9 | std 9 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | data | 6 | escape-malformed 5, escape-truncation 1 | std 5, alt 1 | `oru-esc-P-v25.std`  | `` | `OBX-5: [[["abcde\\P\\"]]] vs [[["abcdeP"]]]` |  |
| P | wrong | 5 | escape-malformed 5 | std 4, alt 1 | `oru-hex-lower.std` OBX(2)-5(1).1.1 | `\x41\` | `` |  |
| P | unparseable | 2 | escape-hex 2 | std 2 | `oru-hex-crlf.std.lf`  | `` | `segment 8: invalid segment ID 'line2'` |  |
| P | wrong:P-escape | 1 | escape-truncation 1 | std 1 | `oru-esc-P-v25.std` OBX(2)-5(1).1.1 | `abcde\P\` | `` |  |

### lenaten-hl7

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S3 | rejected | 4 | delimiter-in-data 2, z-segment 1, delimiters 1 | std 1, std5 1, alt 1, min3 1 | `oru-allchars.std`  | `` | `unknown value. value: MSH\|^~\&\|LAB\|ACME^1.2.3.4^ISO\|EHR\|HOSP\|2026120108300…` |  |
| S1 | wrong | 70 | escape-delimiter 24, unicode 19, escape-lookalike 9, delimiter-in-data 6 | std 19, star 18, std5 18, alt 15 | `oru-bang.star` OBX(2)-5(1).1.1 | `!@$%^ stars*` | `!@$%\S\ stars\F\*mg/dL` |  |
| S1 | extra-text | 24 | escape-delimiter 7, delimiter-in-data 5, null 4, trailing-empty 4 | std 8, std5 6, alt 6, star 4 | `oru-onlyesc.std` OBX(2)-5(1).1.1 | `\` | `\E\\|mg/dL` |  |
| S1 | missing | 20 | unicode 20 | std 5, std5 5, alt 5, star 5 | `adt-utf8-latin.std` PV1(1)-3(1).2.1 | `312` | `` |  |
| S1 | empty | 9 | unicode 8, delimiters 1 | std 2, std5 2, alt 2, star 2, min2 1 | `adt-utf8-greek.std` PID(1)-5(1).2.1 | `Αλφα` | `` |  |
| S1 | truncated | 5 | unicode 5 | alt 2, std 1, std5 1, star 1 | `adt-utf8-latin.std` PID(1)-5(1).1.1 | `Müller` | `Müll` |  |
| S1 | wrong:P-escape | 4 | escape-truncation 2, delimiter-in-data 1, unicode 1 | std5 2, alt 2 | `oru-hashend.std5` OBX(2)-5(1).1.1 | `Ref 123#` | `Ref 123\P\\|mg/dL` |  |
| S4 | accepted | 9 | invalid 9 | std 9 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | missing | 20 | structure 4, delimiter-in-data 2, escape-delimiter 2, escape-hex 2 | std 20 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | extra-text | 4 | escape-malformed 3, null 1 | std 4 | `oru-hex-lower.std` OBX(2)-5(1).1.1 | `\x41\` | `` |  |
| P | null-collapsed | 2 | null 2 | std 2 | `adt-null.std.lf` PID(1)-8(1).1.1 | `""` | `` |  |
| P | raw-escaped | 2 | delimiter-in-data 1, z-segment 1 | std 2 | `oru-amp.std.nofinal` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | extra-text:P-escape | 1 | escape-truncation 1 | std 1 | `oru-esc-P-v25.std` OBX(2)-5(1).1.1 | `abcde\P\` | `` |  |
| P | wrong | 1 | z-segment 1 | std 1 | `adt-zseg.std.nofinal` ZPV(1)-3(1).1.1 | `\|flag` | `` |  |
| S1 | raw-escaped | 53 | delimiter-in-data 24, escape-delimiter 19, escape-lookalike 6, z-segment 3 | std 17, std5 16, star 14, alt 6 | `oru-amp.std` OBX(2)-5(1).1.1 | `A&B Labs` | `A\T\B Labs` | no unescape API: values are the ER7 text |
| S1 | raw-escaped:P-escape | 8 | delimiter-in-data 5, escape-truncation 2, long-field 1 | alt 6, std5 2 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5$P$2 cells` | no unescape API: values are the ER7 text |

### medplum

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | truncated | 2 | delimiters 2 | std5 1, alt 1 | `oru-msh-delims.std5` MSH(1)-2(1).1.1 | `^~\&#` | `^~\&` |  |
| S1 | extra-text | 2 | delimiters 2 | min2 1, min3 1 | `adt-min2.min2` MSH(1)-2(1).1.1 | `^~` | `^~\|L` |  |
| S4 | accepted | 9 | invalid 9 | std 9 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | raw-escaped | 8 | delimiter-in-data 3, z-segment 3, escape-delimiter 2 | std 8 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| S1 | raw-escaped | 106 | escape-delimiter 43, delimiter-in-data 34, escape-lookalike 15, z-segment 6 | std 32, std5 29, star 27, alt 17, min3 1 | `oru-amp.std` OBX(2)-5(1).1.1 | `A&B Labs` | `A\T\B Labs` | no unescape API: Hl7Field.getComponent returns the ER7 text |
| S1 | raw-escaped:P-escape | 14 | delimiter-in-data 7, escape-truncation 4, z-segment 1, long-field 1 | alt 9, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5$P$2 cells` | no unescape API: Hl7Field.getComponent returns the ER7 text |

### nhapi

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S3 | rejected | 3 | delimiters 3 | min3 2, min2 1 | `adt-min2.min2`  | `` | `HL7Exception: Can't find encoding characters - MSH has only 18 fields - MSH-2 is…` |  |
| S1 | wrong:P-escape | 14 | delimiter-in-data 7, escape-truncation 4, z-segment 1, long-field 1 | alt 9, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5P2 cells` |  |
| S2 | data | 23 | delimiter-in-data 7, escape-delimiter 4, escape-truncation 4, escape-lookalike 3 | alt 11, std5 7, std 3, star 2 | `oru-caret.alt`  | `` | `OBX-5: [[["5^2 cells"]]] vs [[["5P2 cells"]]]` |  |
| S4 | accepted | 3 | invalid 3 | std 3 | `invalid-msh2-letter`  | `` | `invalid delimiter 'A'` |  |
| P | data | 17 | escape-malformed 6, structure 2, escape-truncation 1, delimiter-in-data 1 | std 15, alt 2 | `oru-esc-P-v25.std`  | `` | `OBX-5: [[["abcde\\P\\"]]] vs [[["abcdeP"]]]` |  |
| P | missing | 10 | structure 2, delimiter-in-data 1, escape-delimiter 1, escape-hex 1 | std 10 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | wrong | 6 | escape-malformed 6 | std 4, alt 2 | `oru-hex-lower.std` OBX(2)-5(1).1.1 | `\x41\` | `` |  |
| P | wrong:P-escape | 1 | escape-truncation 1 | std 1 | `oru-esc-P-v25.std` OBX(2)-5(1).1.1 | `abcde\P\` | `` |  |
| P | null-collapsed | 1 | null 1 | std 1 | `adt-null.std.lf` PID(1)-8(1).1.1 | `""` | `` |  |

### node-hl7-client

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | raw-escaped:P-escape | 11 | delimiter-in-data 4, escape-truncation 4, z-segment 1, long-field 1 | alt 7, std5 4 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5$P$2 cells` |  |
| S1 | empty | 6 | delimiters 6 | std 1, std5 1, alt 1, star 1, min2 1, min3 1 | `oru-msh-delims.std` MSH(1)-2(1).1.1 | `^~\&` | `` |  |
| S1 | wrong:P-escape | 3 | delimiter-in-data 3 | alt 2, std5 1 | `oru-allchars.std5` OBX(2)-5(1).1.1 | `a\|b^c~d\e&f#g` | `a\|b^c~d\e&f\P\g` |  |
| S1 | wrong | 3 | escape-other 3 | std 2, alt 1 | `oru-local-Z.std` OBX(2)-5(1).1.1 | `abc\Zfoo\def` | `abcdef` |  |
| S4 | accepted | 9 | invalid 9 | std 9 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | wrong | 1 | escape-malformed 1 | std 1 | `oru-hex-odd.std` OBX(2)-5(1).1.1 | `\X414\` | `` |  |

### python-hl7

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | truncated | 2 | delimiters 2 | min3 2 | `adt-min3.min3` PID(1)-5(1).1.1 | `A&B` | `A` |  |
| S4 | accepted | 7 | invalid 7 | std 7 | `invalid-msh2-six`  | `` | `MSH-2 has 6 characters (2 to 5 allowed)` |  |
| P | missing | 20 | structure 4, delimiter-in-data 2, escape-delimiter 2, escape-hex 2 | std 20 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | wrong | 4 | escape-malformed 4 | std 3, alt 1 | `oru-hex-odd.std` OBX(2)-5(1).1.1 | `\X414\` | `` |  |
| P | truncated | 2 | escape-malformed 2 | std 1, alt 1 | `oru-unterminated.std` OBX(2)-5(1).1.1 | `50 mg\F` | `` |  |
| P | null-collapsed | 2 | null 2 | std 2 | `adt-null.std.lf` PID(1)-8(1).1.1 | `""` | `` |  |
| P | truncated:P-escape | 1 | escape-truncation 1 | std 1 | `oru-esc-P-v25.std` OBX(2)-5(1).1.1 | `abcde\P\` | `` |  |
| P | empty | 1 | escape-malformed 1 | std 1 | `oru-hex-lower.std` OBX(2)-5(1).1.1 | `\x41\` | `` |  |
| S1 | wrong:P-escape | 11 | delimiter-in-data 6, escape-truncation 2, z-segment 1, long-field 1 | alt 8, std5 3 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `52 cells` | documented: unmapped escape sequences are removed; \P\ (v2.7+ truncati… |
| S1 | wrong | 9 | escape-formatting 6, escape-other 3 | std 5, alt 3, std5 1 | `oru-fmt-fig23.std` OBX(2)-5(1).1.1 | `\.in+4\\.ti-4\ 1. Normal.\.br\\.ti-4\ 2. Minimal ground glass.\.in-4\` | `                 1. Normal.\r 2. Minimal ground glass.` | documented: Message.unescape renders formatting codes (.br/.sp/.ce as … |
| S1 | truncated:P-escape | 3 | escape-truncation 2, delimiter-in-data 1 | std5 2, alt 1 | `oru-hashend.std5` OBX(2)-5(1).1.1 | `Ref 123#` | `Ref 123` | documented: unmapped escape sequences are removed; \P\ (v2.7+ truncati… |

### redox-hl7-v2

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | raw-escaped | 15 | escape-delimiter 11, delimiter-in-data 3, escape-formatting 1 | alt 15 | `oru-pipe.alt` OBX(2)-5(1).1.1 | `ratio 3\|4` | `ratio 3$F$4` |  |
| S1 | raw-escaped:P-escape | 12 | delimiter-in-data 6, escape-truncation 4, long-field 1, unicode 1 | alt 8, std5 4 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5$P$2 cells` |  |
| S1 | wrong | 11 | escape-lookalike 7, escape-delimiter 4 | std 3, std5 3, star 3, alt 2 | `oru-lit-F.std` OBX(2)-5(1).1.1 | `\F\` | `\E\|E\` |  |
| S1 | empty | 5 | escape-delimiter 4, long-field 1 | std 2, std5 1, alt 1, star 1 | `oru-esc-in-subcomp.std` OBX(4)-3(1).1.2 | `C` | `` |  |
| S1 | extra-text | 3 | escape-delimiter 3 | std 1, std5 1, star 1 | `oru-esc-in-subcomp.std` OBX(4)-3(1).1.1 | `A&B` | `A&B&C` |  |
| S1 | wrong:P-escape | 1 | delimiter-in-data 1 | std5 1 | `oru-allchars.std5` OBX(2)-5(1).1.1 | `a\|b^c~d\e&f#g` | `a\|b^c~d\e&f\P\g` |  |
| S2 | data | 57 | escape-delimiter 17, escape-hex 15, delimiter-in-data 10, escape-lookalike 7 | alt 28, std5 13, std 9, star 7 | `oru-caret.alt`  | `` | `OBX-5: [[["5^2 cells"]]] vs [[["5$P$2 cells"]]]` |  |
| S4 | accepted | 8 | invalid 8 | std 8 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | data | 2 | escape-hex 2 | std 2 | `oru-hex-crlf.std.lf`  | `` | `OBX-5: [[["line1\r\nline2"]]] vs [[["line1\\X0D0A\\line2"]]]` |  |
| S1 | missing | 8 | z-segment 8 | std 3, alt 3, std5 1, star 1 | `adt-bare-segment.std` ZZ1(1)-1(1).1.1 | `a` | `` | documented: segments outside the message structure need a custom schem… |
| S1 | missing:P-escape | 1 | z-segment 1 | alt 1 | `adt-zseg.alt` ZPV(1)-2(1).2.1 | `A&B^C` | `` | documented: segments outside the message structure need a custom schem… |
| S2 | data | 8 | z-segment 8 | std 3, alt 3, std5 1, star 1 | `adt-bare-segment.std`  | `` | `7 vs 5 segments` | documented: segments outside the message structure need a custom schem… |
| P | missing | 3 | z-segment 3 | std 3 | `adt-zseg.std.lf` ZPV(1)-2(1).2.1 | `A&B^C` | `` | documented: segments outside the message structure need a custom schem… |
| P | data | 3 | z-segment 3 | std 3 | `adt-zseg.std.lf`  | `` | `7 vs 5 segments` | documented: segments outside the message structure need a custom schem… |

### rust-hl7

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | raw-escaped | 17 | escape-delimiter 11, delimiter-in-data 3, z-segment 2, escape-formatting 1 | alt 17 | `oru-pipe.alt` OBX(2)-5(1).1.1 | `ratio 3\|4` | `ratio 3$F$4` |  |
| S1 | raw-escaped:P-escape | 9 | delimiter-in-data 4, escape-truncation 2, z-segment 1, long-field 1 | alt 9 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5$P$2 cells` |  |
| S1 | wrong | 6 | escape-formatting 6 | std 3, std5 2, star 1 | `oru-fmt-br.std` OBX(2)-5(1).1.1 | `Line one\.br\Line two` | `Line onee\.brLine two` |  |
| S1 | wrong:P-escape | 5 | delimiter-in-data 3, escape-truncation 2 | std5 5 | `oru-allchars.std5` OBX(2)-5(1).1.1 | `a\|b^c~d\e&f#g` | `a\|b^c~d\e&ff\Pg` |  |
| S1 | accessor-error | 3 | escape-formatting 1, escape-other 1, delimiters 1 | std 2, min2 1 | `oru-fmt-fig23.std` OBX(2)-5(1).1.1 | `\.in+4\\.ti-4\ 1. Normal.\.br\\.ti-4\ 2. Minimal ground glass.\.in-4\` | `` |  |
| S4 | accepted | 9 | invalid 9 | std 9 | `invalid-msh2-dup`  | `` | `delimiters are not all different` |  |
| P | missing | 20 | structure 4, delimiter-in-data 2, escape-delimiter 2, escape-hex 2 | std 20 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | accessor-error | 2 | escape-malformed 2 | std 2 | `oru-hex-lower.std` OBX(2)-5(1).1.1 | `\x41\` | `panic` |  |
| P | wrong | 2 | escape-malformed 2 | std 2 | `oru-unknown-Q.std` OBX(2)-5(1).1.1 | `a\Q\b` | `` |  |
| P | null-collapsed | 2 | null 2 | std 2 | `adt-null.std.lf` PID(1)-8(1).1.1 | `""` | `` |  |
| P | wrong:P-escape | 1 | escape-truncation 1 | std 1 | `oru-esc-P-v25.std` OBX(2)-5(1).1.1 | `abcde\P\` | `` |  |

### simple-hl7

| class | reason | cases | categories | delimiter sets | example | expected | got / detail | by design |
|---|---|---|---|---|---|---|---|---|
| S1 | empty | 110 | delimiter-in-data 28, escape-delimiter 21, unicode 10, trailing-empty 9 | alt 58, star 46, std 3, std5 3 | `oru-amp.alt` MSH(1)-9(1).2.1 | `R01` | `` |  |
| S1 | extra-text | 58 | delimiter-in-data 14, escape-delimiter 11, unicode 5, escape-hex 4 | alt 58 | `oru-amp.alt` MSH(1)-9(1).1.1 | `ORU` | `ORU!R01!ORU_R01` |  |
| S1 | missing | 46 | delimiter-in-data 14, escape-delimiter 10, escape-lookalike 5, unicode 5 | star 46 | `oru-amp.star` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| S1 | truncated | 7 | delimiter-in-data 2, delimiters 2, escape-lookalike 1, escape-truncation 1 | alt 5, min3 2 | `oru-amp.alt` OBX(2)-5(1).1.1 | `A&B Labs` | `A` |  |
| S1 | empty:P-escape | 3 | delimiter-in-data 1, z-segment 1, unicode 1 | alt 3 | `oru-allchars.alt` OBX(2)-5(1).1.1 | `a\|b^c~d\e&f#g` | `` |  |
| S1 | null-collapsed | 2 | null 2 | star 1, alt 1 | `adt-null.star` PID(1)-8(1).1.1 | `""` | `` |  |
| S1 | wrong | 1 | escape-delimiter 1 | alt 1 | `oru-esc-in-subcomp.alt` OBX(4)-3(1).1.1 | `A%B` | `A$T$B%C!Name $S$ x!L` |  |
| S1 | truncated:P-escape | 1 | long-field 1 | alt 1 | `oru-long.alt` OBX(2)-5(1).1.1 | `Line 00000: the quick brown fox & the lazy dog ^ ok. Line 00001: the quick brown…` | `Line 00000: the quick brown fox ` |  |
| S2 | data | 65 | delimiter-in-data 17, escape-delimiter 11, escape-truncation 5, unicode 5 | alt 58, std5 5, min3 2 | `oru-amp.alt`  | `` | `MSH-4: [[["ACME"], ["1.2.3.4"], ["ISO"]]] vs [[["ACME!1.2.3.4!ISO"]]]` |  |
| S2 | unparseable | 46 | delimiter-in-data 14, escape-delimiter 10, escape-lookalike 5, unicode 5 | star 46 | `oru-amp.star`  | `` | `segment 2: invalid segment ID 'PID*1**12345^^^HOSP&1.2.840.1&ISO^MR~98765^^^SSA^…` |  |
| S4 | accepted | 10 | invalid 10 | std 10 | `invalid-no-msh`  | `` | `message does not start with MSH` |  |
| P | missing | 20 | structure 4, delimiter-in-data 2, escape-delimiter 2, escape-hex 2 | std 20 | `oru-amp.std.lf` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| P | empty | 3 | escape-malformed 2, z-segment 1 | alt 2, std 1 | `oru-unknown-Q.alt` MSH(1)-9(1).2.1 | `R01` | `` |  |
| P | extra-text | 2 | escape-malformed 2 | alt 2 | `oru-unknown-Q.alt` MSH(1)-9(1).1.1 | `ORU` | `` |  |
| P | data | 2 | escape-malformed 2 | alt 2 | `oru-unknown-Q.alt`  | `` | `MSH-4: [[["ACME"], ["1.2.3.4"], ["ISO"]]] vs [[["ACME!1.2.3.4!ISO"]]]` |  |
| P | null-collapsed | 2 | null 2 | std 2 | `adt-null.std.lf` PID(1)-8(1).1.1 | `""` | `` |  |
| P | raw-escaped | 2 | delimiter-in-data 1, z-segment 1 | std 2 | `oru-amp.std.nofinal` OBX(2)-5(1).1.1 | `A&B Labs` | `` |  |
| S1 | raw-escaped | 78 | escape-delimiter 32, delimiter-in-data 24, escape-lookalike 10, z-segment 5 | std 32, std5 29, alt 16, min3 1 | `oru-amp.std` OBX(2)-5(1).1.1 | `A&B Labs` | `A\T\B Labs` | no unescape API: values are the ER7 text |
| S1 | raw-escaped:P-escape | 10 | delimiter-in-data 6, escape-truncation 4 | alt 5, std5 5 | `oru-caret.alt` OBX(2)-5(1).1.1 | `5^2 cells` | `5$P$2 cells` | no unescape API: values are the ER7 text |

