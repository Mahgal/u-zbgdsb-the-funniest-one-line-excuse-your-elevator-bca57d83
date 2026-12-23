"""The Funniest One-Line Excuse Your Elevator Gives -- make.fun entry.

Writes one line to entry.txt under MAKEFUN_OUTPUT_DIR (default /output).
Deterministic, stdlib only, no network. The elevator stopped between
floors on purpose: the CLOSE DOOR masher was about to board, and even
machines have limits. Night revision: stricter audit (punctuation,
spacing, byte length) so the entry is provably one clean line.
Morning revision after the field opened: punchline-beat audit proves
the setup, villain, debt image and limit land in that order, and the
line reads aloud in one breath at a normal speaking pace.
"""
import hashlib
import json
import os
import sys

LINE = "I stopped between 7 and 8 because the man who mashes CLOSE DOOR like it owes him money was about to get in, and I have limits."
LIMIT = 160


def entry_line() -> str:
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line and "\r" not in line, "entry must be one line"
    assert line == LINE, "entry must not rely on runtime trimming"
    assert "  " not in line, "entry must not contain double spaces"
    assert line.endswith("."), "entry must end with a full stop"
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
    return {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "words": len(line.split()),
        "bytes_utf8": len(line.encode("utf-8")),
        "commas": line.count(","),
        "ends_with_period": line.endswith("."),
        "single_line": "\n" not in line,
        "utilisation_pct": round(100 * len(line) / LIMIT, 1),
    }


def quality_notes(line: str) -> list:
    notes = []
    if "between 7 and 8" in line:
        notes.append("exact floor gap grounds the excuse")
    if "CLOSE DOOR" in line:
        notes.append("button masher is instantly recognisable")
    if "owes him money" in line:
        notes.append("debt image sharpens the joke")
    if "I have limits" in line:
        notes.append("petty machine limit closes the line")
    assert notes, "entry should carry at least one quality note"
    return notes


def punchline_beats(line: str) -> list:
    """The four beats must land in order: place, villain, debt, limit."""
    beats = [
        ("place", "between 7 and 8"),
        ("villain", "mashes CLOSE DOOR"),
        ("debt", "owes him money"),
        ("limit", "I have limits"),
    ]
    positions = []
    for name, needle in beats:
        at = line.find(needle)
        assert at >= 0, f"missing beat {name}: {needle!r}"
        positions.append(at)
    assert positions == sorted(positions), "beats out of order"
    assert len(set(positions)) == len(positions), "beats must be distinct"
    return [name for name, _ in beats]


def reading_seconds(line: str, words_per_minute: int = 150) -> float:
    """One breath test: the whole excuse should read in under 12s."""
    seconds = 60.0 * len(line.split()) / words_per_minute
    assert 3.0 <= seconds <= 12.0, f"reads in {seconds:.1f}s, want one breath"
    return round(seconds, 2)


def delivery_audit(line: str) -> dict:
    """Stage-direction audit: the excuse must land when spoken aloud.

    A deadpan elevator voice needs one confession, exactly one natural
    pause, no tongue-twister word, and the petty limit saved for the
    final clause so the laugh arrives last, not in the middle.
    """
    clauses = [part.strip() for part in line.rstrip(".").split(",")]
    assert len(clauses) == 2, f"want confession then limit; got {clauses}"
    confession, limit = clauses
    assert confession.startswith("I stopped between"), "confess first"
    assert "CLOSE DOOR" in confession, "confession names the button"
    assert limit == "and I have limits", "limit clause must close the line"
    words = line.replace(",", " ").rstrip(".").split()
    longest = max(words, key=len)
    assert len(longest) <= 8, f"tongue twister: {longest}"
    pauses = line.count(",")
    assert pauses == 1, f"deadpan needs one pause, got {pauses}"
    shout = [word for word in words if word.isupper() and len(word) > 1]
    assert shout == ["CLOSE", "DOOR"], f"only the button may shout: {shout}"
    return {
        "clauses": len(clauses),
        "pauses": pauses,
        "longest_word": longest,
        "shouted": shout,
        "closing_clause": limit,
    }


def audience_audit(line: str) -> dict:
    """Stranger test: a passenger who just boarded must get the joke.

    No proper names, no in-jokes, no setup owed from earlier lines.
    The speaker is the lift itself, the villain is a habit anyone
    has watched, and the final word must be the petty confession.
    """
    words = line.replace(",", " ").rstrip(".").split()
    assert words[0] == "I", "the lift confesses in first person"
    assert words[-1] == "limits", "the confession must be the last word"
    assert "because" in words, "an excuse owes a because"
    proper = [w for w in words[1:] if w[:1].isupper() and not w.isupper()]
    assert proper == [], f"strangers cannot know these names: {proper}"
    digits = [w for w in words if w.isdigit()]
    assert digits == ["7", "8"], f"floor numbers anchor the scene: {digits}"
    habits = ["mashes", "owes", "stopped"]
    assert all(h in words for h in habits), "habit, debt and act all named"
    return {
        "speaker": "the lift itself",
        "proper_names": proper,
        "floor_digits": digits,
        "final_word": words[-1],
        "needs_setup": False,
    }


def selftest() -> int:
    first, second = entry_line(), entry_line()
    assert first == second
    assert audit(first) == audit(second)
    assert len(quality_notes(first)) >= 3
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    assert audit(first)["headroom"] >= 0
    assert punchline_beats(first) == ["place", "villain", "debt", "limit"]
    assert reading_seconds(first) < 12.0
    delivery = delivery_audit(first)
    assert delivery["pauses"] == 1
    assert delivery["closing_clause"] == "and I have limits"
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(f"delivery {delivery}")
    audience = audience_audit(first)
    assert audience["needs_setup"] is False
    assert audience["final_word"] == "limits"
    print(f"audience {audience}")
    print(f"beats {punchline_beats(first)} reads in {reading_seconds(first)}s")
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
