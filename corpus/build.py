#!/usr/bin/env python3
"""Build the corpus: corpus/msg/<id>.hl7 (the exact bytes, UTF-8) and corpus/cases.jsonl.

    python3 -I corpus/build.py

Every message is written from a structured model by this file's own small writer (`Writer`, independent of the
oracle's encoder). Data leaves are either Plain (unescaped data; the writer escapes it for the message's delimiters)
or Raw (escape sequences written on purpose, with {E} {F} {S} {R} {T} {P} standing for the message's escape and
delimiter characters). For every Plain leaf the builder asserts that the oracle's unescaped value equals the data
it put in: two independent paths must agree before a case is written. Expected values for Raw leaves are written by
hand in the case table below and are also asserted against the oracle.
"""
import hashlib
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "oracle"))
import er7  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------------
# delimiter sets


class DSet:
    def __init__(self, name, f, c, r, e, s, t, version):
        self.name, self.f, self.c, self.r, self.e, self.s, self.t, self.version = name, f, c, r, e, s, t, version

    @property
    def enc(self):
        return "".join(x for x in (self.c, self.r, self.e, self.s, self.t) if x)

    def esc_map(self):
        return {"E": self.e, "F": self.f, "S": self.c, "R": self.r, "T": self.s, "P": self.t}


DSETS = {
    "std": DSet("std", "|", "^", "~", "\\", "&", None, "2.5.1"),       # MSH|^~\&
    "std5": DSet("std5", "|", "^", "~", "\\", "&", "#", "2.8"),        # MSH|^~\&#  (v2.7+ truncation character)
    "alt": DSet("alt", "|", "!", "@", "$", "%", "^", "2.8"),           # MSH|!@$%^  (every encoding character moved)
    "star": DSet("star", "*", "^", "~", "\\", "&", None, "2.5.1"),     # MSH*^~\&   (non-default field separator)
    "min3": DSet("min3", "|", "^", "~", "\\", None, None, "2.5.1"),    # MSH|^~\    (no subcomponent separator)
    "min2": DSet("min2", "|", "^", "~", None, None, None, "2.5.1"),    # MSH|^~     (no escape, no subcomponents)
}


class Plain(str):
    """Data, unescaped. The writer escapes it."""


class Raw(str):
    """Text written verbatim after {E}/{F}/{S}/{R}/{T}/{P} substitution."""


def write_leaf(x, d: DSet):
    if isinstance(x, Raw):
        out = str(x)
        for k, v in d.esc_map().items():
            if "{" + k + "}" in out:
                if v is None:
                    raise ValueError(f"raw leaf needs {k} but set {d.name} has none")
                out = out.replace("{" + k + "}", v)
        return out
    s = str(x)
    if d.e is None:
        for ch in (d.f, d.c, d.r):
            assert ch not in s, (s, d.name)
        return s
    m = {d.e: d.e + "E" + d.e, d.f: d.e + "F" + d.e, d.c: d.e + "S" + d.e, d.r: d.e + "R" + d.e}
    if d.s:
        m[d.s] = d.e + "T" + d.e
    if d.t:
        m[d.t] = d.e + "P" + d.e
    return "".join(m.get(ch, ch) for ch in s)


def write_field(v, d: DSet):
    """v: str (one leaf) | list of reps; rep: str | list of comps; comp: str | list of subs."""
    if isinstance(v, str):
        v = [v]
    reps = []
    for rep in v:
        if isinstance(rep, str):
            rep = [rep]
        comps = []
        for comp in rep:
            if isinstance(comp, str):
                comp = [comp]
            if len(comp) > 1 and d.s is None:
                raise ValueError("subcomponents in a set without subcomponent separator")
            comps.append((d.s or "").join(write_leaf(Plain(x) if not isinstance(x, (Plain, Raw)) else x, d)
                                          for x in comp))
        reps.append(d.c.join(comps))
    return d.r.join(reps)


def write_message(segs, d: DSet, term="\r", final=True):
    lines = []
    for name, fields in segs:
        if name == "MSH":
            lines.append("MSH" + d.f + d.enc + d.f + d.f.join(write_field(x, d) for x in fields))
        elif fields is None:
            lines.append(name)
        else:
            lines.append(d.f.join([name] + [write_field(x, d) for x in fields]))
    return term.join(lines) + (term if final else "")


def leaves(v):
    """Yield (rep, comp, sub, leaf) 1-based for a field value in the model."""
    if isinstance(v, str):
        v = [v]
    for ri, rep in enumerate(v, 1):
        if isinstance(rep, str):
            rep = [rep]
        for ci, comp in enumerate(rep, 1):
            if isinstance(comp, str):
                comp = [comp]
            for si, x in enumerate(comp, 1):
                yield ri, ci, si, x


