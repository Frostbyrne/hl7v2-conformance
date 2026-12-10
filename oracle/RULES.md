# Encoding rules the oracle implements

`oracle/er7.py` is a reference ER7 ("pipe and hat") parser and encoder written from HL7 Version 2 Chapter 2
("Control"). This file lists every rule it implements and every choice it makes where the standard leaves room.

**Sources.** HL7 Version 2 is published by HL7 International. The text quoted here was read from the HL7 Europe
mirror of the standard:

* **[v2.5.1]** HL7 v2.5.1 Chapter 2: <https://www.hl7.eu/HL7v2x/v251/std251/ch02.html>; Chapter 2A (data types): <https://www.hl7.eu/HL7v2x/v251/std251/ch02a.html>
* **[v2.7]** HL7 v2.7 Chapter 2: <https://www.hl7.eu/HL7v2x/v27/std27/ch02.html>
* **[v2.8]** HL7 v2.8 Chapter 2: <https://www.hl7.eu/HL7v2x/v28/std28/ch02.html>
* **[v2.9]** HL7 v2.9 Chapter 2: <https://www.hl7.eu/HL7v2x/v29/std29/ch02.html>

Section numbers differ between versions, so each rule gives the section in each version it was checked in. Quotes are
short and exact, apart from whitespace.

## Rules

