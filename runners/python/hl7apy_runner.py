"""hl7apy. Documented API: hl7apy.parser.parse_message(text, validation_level=VALIDATION_LEVEL.TOLERANT,
find_groups=False) -> Message whose children are the segments in order; elements are addressed by name (PID_5,
CX_4, HD_2 ...); Element.to_er7() gives the element's ER7 text and Message.to_er7() the message.
hl7apy has no unescape function for parsed values (1.3.5 source: escaping is only applied when a value is set from
Python), so the value reported is the leaf's to_er7() text, i.e. still escaped. https://crs4.github.io/hl7apy/"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hl7apy.consts import VALIDATION_LEVEL  # noqa: E402
from hl7apy.parser import parse_message  # noqa: E402
from harness import run  # noqa: E402

IDX = re.compile(r"_(\d+)$")


def parse(text):
    return parse_message(text, validation_level=VALIDATION_LEVEL.TOLERANT, find_groups=False)


def pos(el):
    m = IDX.search(el.name or "")
    return int(m.group(1)) if m else None


def positioned(children):
    """[(position, child)]: the number at the end of the element name (CX_4 -> 4); for elements hl7apy does not know
    (Z-segments, unknown data types) the children are named after their type only and are taken in order."""
    kids = list(children)
    if kids and all(pos(k) is not None for k in kids):
        return [(pos(k), k) for k in kids]
    return [(i, k) for i, k in enumerate(kids, 1)]


def leaf_text(el):
    """A leaf's stored value: SubComponent.value is a base data type whose .value is the parsed text (str), or a
    Python object for numbers and dates, which is written back with its to_er7()."""
    v = getattr(el, "value", None)
    inner = getattr(v, "value", None)
    if isinstance(inner, str):
        return inner
    if v is not None and hasattr(v, "to_er7"):
        return v.to_er7()
    return el.to_er7()


def get(msg, p):
    segs = [s for s in msg.children if s.name == p["seg"]]
    if p["occ"] > len(segs):
        return None
    seg = segs[p["occ"] - 1]
    reps = [f for f in seg.children if pos(f) == p["field"]]
    if p["rep"] > len(reps):
        return ""
    f = reps[p["rep"] - 1]
    if p["seg"] == "MSH" and p["field"] in (1, 2):
        return f.to_er7()
    comps = [c for i, c in positioned(f.children) if i == p["comp"]]
    if not comps:
        return ""
    c = comps[0]
    subs = [s for i, s in positioned(c.children) if i == p["sub"]]
    if not c.children:
        return leaf_text(c) if p["sub"] == 1 else ""
    return leaf_text(subs[0]) if subs else ""


def encode(msg):
    return msg.to_er7()


if __name__ == "__main__":
    run("hl7apy", parse, get, encode)