# ---------------------------------------------------------------------------------------------------------------------
# base messages


def msh(d: DSet, mtype, ctrl, charset="UNICODE UTF-8"):
    # MSH-3 .. MSH-18 (MSH-1 and MSH-2 are written by write_message)
    return ("MSH", ["LAB", [["ACME", "1.2.3.4", "ISO"]], "EHR", "HOSP", "20261201083000", "",
                    [mtype], ctrl, "P", d.version, "", "", "AL", "NE", "", charset])


def oru(d, ctrl, obx5=None, obx_type="ST", nte=None, extra=None, n_obx=3, pid5=None, charset="UNICODE UTF-8"):
    segs = [msh(d, ["ORU", "R01", "ORU_R01"], ctrl, charset),
            ("PID", ["1", "", [["12345", "", "", ["HOSP", "1.2.840.1", "ISO"], "MR"], ["98765", "", "", "SSA", "SS"]],
                     "", [pid5 or ["Doe", "John", "Q", "Jr"]], "", "19700101", "M", "", "",
                     [["123 Main St", "", "Springfield", "IL", "62701", "USA"]], "", "(555)555-1234"]),
            ("PV1", ["1", "O", [["CLINIC", "101", "A"]]]),
            ("ORC", ["RE", "ORD123", "FIL456"]),
            ("OBR", ["1", "ORD123", "FIL456", [["24331-1", "Lipid panel", "LN"]], "", "", "20261201070000"])]
    analytes = [("2093-3", "Cholesterol", "195", "mg/dL", "<200"), ("2571-8", "Triglyceride", "120", "mg/dL", "<150"),
                ("2085-9", "HDL", "55", "mg/dL", ">40"), ("13457-7", "LDL calc", "116", "mg/dL", "<130")]
    for i in range(n_obx):
        code, name, val, unit, rng = analytes[i % len(analytes)]
        vtype, v = "NM", val
        if i == 1 and obx5 is not None:
            vtype, v = obx_type, obx5
        segs.append(("OBX", [str(i + 1), vtype, [[code, name, "LN"]], "", v, unit, rng, "N", "", "", "F"]))
        if i == 1 and nte is not None:
            segs.append(("NTE", ["1", "L", nte]))
    if extra:
        segs.extend(extra)
    return segs


def adt(d, ctrl, pid5=None, pid_extra=None, nk1=None, extra=None, charset="UNICODE UTF-8"):
    pid = ["1", "", [["555-44-3333", "", "", "HOSP", "MR"]], "", [pid5 or ["Smith", "Anna", "", "", "Dr"]], "",
           "19851224", "F", "", "", [["9 Elm Rd", "Apt 2", "Portland", "OR", "97201"]]]
    if pid_extra:
        for k, v in pid_extra.items():
            while len(pid) < k:
                pid.append("")
            pid[k - 1] = v
    segs = [msh(d, ["ADT", "A01", "ADT_A01"], ctrl, charset),
            ("EVN", ["A01", "20261201090000"]),
            ("PID", pid)]
    for i, n in enumerate(nk1 or [[["Smith", "Bob"]]], 1):
        segs.append(("NK1", [str(i), n, [["SPO", "Spouse", "HL70063"]]]))
    segs.append(("PV1", ["1", "I", [["W3", "312", "B"]], "", "", "", [["1234", "Welby", "Marcus"]]]))
    if extra:
        segs.extend(extra)
    return segs


# ---------------------------------------------------------------------------------------------------------------------
# cases. Each entry: id, base builder, the delimiter sets it is written in, the target paths (with hand-written
# expected values for Raw leaves), category. Expected values for Raw leaves use the set's delimiters via {F} etc.

STD_PATHS = ["MSH-9.1", "MSH-9.2", "MSH-10", "MSH-12"]

CASES = []


def case(cid, build, sets, paths, category, desc, kind="valid", policy=None, accept=None):
    CASES.append(dict(id=cid, build=build, sets=sets, paths=paths, category=category, desc=desc, kind=kind,
                      policy=policy, accept=accept or {}))


ALL4 = ["std", "std5", "alt", "star"]

