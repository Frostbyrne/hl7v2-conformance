"""python-hl7 (pip: hl7). Documented API: hl7.parse(text) -> Message; Message.extract_field(segment, segment_num,
field_num, repeat_num, component_num, subcomponent_num), which unescapes the value it returns (Segment.extract_field
calls hl7.util.unescape, except for MSH-1/MSH-2); str(message) re-encodes. https://python-hl7.readthedocs.io/"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hl7  # noqa: E402
from harness import run  # noqa: E402


def parse(text):
    return hl7.parse(text)


def get(m, p):
    try:
        segs = m.segments(p["seg"])
    except KeyError:
        return None
    if p["occ"] > len(segs):
        return None
    return m.extract_field(p["seg"], p["occ"], p["field"], p["rep"], p["comp"], p["sub"])


def encode(m):
    return str(m)


if __name__ == "__main__":
    run("python-hl7", parse, get, encode)
