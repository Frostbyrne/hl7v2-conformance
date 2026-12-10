#!/usr/bin/env python3
"""Reference HL7 v2 ER7 ("pipe and hat") parser and encoder, written from HL7 v2 Chapter 2.

Every rule this module implements is listed, with its section number and source URL, in oracle/RULES.md; the
comments below cite those rules as [R<n>]. The module has no dependencies outside the Python standard library.

Data model (the abstract message of Chapter 2, sections 2.5 and 2.6):

    Message.segments: list[Segment]
    Segment.name:     str (3 characters [R7])
    Segment.fields:   list[Field]; fields[0] is field 1. For MSH, field 1 is the field separator and field 2 the
                      encoding characters, both kept verbatim (never split, never unescaped) [R3][R4]
    Field:            list of repetitions; repetition: list of components; component: list of subcomponents;
                      subcomponent: str, the RAW (still escaped) text between delimiters.

A value at a path (segment occurrence, field, repetition, component, subcomponent) is the raw subcomponent text run
through unescape() [R10-R17]. An absent element is the empty string: ER7 cannot tell "not sent" from "sent empty"
[R8], while the null value is the two-character token "" [R9], which unescape() keeps as it is.

Policy axes (each is a documented choice where the standard leaves room; see RULES.md "Policy axes"):

  terminators  'strict'  : segment terminator is CR only [R1]; a LF or CRLF message is invalid.
               'lenient' : CR, LF and CRLF all end a segment (what the corpus records as the lenient reading).
  hex          'decode'  : \\Xhh..\\ is decoded to bytes, then to text with the message's character set [R14];
               'raw'     : kept as written (the standard leaves interpretation to site agreement).
  formatting   'raw'     : \\.br\\ and the other FT commands, \\H\\ \\N\\, \\Z..\\, \\C..\\, \\M..\\ are kept verbatim.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field as dc_field

CR = "\r"
SEGMENT_ID = re.compile(r"^[A-Z][A-Z0-9]{2}$")  # [R7]
HEX_BODY = re.compile(r"^[0-9A-F]+$")  # [R14]: pairs of hexadecimal digits 0-9, A-F


class ER7Error(ValueError):
    """The text is not a conformant ER7 message under the chosen policy."""


@dataclass(frozen=True)
class Delimiters:
    field: str = "|"
    component: str = "^"
    repetition: str = "~"
    escape: str | None = "\\"
    subcomponent: str | None = "&"
    truncation: str | None = None  # v2.7+ fifth encoding character [R6]

    @property
    def encoding_characters(self) -> str:
        """MSH-2 as it is written: component, repetition, escape, subcomponent, truncation [R4][R6]."""
        s = self.component + self.repetition
        for c in (self.escape, self.subcomponent, self.truncation):
            if c is None:
                break
            s += c
        return s

    def all(self) -> list[str]:
        return [c for c in (self.field, self.component, self.repetition, self.escape, self.subcomponent,
                            self.truncation) if c is not None]


@dataclass
class Segment:
    name: str
    fields: list = dc_field(default_factory=list)  # list[list[list[list[str]]]] (field -> rep -> comp -> sub)


@dataclass
class Message:
    delimiters: Delimiters
    segments: list
    charset: str = "ASCII"  # MSH-18, first repetition [R18]

    def find(self, name: str, occurrence: int = 1):
        n = 0
        for s in self.segments:
            if s.name == name:
                n += 1
                if n == occurrence:
                    return s
        return None


# ---------------------------------------------------------------------------------------------------------------------
# reading the delimiters [R2-R6]


def read_delimiters(text: str) -> tuple[Delimiters, int]:
    """Read MSH-1 and MSH-2 from the start of a message. Returns (delimiters, index just after MSH-2)."""
    if not text.startswith("MSH"):  # [R2] a message begins with MSH (batch/file headers are out of scope)
        raise ER7Error("message does not start with MSH")
    if len(text) < 5:
        raise ER7Error("message too short to hold MSH-1 and MSH-2")
    fs = text[3]  # [R3] the field separator is the 4th character
    end = text.find(fs, 4)
    stop = len(text)
    for t in ("\r", "\n"):
        i = text.find(t, 4)
        if i != -1:
            stop = min(stop, i)
    if end == -1 or end > stop:
        # MSH-2 is the last field of the segment (a message of one bare MSH); the encoding characters run to the end
        end = stop
    enc = text[4:end]
    if not 2 <= len(enc) <= 5:
        # [R4][R5]: escape and subcomponent characters may be omitted, component and repetition may not; [R6] at most
        # five characters (the truncation character is the fifth).
        raise ER7Error(f"MSH-2 has {len(enc)} characters (2 to 5 allowed)")
    chars = [fs] + list(enc)
    for c in chars:
        if c in ("\r", "\n") or c.isalnum() or ord(c) > 127 or c == " ":
            # [R18 note] delimiters are 7-bit ASCII; a letter, digit or space would make segment IDs/values ambiguous
            raise ER7Error(f"invalid delimiter {c!r}")
    if len(set(chars)) != len(chars):
        raise ER7Error("delimiters are not all different")
    d = Delimiters(field=fs, component=enc[0], repetition=enc[1],
                   escape=enc[2] if len(enc) > 2 else None,
                   subcomponent=enc[3] if len(enc) > 3 else None,
                   truncation=enc[4] if len(enc) > 4 else None)
    return d, end


# ---------------------------------------------------------------------------------------------------------------------
# parsing [R1][R7][R8]


def split_segments(text: str, terminators: str = "strict") -> list[str]:
    if terminators == "strict":
        if "\n" in text:
            raise ER7Error("LF in message: the segment terminator is CR only (strict policy)")
        parts = text.split(CR)
    elif terminators == "lenient":
        parts = re.split(r"\r\n|\r|\n", text)
    else:
        raise ValueError(terminators)
    # A terminator after the last segment is normal (every segment ends with one [R1]); the empty string after it is
    # not a segment. Empty segments in the middle are not allowed: a segment has at least its 3-character ID [R7].
    if parts and parts[-1] == "":
        parts.pop()
    for i, p in enumerate(parts):
        if p == "":
            raise ER7Error(f"empty segment at position {i + 1}")
    return parts


def split_field(raw: str, d: Delimiters) -> list:
    reps = []
    for rep in raw.split(d.repetition):
        comps = []
        for comp in rep.split(d.component):
            comps.append(comp.split(d.subcomponent) if d.subcomponent else [comp])
        reps.append(comps)
    return reps


def parse(text: str, terminators: str = "strict") -> Message:
    d, _ = read_delimiters(text)
    segs = []
    for i, line in enumerate(split_segments(text, terminators)):
        if i == 0:
            if not line.startswith("MSH" + d.field):
                raise ER7Error("first segment is not MSH")
            enc = d.encoding_characters
            if not line[4:].startswith(enc):
                raise ER7Error("MSH-2 differs from the delimiters read")
            rest = line[4 + len(enc):]
            fields = [[[[d.field]]], [[[enc]]]]  # MSH-1, MSH-2 verbatim [R3][R4]
            if rest:
                if not rest.startswith(d.field):
                    raise ER7Error("MSH-2 is not followed by the field separator")
                fields += [split_field(f, d) for f in rest[1:].split(d.field)]
            segs.append(Segment("MSH", fields))
            continue
        name, sep, rest = line.partition(d.field)
        if not SEGMENT_ID.match(name):
            raise ER7Error(f"segment {i + 1}: invalid segment ID {name!r}")
        if name == "MSH":
            raise ER7Error(f"segment {i + 1}: a second MSH inside one message")
        fields = [split_field(f, d) for f in rest.split(d.field)] if sep else []
        segs.append(Segment(name, fields))
    msg = Message(d, segs)
    cs = get_raw(msg, "MSH", 1, 18, 1, 1, 1)
    if cs:
        msg.charset = cs
    return msg


def get_raw(msg: Message, seg: str, occ: int, field: int, rep: int = 1, comp: int = 1, sub: int = 1) -> str | None:
    """Raw (escaped) text at a 1-based path; '' when the element is absent [R8]; None when the segment is absent."""
    s = msg.find(seg, occ)
    if s is None:
        return None
    if field < 1 or field > len(s.fields):
        return ""
    f = s.fields[field - 1]
    if s.name == "MSH" and field in (1, 2):
        return f[0][0][0] if (rep, comp, sub) == (1, 1, 1) else ""
    if rep > len(f):
        return ""
    r = f[rep - 1]
    if comp > len(r):
        return ""
    c = r[comp - 1]
    if sub > len(c):
        return ""
    return c[sub - 1]


# ---------------------------------------------------------------------------------------------------------------------
# escape sequences [R10-R17]

PYTHON_CODEC = {  # HL7 Table 0211 values -> Python codecs, for decoding \X..\ bytes [R14][R18]
    "ASCII": "ascii", "8859/1": "latin-1", "8859/2": "iso8859-2", "8859/5": "iso8859-5", "8859/7": "iso8859-7",
    "8859/9": "iso8859-9", "8859/15": "iso8859-15", "UNICODE UTF-8": "utf-8", "UNICODE": "utf-16",
}


@dataclass
class EscapeReport:
    """What unescape() met, by kind, so the corpus can say which policy a value depends on."""
    delimiter: int = 0   # \F\ \S\ \T\ \R\ \E\ (and \P\ when a truncation character is declared)
    hex: int = 0         # \Xhh..\ well formed
    formatting: int = 0  # \.xx..\ FT commands
    highlight: int = 0   # \H\ \N\
    local: int = 0       # \Z..\
    charset: int = 0     # \C..\ \M..\
    unknown: int = 0     # any other code, \P\ with no truncation character, malformed \X..\, empty \\
    unterminated: int = 0


def unescape(raw: str, d: Delimiters, charset: str = "ASCII", hex_policy: str = "decode",
             report: EscapeReport | None = None) -> str:
    """Decode the escape sequences of one subcomponent's raw text.

    [R10] an escape sequence is: escape char, one code character, zero or more data characters, escape char.
    [R11] \\F\\ \\S\\ \\T\\ \\R\\ \\E\\ stand for the message's delimiters; [R12] \\P\\ for the truncation character (v2.7+).
    [R14] \\Xhh..\\ is decoded (hex_policy='decode') or kept; [R13][R15][R16][R17] the others are kept verbatim.
    Unknown or malformed sequences are kept verbatim (no rule defines them; nothing is dropped).
    """
    rep = report if report is not None else EscapeReport()
    e = d.escape
    if e is None or e not in raw:
        return raw
    simple = {"F": d.field, "S": d.component, "T": d.subcomponent, "R": d.repetition, "E": e}
    if d.truncation is not None:
        simple["P"] = d.truncation
    out = []
    i, n = 0, len(raw)
    while i < n:
        ch = raw[i]
        if ch != e:
            out.append(ch)
            i += 1
            continue
        j = raw.find(e, i + 1)
        if j == -1:  # no closing escape character: not an escape sequence; keep the rest verbatim
            rep.unterminated += 1
            out.append(raw[i:])
            break
        body = raw[i + 1:j]
        seq = raw[i:j + 1]
        if len(body) == 1 and body in simple and simple[body] is not None:
            out.append(simple[body])
            rep.delimiter += 1
        elif body[:1] == "X" and len(body) >= 3 and len(body) % 2 == 1 and HEX_BODY.match(body[1:]):
            rep.hex += 1
            if hex_policy == "decode":
                data = bytes.fromhex(body[1:])
                codec = PYTHON_CODEC.get(charset.strip().upper() if charset else "ASCII", None)
                try:
                    out.append(data.decode(codec or "ascii"))
                except (UnicodeDecodeError, LookupError):
                    out.append(data.decode("latin-1"))  # one character per byte; flagged by the corpus as agreement
            else:
                out.append(seq)
        elif body[:1] == ".":
            rep.formatting += 1
            out.append(seq)
        elif body in ("H", "N"):
            rep.highlight += 1
            out.append(seq)
        elif body[:1] == "Z" and len(body) > 1:
            rep.local += 1
            out.append(seq)
        elif body[:1] in ("C", "M") and len(body) > 1 and HEX_BODY.match(body[1:]):
            rep.charset += 1
            out.append(seq)
        else:
            rep.unknown += 1
            out.append(seq)
        i = j + 1
    return "".join(out)


def escape(value: str, d: Delimiters) -> str:
    """Escape plain data for one subcomponent [R19]. The escape character is replaced first, as in the v2.9
    pseudocode (the v2.5.1 pseudocode lists it after \\F\\/\\S\\/\\R\\, which read literally would re-escape the
    sequences it had just written)."""
    e = d.escape
    if e is None:
        for c in d.all():
            if c in value:
                raise ER7Error(f"cannot escape {c!r}: the message declares no escape character")
        return value
    m = {e: f"{e}E{e}", d.field: f"{e}F{e}", d.component: f"{e}S{e}", d.repetition: f"{e}R{e}"}
    if d.subcomponent:
        m[d.subcomponent] = f"{e}T{e}"
    if d.truncation:
        m[d.truncation] = f"{e}P{e}"
    return "".join(m.get(c, c) for c in value)


# ---------------------------------------------------------------------------------------------------------------------
# encoding [R19][R20]


def trim(xs: list, empty) -> list:
    xs = list(xs)
    while xs and empty(xs[-1]):
        xs.pop()
    return xs


def _empty_comp(c):
    return all(s == "" for s in c)


def _empty_rep(r):
    return all(_empty_comp(c) for c in r)


def _empty_field(f):
    return all(_empty_rep(r) for r in f)


def normalize_field(f: list) -> list:
    """Drop trailing empty repetitions/components/subcomponents [R20]; an all-empty field becomes []."""
    out = []
    for r in f:
        out.append(trim([trim(c, lambda s: s == "") for c in r], lambda c: len(c) == 0))
    return trim(out, lambda r: len(r) == 0)


def encode(msg: Message, trailing: str = "keep") -> str:
    """Write a message as ER7 with CR terminators [R1]. trailing='keep' writes every element the model holds (the
    round trip of a parsed message is then the input text, with a final CR); trailing='trim' leaves out trailing
    empty elements as the sender rules say [R20]."""
    d = msg.delimiters
    lines = []
    for s in msg.segments:
        fields = s.fields
        if s.name == "MSH":
            body = [d.encoding_characters]
            rest = fields[2:]
        else:
            body = []
            rest = fields
        enc_fields = []
        for f in rest:
            if trailing == "trim":
                f = normalize_field(f)
            enc_fields.append(d.repetition.join(
                d.component.join((d.subcomponent or "").join(c) for c in r) for r in f))
        if trailing == "trim":
            enc_fields = trim(enc_fields, lambda x: x == "")
        if s.name == "MSH":
            lines.append("MSH" + d.field + d.field.join(body + enc_fields))
        else:
            lines.append(d.field.join([s.name] + enc_fields))
    return CR.join(lines) + CR


def structure(msg: Message, decode=None) -> list:
    """A comparable form of the message: [(name, [field...])] with trailing empties removed and, when `decode` is
    given, every subcomponent passed through it. MSH-1 and MSH-2 are left out (they are delimiters, not data)."""
    out = []
    for s in msg.segments:
        fields = s.fields[2:] if s.name == "MSH" else s.fields
        fs = []
        for f in fields:
            f = normalize_field(f)
            if decode:
                f = [[[decode(x) for x in c] for c in r] for r in f]
            fs.append(f)
        out.append((s.name, trim(fs, lambda x: x == [])))
    return out


if __name__ == "__main__":
    import json
    import sys
    t = sys.stdin.read()
    m = parse(t, sys.argv[1] if len(sys.argv) > 1 else "strict")
    print(json.dumps({"delimiters": m.delimiters.__dict__, "charset": m.charset,
                      "segments": [[s.name, s.fields] for s in m.segments]}, ensure_ascii=False, indent=1))