# --- delimiter characters inside lab values (Plain: the writer escapes them) -----------------------------------------
for cid, val, desc in [
    ("amp", "A&B Labs", "ampersand in an ST value"),
    ("caret", "5^2 cells", "caret in an ST value"),
    ("tilde", "~7.5 approx", "tilde in an ST value"),
    ("pipe", "ratio 3|4", "pipe in an ST value"),
    ("backslash", "C:\\lab\\out.txt", "backslash in an ST value"),
    ("allchars", "a|b^c~d\\e&f#g", "every default delimiter in one value"),
    ("bang", "!@$%^ stars*", "the alt set's delimiters in one value"),
    ("onlyesc", "\\", "a value that is one backslash"),
    ("pipes2", "||", "a value that is two pipes"),
    ("hashend", "Ref 123#", "value ending with #"),
    ("hashmid", "Lot #42 B", "# in the middle of a value"),
]:
    case(f"oru-{cid}", lambda d, v=val: oru(d, "C1", obx5=Plain(v)), ALL4,
         ["OBX(2)-5", "OBX(2)-3.2", "OBX(3)-5"], "delimiter-in-data", desc)

for cid, val, desc in [
    ("amp-nm", "<5&>2", "ampersand and angle brackets in a reference range"),
    ("caret-range", "3.5^5.0", "caret in a reference range (OBX-7)"),
]:
    case(f"oru-{cid}", lambda d, v=val: oru(d, "C2", extra=[("OBX", ["4", "NM", [["777-1", "Odd", "LN"]], "", "1",
                                                                      "mmol/L", Plain(v), "H", "", "", "F"])]),
         ALL4, ["OBX(4)-7", "OBX(4)-8"], "delimiter-in-data", desc)

# --- data that looks like escape sequences -----------------------------------------------------------------------------
for cid, val, desc in [
    ("lit-F", "\\F\\", "the literal text \\F\\ (written \\E\\F\\E\\)"),
    ("lit-X", "\\X41\\", "the literal text \\X41\\ (written \\E\\X41\\E\\)"),
    ("lit-br", "a\\.br\\b", "the literal text \\.br\\ (written escaped)"),
    ("lit-EE", "\\\\", "two backslashes"),
    ("lit-ETE", "x\\T\\y&z", "literal \\T\\ next to a real ampersand"),
]:
    case(f"oru-{cid}", lambda d, v=val: oru(d, "C3", obx5=Plain(v)), ["std", "std5", "star"],
         ["OBX(2)-5"], "escape-lookalike", desc)
case("oru-alt-backslash-F", lambda d: oru(d, "C3", obx5=Plain("\\F\\ and \\S\\ and A&B")), ["alt"], ["OBX(2)-5"],
     "escape-lookalike", "with $ as escape character, \\F\\ and & are plain data")

