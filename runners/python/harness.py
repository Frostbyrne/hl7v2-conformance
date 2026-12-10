"""Shared loop for the Python runners: python -I <runner>.py <cases.jsonl> <out.jsonl>

The runner module supplies parse(text) -> obj, get(obj, p) -> str | None (p: the case's path dict), encode(obj) -> str.
Output, one JSON line per case: {id, runner, ok, phase, values: {path: str|null}, path_errors: {path: str},
roundtrip: str|null, error, ms}. ok=false means the parse raised (phase "parse"); an exception in encode gives
phase "encode" with ok still true.
"""
import json
import logging
import signal
import sys
import time
import traceback


class Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise Timeout("case timeout (20 s)")


def run(name, parse, get, encode):
    cases_path, out_path = sys.argv[1], sys.argv[2]
    logging.disable(logging.WARNING)  # python-hl7 logs one warning per unknown escape; silence, keep stderr small
    signal.signal(signal.SIGALRM, _alarm)
    with open(cases_path, encoding="utf-8") as fh, open(out_path, "w", encoding="utf-8") as out:
        for line in fh:
            c = json.loads(line)
            rec = {"id": c["id"], "runner": name, "ok": False, "phase": "parse", "values": {}, "path_errors": {},
                   "roundtrip": None, "error": None}
            t0 = time.time()
            signal.alarm(20)
            try:
                obj = parse(c["message"])
                rec["ok"] = True
                rec["phase"] = None
                for p in c["paths"]:
                    try:
                        v = get(obj, p)
                        rec["values"][p["path"]] = None if v is None else str(v)
                    except Timeout:
                        raise
                    except Exception as e:  # noqa: BLE001
                        rec["values"][p["path"]] = None
                        rec["path_errors"][p["path"]] = f"{type(e).__name__}: {e}"[:300]
                try:
                    rec["roundtrip"] = encode(obj)
                except Timeout:
                    raise
                except Exception as e:  # noqa: BLE001
                    rec["phase"] = "encode"
                    rec["error"] = f"{type(e).__name__}: {e}"[:500]
            except Timeout as e:
                rec["ok"] = False
                rec["phase"] = "timeout"
                rec["error"] = str(e)
            except Exception as e:  # noqa: BLE001
                rec["ok"] = False
                rec["error"] = f"{type(e).__name__}: {e}"[:500]
                tb = traceback.format_exc().strip().splitlines()
                rec["trace"] = tb[-3:]
            finally:
                signal.alarm(0)
            rec["ms"] = round((time.time() - t0) * 1000, 1)
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
