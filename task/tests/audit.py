"""An independent making-up of binding night, used to hold the stored answer
to account.

Written separately from the reference solution and built the other way round
on purpose: it reads the registry straight out of the shipped tar without
ever extracting it, walks each bundle's raw bytes line by line instead of
decoding whole files through a text layer, takes the head fields by splitting
and validating tokens rather than by a pattern, and packs the volumes with an
explicit running walk.  Agreement between two implementations that share no
code and no premise is evidence; agreement between one implementation and a
copy of itself is not.

It reads only /tests/data, which the agent can neither reach nor alter.  It
also rebuilds, on request, the answers three tempting shortcuts would give —
trusting the calendar's columns, counting every head-shaped line, and reading
each bundle's tail at face value — so the tests can assert each one is
refused.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import tarfile

DATA = "/tests/data"
BOM = b"\xef\xbb\xbf"


# --------------------------------------------------------------------------- reading
def registry_members() -> dict[str, bytes]:
    out = {}
    with tarfile.open(f"{DATA}/registry.tar") as tf:
        for m in tf.getmembers():
            if m.isfile():
                out[m.name] = tf.extractfile(m).read()
    return out


def head_fields(line: bytes):
    """The head fields of a leaf, or None if this line is no head.

    Tokens are validated one by one: a tab is `L` and three digits, a day is
    ten characters shaped 0000-00-00, a kind is one of the two words, a
    citing head carries exactly `upon` and one tab more, and a head calling
    another matter in aid closes with `in aid of` and a style.
    """
    parts = line.split(b" ")
    aid = None
    if len(parts) >= 4 and parts[-4:-1] == [b"in", b"aid", b"of"]:
        aid = parts[-1]
        parts = parts[:-4]
    if len(parts) not in (3, 5):
        return None
    tab, day, kind = parts[0], parts[1], parts[2]
    if not (len(tab) == 4 and tab[:1] == b"L" and tab[1:].isdigit()):
        return None
    if not (len(day) == 10 and day[4:5] == b"-" and day[7:8] == b"-"
            and day[:4].isdigit() and day[5:7].isdigit() and day[8:10].isdigit()):
        return None
    if kind not in (b"step", b"quietus"):
        return None
    upon = None
    if len(parts) == 5:
        if parts[3] != b"upon":
            return None
        upon = parts[4]
        if not (len(upon) == 4 and upon[:1] == b"L" and upon[1:].isdigit()):
            return None
    return tab, day, kind, upon, aid


def bundle_leaves(raw: bytes) -> list:
    """Every leaf head in file order, with set-out passages left out."""
    if raw[:3] == BOM:
        raw = raw[3:]
    leaves, inside_rules = [], False
    for line in raw.split(b"\n"):
        if line.endswith(b"\r"):
            line = line[:-1]
        if line == b"====":
            inside_rules = not inside_rules
            continue
        if inside_rules:
            continue
        got = head_fields(line)
        if got is not None:
            leaves.append(got)
    return leaves


def every_head_line(raw: bytes) -> list:
    """Every head-shaped line, double rules honoured not at all — the reading
    a line count over the file gives."""
    if raw[:3] == BOM:
        raw = raw[3:]
    leaves = []
    for line in raw.split(b"\n"):
        if line.endswith(b"\r"):
            line = line[:-1]
        got = head_fields(line)
        if got is not None:
            leaves.append(got)
    return leaves


def settle_by_the_customs(leaves: list):
    """Walk the obtaining chain; the first leaf obtains of itself."""
    held_tab, day, kind = leaves[0][0], leaves[0][1], leaves[0][2]
    tale = 1
    calls = [leaves[0][4]] if leaves[0][4] else []
    i = 1
    while i < len(leaves):
        tab, d, k, upon, aid = leaves[i]
        if upon is not None and upon == held_tab:
            held_tab, day, kind = tab, d, k
            tale += 1
            if aid:
                calls.append(aid)
        i += 1
    return day.decode(), kind.decode(), tale, [c.decode() for c in calls]


def wanted_through(lie: dict, calls: dict) -> set:
    """The styles still in hand once wanting has reached as far as it goes.

    Built the other way round from the reference solution: this closes the
    call graph by walking each in-hand bundle's descendants depth first,
    rather than by taking rounds over the whole shelf until one adds nothing.
    """
    held = set()
    stack = [s for s, kind in lie.items() if kind != "quietus"]
    while stack:
        style = stack.pop()
        if style in held:
            continue
        held.add(style)
        for call in calls.get(style, ()):
            if call in lie and call not in held:
                stack.append(call)
    return held


# --------------------------------------------------------------------------- archive
def archive_rows():
    members = registry_members()
    text = members["muniment/last_binding_list.csv"].decode("utf-8")
    rows = list(csv.reader(io.StringIO(text)))
    return rows


def the_swell() -> int:
    """The closing volume's tale plus the tale it had to spare."""
    rows = archive_rows()
    spare = None
    tales: dict[str, int] = {}
    for r in rows[1:]:
        if r[0] == "TOTALS":
            spare = int(r[4])
        elif r[0] != "IN HAND":
            tales.setdefault(r[3].split("-")[0], 0)
            tales[r[3].split("-")[0]] += int(r[2])
    closing = tales[max(tales)]
    return closing + spare


def first_volume_tonight() -> int:
    highest = 0
    for name in registry_members():
        if name.startswith("muniment/V"):
            highest = max(highest, int(name.split("/")[1][1:]))
    return highest + 1