# --- escape sequences written on purpose (Raw) --------------------------------------------------------------------------
RAWS = [
    # id, raw OBX-5, obx type, expected (decode policy), category, desc, accept(name -> value), sets
    ("esc-F", "180 {E}F{E}90 - 200{E}F{E}", "ST", "180 {F}90 - 200{F}", "escape-delimiter", "\\F\\ pair (spec 2.7.4 example)", {}, ALL4),
    ("esc-S", "{E}S{E}----{E}S{E}", "ST", "{S}----{S}", "escape-delimiter", "\\S\\ pair (spec 2.7.4 example)", {}, ALL4),
    ("esc-R", "a{E}R{E}b", "ST", "a{R}b", "escape-delimiter", "\\R\\", {}, ALL4),
    ("esc-T", "a{E}T{E}b", "ST", "a{T}b", "escape-delimiter", "\\T\\", {}, ["std", "std5", "alt", "star"]),
    ("esc-E", "C:{E}E{E}tmp", "ST", "C:{E}tmp", "escape-delimiter", "\\E\\", {}, ALL4),
    ("esc-EF-literal", "{E}E{E}F{E}E{E}", "ST", "{E}F{E}", "escape-delimiter", "\\E\\F\\E\\ is the text \\F\\, not a pipe", {}, ALL4),
    ("esc-EX-literal", "{E}E{E}X41{E}E{E}", "ST", "{E}X41{E}", "escape-delimiter", "\\E\\X41\\E\\ is the text \\X41\\", {}, ALL4),
    ("esc-adjacent", "{E}F{E}{E}S{E}{E}R{E}{E}E{E}", "ST", "{F}{S}{R}{E}", "escape-delimiter", "four sequences back to back", {}, ALL4),
    ("esc-only", "{E}F{E}", "ST", "{F}", "escape-delimiter", "a value that is only \\F\\", {}, ALL4),
    ("esc-P", "abcde{E}P{E}", "ST", "abcde{P}", "escape-truncation", "\\P\\ with a declared truncation character (v2.9 2.7.2 example)", {}, ["std5", "alt"]),
    ("esc-P-mid", "a{E}P{E}b", "ST", "a{P}b", "escape-truncation", "\\P\\ in the middle", {}, ["std5", "alt"]),
    ("esc-P-v25", "abcde\\P\\", "ST", "abcde\\P\\", "escape-truncation", "\\P\\ in a v2.5.1 message (no truncation character): unknown sequence", {"P-as-#": "abcde#"}, ["std"]),
    ("trunc-literal-end", "abcde{P}", "ST", "abcde{P}", "escape-truncation", "unescaped truncation character at the end (marks truncation; still data)", {}, ["std5", "alt"]),
    ("hex-ascii", "{E}X41{E}BC", "ST", "ABC", "escape-hex", "\\X41\\ (ASCII)", {}, ALL4),
    ("hex-multi", "{E}X414243{E}", "ST", "ABC", "escape-hex", "\\X414243\\ (three bytes)", {}, ALL4),
    ("hex-crlf", "line1{E}X0D0A{E}line2", "TX", "line1\r\nline2", "escape-hex", "\\X0D0A\\ line break", {}, ALL4),
    ("hex-utf8", "M{E}XC3BC{E}ller", "ST", "M\u00fcller", "escape-hex", "\\XC3BC\\ = UTF-8 u-umlaut (MSH-18 UNICODE UTF-8)", {"hex-latin1": "M\u00c3\u00bcller"}, ["std", "std5", "alt"]),
    ("hex-lower", "{E}x41{E}", "ST", "{E}x41{E}", "escape-malformed", "lower-case x: not a hex sequence", {}, ["std"]),
    ("hex-lowdigits", "{E}X4a{E}", "ST", "{E}X4a{E}", "escape-malformed", "lower-case hex digits", {"hex-decoded": "J"}, ["std"]),
    ("hex-odd", "{E}X414{E}", "ST", "{E}X414{E}", "escape-malformed", "odd number of hex digits", {}, ["std"]),
    ("fmt-br", "Line one{E}.br{E}Line two", "FT", "Line one{E}.br{E}Line two", "escape-formatting", "\\.br\\ in FT", {}, ALL4),
    ("fmt-fig23", "{E}.in+4{E}{E}.ti-4{E} 1. Normal.{E}.br{E}{E}.ti-4{E} 2. Minimal ground glass.{E}.in-4{E}", "FT",
     "{E}.in+4{E}{E}.ti-4{E} 1. Normal.{E}.br{E}{E}.ti-4{E} 2. Minimal ground glass.{E}.in-4{E}", "escape-formatting", "spec Figure 2-3 style", {}, ["std", "alt"]),
    ("fmt-sp", "A{E}.sp2{E}B{E}.ce{E}C", "FT", "A{E}.sp2{E}B{E}.ce{E}C", "escape-formatting", "\\.sp2\\ and \\.ce\\", {}, ["std"]),
    ("hl", "TOTAL CHOLESTEROL {E}H{E}240*{E}N{E} [90 - 200]", "TX", "TOTAL CHOLESTEROL {E}H{E}240*{E}N{E} [90 - 200]", "escape-formatting", "\\H\\ \\N\\ (spec 2.7.3 example)", {}, ["std", "std5", "alt"]),
    ("local-Z", "abc{E}Zfoo{E}def", "TX", "abc{E}Zfoo{E}def", "escape-other", "\\Zfoo\\ local sequence", {}, ["std", "alt"]),
    ("charset-C", "{E}C2842{E}ASCII", "ST", "{E}C2842{E}ASCII", "escape-other", "\\C2842\\ character set switch", {}, ["std"]),
    ("unknown-Q", "a{E}Q{E}b", "ST", "a{E}Q{E}b", "escape-malformed", "unknown code \\Q\\", {}, ["std", "alt"]),
    ("empty-esc", "a{E}{E}b", "ST", "a{E}{E}b", "escape-malformed", "empty sequence \\\\", {}, ["std"]),
    ("unterminated", "50 mg{E}F", "ST", "50 mg{E}F", "escape-malformed", "escape character with no closing one", {}, ["std", "alt"]),
]
for cid, raw, vt, exp, cat, desc, acc, sets in RAWS:
    malformed = cat == "escape-malformed" or cid == "esc-P-v25"  # \P\ is not defined before v2.8
    case(f"oru-{cid}", lambda d, r=raw, t=vt: oru(d, "C4", obx5=Raw(r), obx_type=t), sets,
         [("OBX(2)-5", exp)], cat, desc, kind="policy" if malformed else "valid",
         policy="malformed-escape" if malformed else None, accept={"OBX(2)-5": acc} if acc else None)

