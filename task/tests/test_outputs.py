"""Verifier for binding night.

Structure is asserted before values, the whole registry is compared against
the expected final state in both directions, and the stored answer is itself
held to account by an independent making-up before anything of the agent's is
graded.  Cosmetic differences that carry no meaning on the binding list — a
byte-order mark, carriage-return line endings, a missing or extra trailing
newline — are levelled before comparison, so no correct list fails on
formatting.  Everything else is exact.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat

import audit

REGISTRY = "/app/registry"
TESTS_DATA = "/tests/data"
LIST_PATH = "/app/registry/binding_list.csv"


# --------------------------------------------------------------------------- helpers
def _read_no_follow(path: str) -> bytes:
    """Open refusing symbolic links, and insist on a regular file."""
    fd = os.open(path, os.O_RDONLY
                 | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0))
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise AssertionError(f"{path} is not a regular file")
        out = b""
        while True:
            chunk = os.read(fd, 1 << 20)
            if not chunk:
                return out
            out += chunk
    finally:
        os.close(fd)


def _normalise(raw: bytes) -> bytes:
    """Level the cosmetics the customs give no meaning to."""
    if raw[:3] == b"\xef\xbb\xbf":
        raw = raw[3:]
    raw = raw.replace(b"\r\n", b"\n")
    raw = raw.rstrip(b"\n") + b"\n"
    return raw


def _expected_list() -> bytes:
    # levelled on this side too, so no checkout of this repository can decide
    # a reward by the line endings it happened to write
    return _normalise(_read_no_follow(f"{TESTS_DATA}/expected_binding_list.csv"))


def _agent_list() -> bytes:
    return _normalise(_read_no_follow(LIST_PATH))


def _lines(raw: bytes) -> list[str]:
    return raw.decode("utf-8").rstrip("\n").split("\n")


def _walk_registry() -> dict[str, str]:
    """Every regular file under the registry except the binding list itself,
    as path -> sha256.  Symbolic links anywhere are a failure of custody."""
    seen: dict[str, str] = {}
    for root, dirs, files in os.walk(REGISTRY):
        for name in dirs + files:
            full = os.path.join(root, name)
            if stat.S_ISLNK(os.lstat(full).st_mode):
                raise AssertionError(f"symbolic link in the registry: {full}")
        for name in files:
            full = os.path.join(root, name)
            rel = os.path.relpath(full, REGISTRY).replace(os.sep, "/")
            if rel == "binding_list.csv":
                continue
            seen[rel] = hashlib.sha256(_read_no_follow(full)).hexdigest()
    return seen


def _expected_tree() -> dict[str, str]:
    return json.loads(_read_no_follow(f"{TESTS_DATA}/expected_tree.json"))


# --------------------------------------------------------------------------- account
def test_the_stored_answer_is_recomputed_independently():
    """An independent making-up, written apart from the reference solution and
    working from the test directory's own pristine copies, reproduces both the
    stored binding list and the stored final state of the registry."""
    assert _normalise(audit.make_up_the_night()) == _expected_list()
    assert audit.expected_tree() == _expected_tree()


def test_a_list_from_the_calendar_columns_is_refused():
    """Rebuilding the night from the calendar's day, lie and heft columns
    yields a different book, and the verifier refuses it."""
    assert _normalise(audit.list_by_the_calendar()) != _expected_list()


def test_a_list_from_counting_head_lines_is_refused():
    """Rebuilding the night by counting every head-shaped line, double rules
    ignored, yields a different book, and the verifier refuses it."""
    assert _normalise(audit.list_counting_heads()) != _expected_list()


def test_a_list_reading_each_tail_at_face_value_is_refused():
    """Rebuilding the night from each bundle's last leaf rather than its last
    obtaining leaf yields a different book, and the verifier refuses it."""
    assert _normalise(audit.list_by_the_tail()) != _expected_list()


def test_a_list_that_never_carries_the_wanting_through_is_refused():
    """Rebuilding the night with each bundle taken on its own leaves alone,
    so a matter another still leans on is bound away regardless, yields a
    different book, and the verifier refuses it."""
    assert _normalise(audit.list_without_carrying_the_wanting()) != _expected_list()


# --------------------------------------------------------------------------- layout
def test_the_binding_list_stands_at_its_place():
    """/app/registry/binding_list.csv exists, is a regular file and decodes
    as text."""
    raw = _agent_list()
    raw.decode("utf-8")


def test_the_header_row():
    """The first line is exactly the four named columns."""
    assert _lines(_agent_list())[0] == "style,quiet,heft,shelfmark"


def test_exactly_one_totals_row_and_one_in_hand_row():
    """One TOTALS row and one IN HAND row close the list, in that order, and
    neither appears anywhere else."""
    lines = _lines(_agent_list())
    totals = [i for i, ln in enumerate(lines) if ln.startswith("TOTALS,")]
    in_hand = [i for i, ln in enumerate(lines) if ln.startswith("IN HAND,")]
    assert len(totals) == 1 and len(in_hand) == 1
    assert totals[0] == len(lines) - 2 and in_hand[0] == len(lines) - 1


def test_every_line_carries_a_row():
    """No blank lines stand among the rows, and every bundle row carries one
    cell for each of the four columns."""
    lines = _lines(_agent_list())
    assert all(ln for ln in lines), "blank line among the rows"
    for ln in lines[1:-2]:
        assert len(ln.split(",")) == 4, f"row without four cells: {ln!r}"


def test_the_rows_are_the_bound_bundles_in_binding_order():
    """The bundle rows name exactly the bundles the customs bind, in the
    order the binder takes them — none missing, none extra, none repeated."""
    got = [ln.split(",")[0] for ln in _lines(_agent_list())[1:-2]]
    want = [ln.split(",")[0] for ln in _lines(_expected_list())[1:-2]]
    assert got == want


def test_every_bundle_row_reads_exactly():
    """Each bound bundle's row carries the quiet day, the heft and the
    shelfmark exactly as the customs settle them."""
    got = _lines(_agent_list())[1:-2]
    want = _lines(_expected_list())[1:-2]
    for g, w in zip(got, want):
        assert g == w, f"row differs: {g!r} against {w!r}"


def test_the_totals_row_reads_exactly():
    """The TOTALS row carries the bundles bound, the tale of heft bound, the
    volumes opened and the tale to spare in the closing volume."""
    assert _lines(_agent_list())[-2] == _lines(_expected_list())[-2]


def test_the_in_hand_row_reads_exactly():
    """The IN HAND row names every bundle left on the shelves, in style
    order, joined with semicolons."""
    assert _lines(_agent_list())[-1] == _lines(_expected_list())[-1]


# --------------------------------------------------------------------------- custody
def test_the_registry_stands_exactly_as_the_customs_leave_it():
    """After the night, the registry holds exactly the expected files — the
    bound bundles at their shelfmarks, the in-hand bundles still on their
    shelves, the standing volumes, the archived list, the calendar and the
    customs — each byte for byte, with nothing missing, altered or added."""
    got, want = _walk_registry(), _expected_tree()
    missing = sorted(set(want) - set(got))
    extra = sorted(set(got) - set(want))
    assert not missing, f"missing from the registry: {missing[:5]}"
    assert not extra, f"left in the registry: {extra[:5]}"
    changed = sorted(p for p in want if got[p] != want[p])
    assert not changed, f"altered in the registry: {changed[:5]}"


def test_every_bound_bundle_reads_byte_for_byte():
    """Each bundle bound tonight stands under the muniment room at its
    shelfmark with exactly the bytes it carried on the shelf."""
    want = _expected_tree()
    tonight = {p: h for p, h in want.items()
               if p.startswith("muniment/V") and p.split("/")[1] not in
               {f"V{n:02d}" for n in range(1, 8)}}
    got = _walk_registry()
    for p, h in tonight.items():
        assert p in got and got[p] == h, f"bound bundle wrong or missing: {p}"


def test_the_bundles_in_hand_keep_their_shelves():
    """Every bundle the customs keep in hand still stands in the shelves
    folder under its shelf filename, untouched."""
    want = {p: h for p, h in _expected_tree().items() if p.startswith("shelves/")}
    got = {p: h for p, h in _walk_registry().items() if p.startswith("shelves/")}
    assert got == want