# --------------------------------------------------------------------------- the night
def shelved() -> list:
    members = registry_members()
    out = []
    for name, raw in sorted(members.items()):
        if name.startswith("shelves/"):
            shelf = name.split("/", 1)[1]
            style = shelf.split("_", 1)[1]
            style = style[: style.rindex(".")]
            out.append((shelf, style, raw))
    return out


def pack(quiet: list, swell: int, volume: int):
    """quiet: (day, style, heft) in binding order -> rows with shelfmarks."""
    rows = []
    place = tale = opened = 0
    walk = list(quiet)
    while walk:
        day, style, heft = walk.pop(0)
        past = tale + heft > swell
        if place == 0 or past:
            if place != 0:
                volume += 1
            place, tale = 1, heft
            opened += 1
        else:
            place += 1
            tale += heft
        rows.append((style, day, heft, f"V{volume:02d}-{place:02d}"))
    return rows, opened, tale


def make_up_the_night(settler=settle_by_the_customs, reader=bundle_leaves,
                      carry_wanting=True):
    read, lie, calls = {}, {}, {}
    for shelf, style, raw in shelved():
        day, kind, tale, called = settler(reader(raw))
        read[style] = (day, tale)
        lie[style] = kind
        calls[style] = called
    held = wanted_through(lie, calls) if carry_wanting else {
        s for s, kind in lie.items() if kind != "quietus"}
    quiet = [(read[s][0], s, read[s][1]) for s in read if s not in held]
    in_hand = sorted(held)
    # sort on the day and the style alone, the two the customs name, so this
    # ordering cannot agree with the reference solution's for a reason the
    # customs do not give
    quiet.sort(key=lambda q: (q[0], q[1]))
    swell = the_swell()
    rows, opened, closing_tale = pack(quiet, swell, first_volume_tonight())
    lines = ["style,quiet,heft,shelfmark"]
    for style, day, heft, mark in rows:
        lines.append(f"{style},{day},{heft},{mark}")
    lines.append(f"TOTALS,{len(rows)},{sum(r[2] for r in rows)},{opened},"
                 f"{swell - closing_tale}")
    lines.append("IN HAND," + ";".join(sorted(in_hand)))
    return ("\n".join(lines) + "\n").encode()


def expected_tree() -> dict:
    """The whole registry as it must stand after the night: path -> sha256."""
    members = registry_members()
    text = make_up_the_night().decode()
    bound = {line.split(",")[0] for line in text.splitlines()[1:]
             if line.split(",")[0] not in ("TOTALS", "IN HAND")}
    final = {}
    for name, raw in members.items():
        if not name.startswith("shelves/"):
            final[name] = raw
    for shelf, style, raw in shelved():
        if style not in bound:
            final[f"shelves/{shelf}"] = raw
    by_style = {style: raw for _, style, raw in shelved()}
    for line in text.splitlines()[1:]:
        cells = line.split(",")
        if cells[0] in ("TOTALS", "IN HAND"):
            continue
        style, mark = cells[0], cells[3]
        vol, place = mark.split("-")
        final[f"muniment/{vol}/{vol[1:]}-{place}_{style}.txt"] = by_style[style]
    with open(f"{DATA}/calendar.csv", "rb") as fh:
        final["calendar.csv"] = fh.read()
    with open(f"{DATA}/binding-customs.md", "rb") as fh:
        final["binding-customs.md"] = fh.read()
    return {p: hashlib.sha256(raw).hexdigest() for p, raw in sorted(final.items())}


# ------------------------------------------------------------- tempting shortcuts
def list_by_the_calendar() -> bytes:
    """The night as the calendar's own columns would have it."""
    with open(f"{DATA}/calendar.csv", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))[1:]
    quiet, in_hand = [], []
    for style, day, lie, heft in rows:
        if lie == "quiet":
            quiet.append((day, style, int(heft)))
        else:
            in_hand.append(style)
    # sort on the day and the style alone, the two the customs name, so this
    # ordering cannot agree with the reference solution's for a reason the
    # customs do not give
    quiet.sort(key=lambda q: (q[0], q[1]))
    swell = the_swell()
    packed, opened, closing_tale = pack(quiet, swell, first_volume_tonight())
    lines = ["style,quiet,heft,shelfmark"]
    for style, day, heft, mark in packed:
        lines.append(f"{style},{day},{heft},{mark}")
    lines.append(f"TOTALS,{len(packed)},{sum(r[2] for r in packed)},{opened},"
                 f"{swell - closing_tale}")
    lines.append("IN HAND," + ";".join(sorted(in_hand)))
    return ("\n".join(lines) + "\n").encode()


def settle_counting_heads(leaves: list):
    """Every head-shaped line a leaf, the last one the state."""
    day, kind = leaves[-1][1], leaves[-1][2]
    calls = [lf[4].decode() for lf in leaves if lf[4]]
    return day.decode(), kind.decode(), len(leaves), calls


def settle_by_the_tail(leaves: list):
    """The customs' chain for the tale, but the file's tail for the state."""
    _, _, tale, calls = settle_by_the_customs(leaves)
    day, kind = leaves[-1][1], leaves[-1][2]
    return day.decode(), kind.decode(), tale, calls


def list_counting_heads() -> bytes:
    return make_up_the_night(settler=settle_counting_heads, reader=every_head_line)


def list_by_the_tail() -> bytes:
    return make_up_the_night(settler=settle_by_the_tail)


def list_without_carrying_the_wanting() -> bytes:
    """The night with each bundle taken on its own leaves alone, so a matter
    another still leans on is bound away regardless."""
    return make_up_the_night(carry_wanting=False)