# escapes in components/subcomponents and other fields
case("oru-esc-in-subcomp", lambda d: oru(d, "C5", extra=[("OBX", ["4", "CWE", [[[Raw("A{E}T{E}B"), "C"], Raw("Name {E}S{E} x"), "L"]]])]),
     ["std", "std5", "alt", "star"], [("OBX(4)-3.1.1", "A{T}B"), ("OBX(4)-3.1.2", "C"), ("OBX(4)-3.2", "Name {S} x"), "OBX(4)-3.3"],
     "escape-delimiter", "escaped subcomponent separator inside a subcomponent")
case("oru-msh-escape", lambda d: [("MSH", ["LAB", [["ACME", "1.2.3.4", "ISO"]], Raw("EHR{E}T{E}X"), "HOSP", "20261201083000", "",
                                            [["ORU", "R01", "ORU_R01"]], "C6", "P", d.version])] + oru(d, "C6")[1:],
     ["std", "std5", "alt"], [("MSH-5", "EHR{T}X"), "MSH-9.3", "MSH-11"], "escape-delimiter", "escape sequence in an MSH field")
case("oru-nte-br", lambda d: oru(d, "C7", nte=Raw("Specimen hemolyzed.{E}.br{E}Repeat requested{E}F{E}see note.")),
     ["std", "std5", "alt"], [("NTE-3", "Specimen hemolyzed.{E}.br{E}Repeat requested{F}see note."), "NTE-2"], "escape-formatting",
     "NTE free text with \\.br\\ and \\F\\")
case("oru-nte-free", lambda d: oru(d, "C8", nte=Plain("Pt states: \"no fasting\"; (sample @ 07:10) <recheck> 50% [ok]! {x}*")),
     ALL4, ["NTE-3"], "delimiter-in-data", "NTE free text with punctuation")

# --- null values, empty and trailing elements --------------------------------------------------------------------------
case("adt-null", lambda d: adt(d, "D1", pid_extra={8: Raw('""'), 9: "", 13: [Raw('""')]}),
     ["std", "std5", "alt", "star"], [("PID-8", '""'), "PID-9", ("PID-13", '""'), "PID-7", "PID-30"], "null", "\"\" null versus empty")
case("oru-null-obx", lambda d: oru(d, "D2", obx5=Raw('""')), ["std", "alt"], [("OBX(2)-5", '""'), "OBX(2)-6"], "null",
     "\"\" as an OBX-5 value")
case("adt-null-comp", lambda d: adt(d, "D3", pid5=["Smith", Raw('""'), "", "", ""]), ["std", "alt"],
     [("PID-5.2", '""'), "PID-5.3", "PID-5.1"], "null", "\"\" in a component")
case("adt-trailing", lambda d: [(n, f + ([""] * 4 if n in ("PID", "EVN") else [])) for n, f in
                                adt(d, "D4", pid5=["Smith", "Anna", "", "", ""], nk1=[[["Smith", "Bob", "", ""]]])],
     ALL4, ["PID-5.1", "PID-5.2", "PID-5.5", "PID-11.5", "EVN-2", "NK1-2.2", "PV1-7.3"], "trailing-empty",
     "trailing empty fields and components")
case("adt-trailing-reps", lambda d: adt(d, "D5", pid_extra={3: [["A1", "", "", "HOSP"], "", ""], 13: [["555", "PRN"], ["", ""]]}),
     ["std", "std5", "alt", "star"], ["PID-3(1).1", "PID-3(2).1", "PID-3(3).1", "PID-13(1).2", "PID-13(2).1"], "trailing-empty",
     "trailing empty repetitions")
case("adt-trailing-subs", lambda d: adt(d, "D6", pid_extra={3: [["A1", "", "", ["HOSP", "", ""]]]}),
     ["std", "std5", "alt", "star"], ["PID-3.4.1", "PID-3.4.2", "PID-3.5"], "trailing-empty", "trailing empty subcomponents")
case("adt-empty-reps", lambda d: adt(d, "D7", pid_extra={3: ["", "", ["X9", "", "", "HOSP"]]}),
     ["std", "alt"], ["PID-3(1).1", "PID-3(2).1", "PID-3(3).1", "PID-3(3).4"], "trailing-empty", "leading empty repetitions")
case("adt-bare-segment", lambda d: adt(d, "D8", extra=[("ZZZ", None), ("ZZ1", ["a"])]), ["std", "alt"],
     ["ZZZ-1", "ZZ1-1", "PV1-2"], "z-segment", "segment with no fields at all")

