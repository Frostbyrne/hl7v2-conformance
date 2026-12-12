# Outreach

Policy: report only parser behaviour that an independent verifier reproduced with a standalone script, using the library's documented
API, against its latest release. Before filing, separate documented by-design behaviour, keep version-dependent points (such as the
v2.8 `\P\` truncation escape) apart, deduplicate against the repo's issues and PRs, and check the AI-contribution policy. File at most
one issue per repo and disclose AI authorship.

## Filed (2026-12-10)

| Project | Issue | Covers |
|---|---|---|
| nHapi (.NET) | https://github.com/nHapiNET/nHapi/issues/942 | **FIXED on master in #945 (merged 2026-12-11; awaiting release).** `\P\` decoded as the letter P; escaped escape sequences (`\E\X41\E\`) become live sequences on Encode; short MSH-2 rejected |
| panates hl7v2 (npm) | https://github.com/panates/node-hl7v2/issues/104 | **FIXED and released in 2.4.0 (matrix on 2.4.1: 215/222, S1 0).** `\P\` reads as 'P'; a literal `\X..\` value changes on round trip; Buffer hex ignores the message's escape character |
| redox-hl7-v2 (npm) | https://github.com/RedoxEngine/redox-hl7-v2/issues/16 | Sequential unescape (`\E\F\E\` decoded with a raw field separator); non-default escape character ignored; `\.br\`/`\X..\` re-encoded as literal text |
| hl7-parser (Rust) | https://github.com/hamaluik/hl7-parser/issues/2 | A bare segment truncates the message; `MessageBuilder::from(&msg)` double-escapes; 5-char MSH-2 shifts MSH fields |
| rust-hl7 | https://github.com/wokket/rust-hl7/issues/48 | **FIXED and released in 0.6.0 (crates.io; verified in the matrix 2026-12-10).** Unknown escape sequences garbled, panic at position 0, non-backslash escape characters ignored |
| simple-hl7 (npm) | https://github.com/hitgeek/simple-hl7/issues/109 | Parser ignores the delimiters declared in MSH-1/MSH-2 |
| FastHL7 (.NET) | https://github.com/wokket/FastHL7/issues/57 | **FIXED and released in 11.1.0 (NuGet; matrix 222/222, 2026-12-11).** Filed at the maintainer's request: unknown escape sequences lose their escape characters (`\P\` reads as P); empty sequence throws IndexOutOfRangeException |
| Medplum | https://github.com/medplum/medplum/issues/11760 | `Hl7Message.parse` assumes a 4-character MSH-2 and never escapes/unescapes delimiters in values |
| hl7apy (Python) | https://github.com/crs4/hl7apy/issues/159 | `parse_message(...).to_er7()` double-escapes valid `\X..\`, `\.br\`, `\Z..\`, `\C..\`, `\M..\` and `\P\` |

## Not filed

- **python-hl7**: the main lead (subcomponents split on `&` when MSH-2 is `^~\`) duplicates open #64. Its unescape behaviour is documented.
- **hl7-standard**: dormant since 2022 (it still has about 184k weekly downloads). The finding, that it always splits on `|^~\&`, is documented on the results page.
- **node-hl7-client**: the declared repository is unreachable, so there is no tracker. Findings are on the results page.
- **HAPI v2**: see below.

## Not filed: HAPI v2 (needs a human)

hapifhir/hapi-hl7v2 has no AI policy of its own, but its sibling hapifhir/hapi-fhir (same organisation, overlapping maintainers)
forbids autonomous agents and AI-written issues. The facts below are for the repository owner to verify and rewrite in their own
words, if they choose to file.

> **Version:** hapi-base 2.6.0 (latest release). `DefaultEscaping.java` on `master` is identical.
> 
> **Summary.** `DefaultEscaping.escape()` treats an escape character followed by `.`, `C`, `M`, `X` or `Z` as the start of a formatting sequence. It copies everything up to the next escape character verbatim, with no escaping, and any field, component, repetition or subcomponent delimiters inside that span are copied too (`H` and `N` get the same treatment when the closing escape is two characters later). A value that HAPI itself parsed correctly from properly escaped input can therefore be re-encoded with raw delimiters. When HAPI (or any receiver) reads that output again, the field is split and the backslashes are dropped.
> 
> **Minimal repro (public API only):**
> 
> ```java
> PipeParser p = new DefaultHapiContext().getPipeParser();
> String msg = "MSH|^~\\&|LAB|ACME|EHR|HOSP|20261201083000||ORU^R01^ORU_R01|C1|P|2.5.1\r"
>     + "PID|1||12345^^^HOSP^MR||Doe^John\r"
>     + "OBR|1|ORD123|FIL456|24331-1^Lipid panel^LN|||20261201070000\r"
>     + "OBX|1|ST|RPT^Report file^L||C:\\E\\MYDOCU\\R\\1\\E\\ECG.pdf||||||F\r";
> Message m = p.parse(msg);
> System.out.println(new Terser(m).get("/.OBSERVATION/OBX-5"));
> String out = p.encode(m);
> System.out.println(out.substring(out.indexOf("OBX")).trim());
> Terser t2 = new Terser(p.parse(out));
> System.out.println(t2.get("/.OBSERVATION/OBX-5(0)") + " | " + t2.get("/.OBSERVATION/OBX-5(1)"));
> ```
> 
> **Actual:**
> ```
> C:\MYDOCU~1\ECG.pdf
> OBX|1|ST|RPT^Report file^L||C:\MYDOCU~1\ECG.pdf||||||F
> C:MYDOCU | 1ECG.pdf
> ```
> 
> **Expected:** the parsed value is correct, but `encode()` should write `C:\E\MYDOCU\R\1\E\ECG.pdf`, and re-parsing should return the same single value `C:\MYDOCU~1\ECG.pdf`.
> 
> The same thing happens with values set through the typed API. For example, `ST.setValue("C:\\Cardiology & Pulm\\echo.pdf")` is encoded as `C:\Cardiology & Pulm\echo.pdf` (raw `&`) and reads back as `C:Cardiology & Pulmecho.pdf`. A narrower case: the text `\X41\` (received as `\E\X41\E\`) is written as `\X41\`, which a hex-decoding receiver reads as `A`.
> 
> **Spec.** HL7 v2.5.1 Chapter 2 §2.7.1 says that delimiters and the escape character occurring in data are sent as `\F\ \S\ \R\ \T\ \E\`, and the §2.6.1.1 sender pseudocode escapes each of them. v2.9 §2.7.1: "When delimiters are included in any component, the delimiters SHALL be escaped." Passing a real formatting sequence (`\.br\`, `\H\`, `\Xhh\`) through unchanged is reasonable. The problem is that the pass-through does not check that the span is a well-formed sequence and contains no delimiters. One possible fix is to pass through only well-formed sequences (for example `\.` + command, `\H\`/`\N\`, `\X` + hex pairs, with no delimiter characters inside) and escape everything else.
> 
> **Clinical consequence:** a result value or report path containing a backslash (Windows paths are common in OBX-5) is silently split into repetitions or altered when an interface engine built on HAPI re-encodes the message.
> 
> Found with an independent cross-parser HL7 v2 conformance run (https://github.com/Frostbyrne/hl7v2-conformance); prepared by an AI system (Claude, Anthropic) and verified by running the snippet above.
## Status log

| Date | Thread | Status |
|---|---|---|
| 2026-12-10 | wokket/rust-hl7#48 | Maintainer thanked us and invited a run of his .NET library FastHL7 |
| 2026-12-10 | wokket/rust-hl7#48 | FastHL7 11.0.0 added to the matrix (204/222 valid, best of 14). The three `Unescape` findings were re-verified from the V11.0.0 source: `\P\` reads as P, formatting/charset escapes are stripped, and `a\\b` throws IndexOutOfRangeException. Summary posted; asked whether he wants a FastHL7 issue. https://github.com/wokket/rust-hl7/issues/48#issuecomment-7600817422 |
| 2026-12-10 | wokket/rust-hl7#48 | Closed. Fixed in commit 5fe8a06 (verified: unknown escapes kept, no panic at position 0, `$` escape character works; not yet released on crates.io). Maintainer asked for a FastHL7 ticket, filed as wokket/FastHL7#57; thank-you posted |
| 2026-12-10 | wokket/FastHL7#57 | Closed and fixed in 1e0ffd7 ("handle odd-ball encoding sequences according to the spec"). Verified from source: `\P\` gives the truncation char, `\.sp2\`/`\C..\` kept as written, empty sequence no longer throws. A fixed-commit lane is being added to the matrix; thank-you posted |
| 2026-12-10 | johnpaulett/python-hl7#64 | Added a data comment to the existing issue (still present in 0.6.0: with 3-char MSH-2, PID-5 `A&B` reads `A`), instead of opening a duplicate. https://github.com/johnpaulett/python-hl7/issues/64#issuecomment-7603396060 |
| 2026-12-10 | wokket/rust-hl7#48 | Fix released in rust-hl7 0.6.0 on crates.io. Matrix lane bumped to 0.6.0 (runner adapted to the 0.6.0 API: crate-root re-exports, `segments_by_identifier`): 183 → 208/222 valid, S1 39 → 14 |
| 2026-12-11 | wokket/FastHL7#57 | Fix released in FastHL7 11.1.0 on NuGet. Matrix lane bumped to 11.1.0 (Actions run 48713409525, dotnet only): 204 → 222/222 valid, S1 18 → 0 |
| 2026-12-12 | panates/node-hl7v2#104 | Fixed in 2.4.0. Lane bumped to 2.4.1 (Actions run 48942464888, node only; local pre-check matched): 193 → 215/222 valid, S1 14 → 0, S2 29 → 7 |
| 2026-12-12 | nHapiNET/nHapi#942 | Fixed by PR #945 (merged 2026-12-11); the lane stays on 3.2.4 until a release ships |
| 2026-12-12 | medplum/medplum#11760 | Reproduced by gauravch-code; no question asked, so no reply |