| id | rule | where | oracle |
|---|---|---|---|
| R1 | "The segment terminator is always a carriage return (in ASCII, a hex 0D)." Figure 2-1: "Terminates a segment record. This value cannot be changed by implementers." | v2.5.1 §2.5.4 and Figure 2-1; v2.9 §2.5.4, §2.6 | `split_segments`: CR only (strict). LF is a policy axis, see below. |
| R2 | The delimiters are "defined in the MSH segment"; receivers "use the agreed upon delimiters, as they appear in the Message Header segment (MSH), to parse the message." Every message structure begins with MSH. | v2.5.1 §2.5.4, §2.15.9 | `read_delimiters`: a message must start with `MSH`. |
| R3 | The field separator is "in the 4th character position" of MSH; MSH-1 "serves as the separator and defines the character to be used as a separator for the rest of the message." | v2.5.1 §2.5.4, §2.15.9.1 | `read_delimiters`: `text[3]`. MSH-1 is that character, kept verbatim. |
| R4 | MSH-2 holds "the component separator, repetition separator, escape character, and subcomponent separator" in that order; "The delimiter values used in the MSH segment are the delimiter values used throughout the entire message." | v2.5.1 §2.15.9.2, §2.5.4 | MSH-2 is read per message and kept verbatim (never split or unescaped); every later split uses it. |
| R5 | Escape character: "If no escape characters are used in a message, this character may be omitted. However, it must be present if subcomponents are used in the message." Subcomponent separator: "If there are no subcomponents, this character may be omitted." | v2.5.1 Figure 2-1 (the v2.9 figure no longer has these sentences, and v2.9 MSH-2 "contains five characters") | MSH-2 of 2 or 3 characters is valid; then there is no escape and/or no subcomponent splitting. The corpus's 2- and 3-character cases declare MSH-12 = 2.5.1. |
| R6 | From v2.7, MSH-2 "contains five characters ... the component separator, repetition separator, escape character, subcomponent separator, and truncation character. Recommended values are ^~\\&#". "The truncation character only represents truncation when it appears as the last character of a truncatable field." | v2.9 §2.14.9.2, Figure 2-1, §2.5.5.2; v2.7 §2.5.5.2, §2.6 | A fifth MSH-2 character is the truncation character. It is not a separator: a literal `#` in data stays data (its meaning as "truncated" is an application matter). More than 5 characters is invalid. |
| R7 | "Each segment is identified by a unique three-character code known as the Segment ID." "All segment ID codes beginning with the letter Z are reserved for locally defined segments." | v2.5.1 §2.5.2 | Segment IDs must match `[A-Z][A-Z0-9]{2}`. Z-segments are ordinary segments. |
| R8 | Recipient rules: "treat fields and components that are expected but were not included in a segment as not present"; "ignore segments, fields, components, subcomponents, and extra repetitions of a field that are present but were not expected." | v2.5.1 §2.6.2; v2.9 §2.6.2 | An absent element reads as the empty string. ER7 cannot tell "omitted" from "sent empty" (`\|\|`). |
| R9 | "Sending the null value, which is transmitted as two double quote marks (\"\"), is different from omitting an optional data field ... If the null value is sent, the old value should be changed to null." | v2.5.1 §2.5.3 | The value `""` is kept as the two-character token. A parser that returns empty for it has lost the null/omitted distinction. |
| R10 | "An escape sequence consists of the escape character followed by an escape code ID of one character, zero (0) or more data characters, and another occurrence of the escape character." The escape character is "whatever display ASCII character is specified in the <escape character> component of MSH-2". | v2.5.1 §2.7.1; v2.9 §2.7.1 | `unescape` scans for the message's escape character, not a hard-coded `\`. |
| R11 | `\F\` field separator, `\S\` component separator, `\T\` subcomponent separator, `\R\` repetition separator, `\E\` escape character. "The escape sequences for field separator, component separator, subcomponent separator, repetition separator, and escape character are also valid within an ST data field." In v2.9: "When delimiters are included in any component, the delimiters SHALL be escaped." | v2.5.1 §2.7.1, §2.7.4; v2.9 §2.7.1, §2.7.5 | Decoded to the message's own delimiters, in every field. |
| R12 | v2.8 adds `\P\` truncation character (v2.9 wording): "When the last character of a value that is expected to be truncated is the truncation character, the truncation character SHALL be escaped." Example: conformance length 6, original `abcde#` is sent as `abcde\P\`. | v2.8 and v2.9 §2.7.1 (table), §2.7.2, §2.7.5, §2.6.1 pseudocode. v2.7 §2.7.1 says the truncation character's escape sequence is valid in ST but its table has no `\P\` (first tabulated in v2.8). The corpus's 5-character messages declare MSH-12 = 2.8 | `\P\` decodes to the declared truncation character. With a 4-character MSH-2 there is no truncation character and `\P\` is an unknown sequence (kept). |
| R13 | `\H\` start highlighting, `\N\` normal text; "leaving the method of doing so to the receiving application". | v2.5.1 §2.7.1, §2.7.3; v2.9 §2.7.4 | Kept verbatim (a presentation instruction, not data). |
| R14 | `\Xdddd...\`: "the X should be followed by 1 or more pairs of hexadecimal digits (0, 1, . . . , 9, A, . . . , F). Consecutive pairs of the hexadecimal digits represent 8-bit binary values. The interpretation of the data is entirely left to an agreement between the sending and receiving applications". | v2.5.1 §2.7.5; v2.9 §2.7.6 (SHALL) | Policy axis `hex`: decoded to bytes then to text in the MSH-18 character set, or kept. Lower-case digits or an odd number of digits are not a hex sequence (kept as unknown). |
| R15 | FT formatting commands: "Each command begins with the "." (period) character": `.sp`, `.br`, `.fi`, `.nf`, `.in`, `.ti`, `.sk`, `.ce`. | v2.5.1 §2.7.6; v2.9 §2.7.7 | Kept verbatim (presentation). The corpus also accepts a rendering of `\.br\` as a line break (see below). |
| R16 | `\Zdddd...\` "locally defined escape sequence"; "interpretation ... left to an agreement". | v2.5.1 §2.7.1, §2.7.7 | Kept verbatim. |
| R17 | `\Cxxyy\` and `\Mxxyyzz\` character set switches. | v2.5.1 §2.7.2; v2.9 §2.7.3 | Kept verbatim (no corpus case switches the character set). |
| R18 | MSH-18: "If the field is left blank, the character set in use is understood to be the 7-bit ASCII set"; `UNICODE UTF-8` is a Table 0211 value. "this standard always speaks in terms of character position, not byte offset ... delimiter characters should always have representation in the standard 7-bit ASCII character set". | v2.5.1 §2.15.9.18 | Messages are handled as Unicode text (runners read the files as UTF-8). Delimiters must be 7-bit ASCII, not letters/digits/space, and all different. |
| R19 | Sender pseudocode, per subcomponent: `substitute( field_separator, \F\ ); substitute( component_separator, \S\ ); substitute( repetition_separator, \R\ ); substitute( escape_character, \E\ ); substitute( subcomponent_separator, \T\ );`. v2.9 moves the escape character first and adds `substitute (truncation_character, \P\ )`. | v2.5.1 §2.6.1.1; v2.9 §2.6.1 | `escape`: escape character first (the v2.9 order; the v2.5.1 order, read literally, would re-escape the `\` of `\F\`). The truncation character is escaped wherever it appears in data (always safe; v2.9 requires it only at the end of a value at its maximum length). |
| R20 | Sender: "break if last ( populated field )"; "if not last ( populated occurrence ) print repetition_separator"; same for components and subcomponents. | v2.5.1 §2.6.1.1 | Trailing empty elements carry no data: the round-trip comparison ignores them. `encode(trailing="keep")` writes the model as parsed (so a parse/encode round trip returns the input). |
| R21 | "No escape sequence may contain a nested escape sequence." | v2.5.1 §2.7.1; v2.9 §2.7.1 | An escape sequence ends at the next escape character. |
| R22 | ST: "String data is left justified with trailing blanks optional." TX: "Leading spaces should be included. Trailing spaces should be removed." | v2.5.1 Chapter 2A, ST and TX data types | The oracle keeps values as sent; a value with its trailing spaces removed is an accepted alternative (`trailing-spaces-removed`). |

## Policy axes (where the standard leaves room)

* **Segment terminator (R1).** The standard says CR, always. LF and CRLF are common in files and in practice, and many
  parsers accept them. Cases with LF or CRLF terminators are *policy* cases: a parser may reject them (counted as
  `policy-reject`, not a failure), or read them leniently (LF and CRLF end a segment), in which case its values must be
  the lenient reading. Reading an LF message as one long segment, so that later segments' data lands inside a field of
  MSH, is counted as a wrong value.
* **Hex escapes (R14).** Both decoding and keeping `\Xhh\` are accepted. Decoded bytes ≥ 0x80 are read in the
  MSH-18 character set (UTF-8 for `UNICODE UTF-8`).
* **Presentation escapes (R13, R15, R16, R17).** Keeping them verbatim is the oracle's value. The corpus also accepts,
  as named alternatives, `\.br\` rendered as a line break (`\n`, `\r\n` or `\r`) and `\H\`/`\N\` removed, because some
  parsers document rendering these. Dropping other content is never accepted.
* **Unknown and malformed sequences** (`\Q\`, `\\`, lower-case hex, `\P\` without a truncation character, a lone
  escape character with no closing one): no rule defines a meaning, so the oracle keeps the text as written. A parser
  that rejects the message is counted as `policy-reject`; one that drops or changes the text gives a wrong value.
* **Null value (R9).** `""` must come back as the two-character token. Returning an empty string is reported as the
  sub-class `null-collapsed` of a wrong value.
* **Raw versus unescaped values.** The oracle's value is the unescaped value. Some libraries document that their
  accessor returns the raw escaped text and offer a separate unescape function; runners call that function when the
  library has one. When a library has none and documents returning raw text, a raw value is reported as `by design`
  (it is still listed, but not as a bug).