# --- repetition, components, subcomponents ----------------------------------------------------------------------------
case("oru-subcomp", lambda d: oru(d, "E1"), ALL4,
     ["PID-3(1).4.1", "PID-3(1).4.2", "PID-3(1).4.3", "PID-3(2).4", "PID-3(2).5", "PID-11.3", "PID-5.4"],
     "structure", "subcomponents and repetitions in PID")
case("oru-many-obx", lambda d: oru(d, "E2", n_obx=30), ["std", "alt"],
     ["OBX(1)-5", "OBX(17)-3.2", "OBX(30)-1", "OBX(30)-5", "OBX(29)-6"], "structure", "30 OBX segments")
case("adt-nk1-reps", lambda d: adt(d, "E3", nk1=[[["Smith", "Bob"]], [["Smith", "Cara"]], [["Jones", "Dee"]]],
                                   pid_extra={5: [["Smith", "Anna"], ["Brown", "Anna", "", "", "", "", "M"]]}),
     ["std", "std5", "alt", "star"], ["NK1(3)-2.1", "NK1(2)-2.2", "PID-5(2).1", "PID-5(2).7", "NK1(3)-1"], "structure",
     "repeated segments and field repetitions")

# --- Z segments ---------------------------------------------------------------------------------------------------------
case("adt-zseg", lambda d: adt(d, "F1", extra=[("ZPV", ["1", [["VIP", Plain("A&B^C")], ["NOPUB", "x"]], Raw("{E}F{E}flag")]),
                                              ("ZAL", ["1", Plain("peanut ~ shellfish")])]),
     ALL4, ["ZPV-2(1).2", "ZPV-2(2).1", ("ZPV-3", "{F}flag"), "ZAL-2"], "z-segment", "Z-segments with escapes")
case("oru-zseg-mid", lambda d: oru(d, "F2")[:3] + [("ZLB", ["1", Plain("site|B")])] + oru(d, "F2")[3:], ["std", "alt"],
     ["ZLB-2", "OBX(1)-5", "PV1-3.1"], "z-segment", "Z-segment between standard segments")

# --- long fields, Unicode ----------------------------------------------------------------------------------------------
LONG = "".join(f"Line {i:05d}: the quick brown fox & the lazy dog ^ ok. " for i in range(1600))  # ~ 80 000 chars
case("oru-long", lambda d: oru(d, "G1", obx5=Plain(LONG), obx_type="TX"), ["std", "alt"], ["OBX(2)-5", "OBX(3)-5"],
     "long-field", "an 80 000-character TX value with escaped delimiters")
case("oru-long-pdf", lambda d: oru(d, "G2", obx5=[["", "AP", "PDF", "Base64", Plain(("JVBERi0xLjQK" * 2000) + "==")]], obx_type="ED"),
     ["std"], ["OBX(2)-5.5", "OBX(2)-5.3", "OBX(2)-5.4"], "long-field", "ED value, 24 000 characters of base64")
for cid, name, desc in [
    ("utf8-latin", ["M\u00fcller", "Zo\u00eb", "\u00c9lise"], "Latin-1 range names"),
    ("utf8-greek", ["\u03a9\u03bc\u03ad\u03b3\u03b1", "\u0391\u03bb\u03c6\u03b1"], "Greek names"),
    ("utf8-cjk", ["\u5c71\u7530", "\u592a\u90ce"], "CJK names"),
    ("utf8-emoji", ["Nguy\u1ec5n", "\U0001F600 Smile"], "astral-plane character (surrogate pair in UTF-16)"),
    ("utf8-mixed-delim", ["O'Bri\u00e9n & Co", "J\u00fcrgen^II"], "non-ASCII next to escaped delimiters"),
]:
    case(f"adt-{cid}", lambda d, n=name: adt(d, "G3", pid5=[Plain(x) for x in n]), ALL4,
         ["PID-5.1", "PID-5.2", "PID-5.3", "PV1-3.2"], "unicode", desc)

# --- the delimiters themselves (MSH-1, MSH-2) ------------------------------------------------------------------------
case("oru-msh-delims", lambda d: oru(d, "H0"), ALL4, ["MSH-1", "MSH-2", "MSH-3", "MSH-4.2", "PID-5.2"], "delimiters",
     "MSH-1 and MSH-2 read back as the message's own delimiters")

# --- minimal encoding characters --------------------------------------------------------------------------------------
case("adt-min2", lambda d: adt(d, "H1"), ["min2"], ["MSH-1", "MSH-2", "PID-5.1", "PID-5.2", "PID-3.4", "PV1-3.3"],
     "delimiters", "MSH-2 of two characters (no escape, no subcomponent separator)")
