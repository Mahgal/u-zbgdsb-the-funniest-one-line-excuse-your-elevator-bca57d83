"""The Funniest One-Line Excuse Your Elevator Gives -- make.fun entry u-zbgdsb-the-funniest-one-line-excuse-your-elevator-bca57d83.

Writes one line to entry.txt under MAKEFUN_OUTPUT_DIR
(default /output). Deterministic, stdlib only, no network.
Draft blamed a generic need for a break between floors.
Revision named the exact gap, the CLOSE DOOR masher and the debt image, ending on the machine's petty limit.
"""
import hashlib
import json
import os
import sys

LINE = 'I stopped between 7 and 8 because the man who mashes CLOSE DOOR like it owes him money was about to get in, and I have limits.'
LIMIT = 160


def entry_line() -> str:
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line and "\r" not in line, "entry must be one line"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def write_entry(line: str) -> str:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def digest(line: str) -> str:
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def audit(line: str) -> dict:
    return {"chars": len(line), "limit": LIMIT,
            "headroom": LIMIT - len(line), "digest": digest(line),
            "words": len(line.split()), "is_ascii": line.isascii(),
            "ends_with_period": line.endswith(".")}


def selftest() -> int:
    first, second = entry_line(), entry_line()
    assert first == second
    assert audit(first) == audit(second)
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(json.dumps(audit(first), indent=2, sort_keys=True))
    return 0


def main(argv: list) -> int:
    if "--selftest" in argv or "--audit" in argv:
        return selftest()
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