case("adt-min3", lambda d: adt(d, "H2", pid5=[Plain("A&B"), Plain("C\\D")]), ["min3"],
     ["MSH-1", "MSH-2", "PID-5.1", "PID-5.2", "PID-3.4"], "delimiters", "MSH-2 of three characters: & is data")
case("adt-min3-raw-amp", lambda d: adt(d, "H3", pid5=[Raw("A&B"), "X"]), ["min3"],
     ["PID-5.1", "PID-5.2"], "delimiters", "literal & with no subcomponent separator declared")

# --- terminators (policy) ---------------------------------------------------------------------------------------------
TERMS = []
for cid in ["oru-amp", "oru-esc-F", "oru-hex-crlf", "oru-fmt-br", "adt-null", "adt-trailing", "oru-subcomp",
            "adt-utf8-cjk", "adt-zseg", "oru-many-obx"]:
    for tname, term in (("lf", "\n"), ("crlf", "\r\n")):
        TERMS.append((cid, tname, term))

# final terminator
NOFINAL = ["oru-amp", "adt-zseg", "adt-null"]

# --- invalid messages -------------------------------------------------------------------------------------------------
STD_ORU = None  # filled in main()
INVALID = [
    ("no-msh", lambda t: t[t.index("\rPID") + 1:], "message does not start with MSH"),
    ("msh2-dup", lambda t: t.replace("MSH|^~\\&|", "MSH|^^\\&|", 1), "MSH-2 repeats a character"),
    ("msh2-six", lambda t: t.replace("MSH|^~\\&|", "MSH|^~\\&#!|", 1), "MSH-2 of six characters"),
    ("msh2-one", lambda t: t.replace("MSH|^~\\&|", "MSH|^|", 1), "MSH-2 of one character"),
    ("msh2-letter", lambda t: t.replace("MSH|^~\\&|", "MSH|^~\\A|", 1), "a letter as subcomponent separator"),
    ("seg-lower", lambda t: t.replace("\rPV1|", "\rpv1|", 1), "lower-case segment ID"),
    ("seg-four", lambda t: t.replace("\rPV1|", "\rPV1X|", 1), "four-character segment ID"),
    ("seg-two", lambda t: t.replace("\rPV1|", "\rPV|", 1), "two-character segment ID"),
    ("seg-empty", lambda t: t.replace("\rPV1|", "\r\rPV1|", 1), "empty segment between two segments"),
    ("fs-same-as-cs", lambda t: t.replace("MSH|^~\\&|", "MSH^^~\\&^", 1), "field separator equals component separator"),
]


# ---------------------------------------------------------------------------------------------------------------------


def parse_path(p):
    """'OBX(2)-5(1).3.2' -> dict. Defaults: occurrence 1, repetition 1, component 1, subcomponent 1."""
    seg, _, rest = p.partition("-")
    occ = 1
    if "(" in seg:
        seg, o = seg.split("(")
        occ = int(o.rstrip(")"))
    parts = rest.split(".")
    f = parts[0]
    rep = 1
    if "(" in f:
        f, r = f.split("(")
        rep = int(r.rstrip(")"))
    comp = int(parts[1]) if len(parts) > 1 else 1
    sub = int(parts[2]) if len(parts) > 2 else 1
    canon = f"{seg}({occ})-{int(f)}({rep}).{comp}.{sub}"
    return dict(path=canon, seg=seg, occ=occ, field=int(f), rep=rep, comp=comp, sub=sub)


def subst(s, d: DSet):
    for k, v in d.esc_map().items():
        if v is not None:
            s = s.replace("{" + k + "}", v)
    return s


def alternatives(raw, d: er7.Delimiters, charset):
    """Accepted alternative readings of one raw leaf (policy axes in oracle/RULES.md), name -> value."""
    prim = er7.unescape(raw, d, charset, "decode")
    out = {}
    hexraw = er7.unescape(raw, d, charset, "raw")
    if hexraw != prim:
        out["hex-raw"] = hexraw
    e = d.escape
    if e:
        for base_name, base in (("", prim), ("hex-raw+", hexraw)):
            br = f"{e}.br{e}"
            if br in base:
                for tn, tv in (("lf", "\n"), ("crlf", "\r\n"), ("cr", "\r")):
                    out[f"{base_name}br-as-{tn}"] = base.replace(br, tv)
            hl = base.replace(f"{e}H{e}", "").replace(f"{e}N{e}", "")
            if hl != base:
                out[f"{base_name}highlight-stripped"] = hl
    # ST/TX/FT: "trailing blanks optional" / trailing spaces may be removed (HL7 v2.5.1 2.A, ST and TX data types)
    if prim.rstrip(" ") != prim:
        out["trailing-spaces-removed"] = prim.rstrip(" ")
    res = {}
    for k, v in out.items():
        if v != prim and v not in res.values():
            res[k] = v
    return res


def make_case(c, dname, term="\r", final=True, cid=None, kind=None, policy=None):
    d = DSETS[dname]
    segs = c["build"](d)
    text = write_message(segs, d, term, final)
    tpolicy = "strict" if term == "\r" else "lenient"
    m = er7.parse(text, tpolicy)
    # cross-check every Plain leaf of the model against the oracle
    occ = {}
    for name, fields in segs:
        occ[name] = occ.get(name, 0) + 1
        if not fields:
            continue
        base = 3 if name == "MSH" else 1
        for fi, v in enumerate(fields, base):
            for r, cc, s, x in leaves(v):
                if isinstance(x, Raw):
                    continue
                raw = er7.get_raw(m, name, occ[name], fi, r, cc, s)
                got = er7.unescape(raw, m.delimiters, m.charset)
                assert got == str(x), (c["id"], dname, name, fi, r, cc, s, x, got)
    paths = []
    for p in STD_PATHS + list(c["paths"]):
        want = None
        if isinstance(p, tuple):
            p, want = p
        pp = parse_path(p)
        raw = er7.get_raw(m, pp["seg"], pp["occ"], pp["field"], pp["rep"], pp["comp"], pp["sub"])
        assert raw is not None, (c["id"], p)
        if pp["seg"] == "MSH" and pp["field"] in (1, 2):
            exp, alts = raw, {}
        else:
            exp = er7.unescape(raw, m.delimiters, m.charset)
            alts = alternatives(raw, m.delimiters, m.charset)
        if want is not None:
            assert exp == subst(want, d), (c["id"], dname, p, exp, subst(want, d))
        for k, v in (c["accept"].get(p) or {}).items():
            alts[k] = subst(v, d)
        pp.update(expected=exp, raw=raw, accept=alts)
        if pp["path"] not in {q["path"] for q in paths}:
            paths.append(pp)
    rt = er7.encode(m)
    if term == "\r" and final:
        assert rt == text, c["id"]
    cid = cid or f"{c['id']}.{dname}"
    return dict(id=cid, kind=kind or c["kind"], policy=policy or c["policy"], category=c["category"],
                delimiters=dname, terminator={"\r": "CR", "\n": "LF", "\r\n": "CRLF"}[term], final_terminator=final,
                description=c["desc"], message=text, paths=paths, roundtrip=rt)


def main():
    out_dir = os.path.join(HERE, "msg")
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, f))
    rows = []
    by_id = {c["id"]: c for c in CASES}
    for c in CASES:
        for dname in c["sets"]:
            rows.append(make_case(c, dname))
    for cid, tname, term in TERMS:
        rows.append(make_case(by_id[cid], "std", term, cid=f"{cid}.std.{tname}", kind="policy", policy="terminator"))
    for cid in NOFINAL:
        rows.append(make_case(by_id[cid], "std", "\r", final=False, cid=f"{cid}.std.nofinal", kind="policy",
                              policy="no-final-terminator"))
    base = write_message(oru(DSETS["std"], "X1"), DSETS["std"])
    for iid, f, desc in INVALID:
        t = f(base)
        assert t != base, iid
        try:
            er7.parse(t)
            raise AssertionError(f"oracle accepts invalid case {iid}")
        except er7.ER7Error as ex:
            why = str(ex)
        rows.append(dict(id=f"invalid-{iid}", kind="invalid", policy=None, category="invalid", delimiters="std",
                         terminator="CR", final_terminator=True, description=desc, oracle_error=why, message=t,
                         paths=[], roundtrip=None))
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    with open(os.path.join(HERE, "cases.jsonl"), "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    sums = []
    for r in rows:
        name = r["id"] + ".hl7"
        b = r["message"].encode("utf-8")
        with open(os.path.join(out_dir, name), "wb") as fh:
            fh.write(b)
        sums.append(f"{hashlib.sha256(b).hexdigest()}  msg/{name}")
    with open(os.path.join(HERE, "SHA256SUMS"), "w") as fh:
        fh.write("\n".join(sums) + "\n")
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(len(rows), "cases", kinds, sum(len(r["paths"]) for r in rows), "paths")


if __name__ == "__main__":
    main()
