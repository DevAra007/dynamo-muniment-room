#!/usr/bin/env python3
"""Work the registry's binding night, by the customs.

Read every shelved bundle's own leaves to settle how it lies, bind off the
quiet ones into volumes packed to the swell, move each bound bundle to its
shelfmark, and write the binding list.
"""
import os
import re

REG = "/app/registry"
HEAD = re.compile(r"(L\d{3}) (\d{4}-\d{2}-\d{2}) (step|quietus)"
                  r"(?: upon (L\d{3}))?"
                  r"(?: in aid of ([a-z]+-[a-z-]+))?")


def leaves_of(path):
    """The bundle's leaves, in file order, honouring the double rules.

    Bytes are decoded as UTF-8 with any byte-order mark removed, and lines
    split so carriage returns never reach the field values.
    """
    with open(path, "rb") as fh:
        text = fh.read().decode("utf-8-sig")
    rows, set_out = [], False
    for line in text.splitlines():
        if line == "====":
            set_out = not set_out
            continue
        if set_out:
            continue
        m = HEAD.fullmatch(line)
        if m:
            rows.append(m.groups())
    return rows


def settle(rows):
    """(quiet-or-last day, kind, heft, calls) from the obtaining chain.

    The first leaf obtains of itself; each later leaf obtains only when it
    is entered upon the tab of the last leaf so far obtaining. Only the
    calls in aid carried by obtaining leaves count.
    """
    if not rows:
        raise ValueError("a bundle with no leaves cannot be read")
    tab, day, kind = rows[0][0], rows[0][1], rows[0][2]
    heft = 1
    calls = [rows[0][4]] if rows[0][4] else []
    for r in rows[1:]:
        if r[3] == tab:
            tab, day, kind = r[0], r[1], r[2]
            heft += 1
            if r[4]:
                calls.append(r[4])
    return day, kind, heft, calls


def carry_the_wanting_through(lie, calls):
    """The styles left in hand once wanting has reached as far as it goes.

    Start from the bundles their own leaves leave in hand, take in whatever
    those call in aid, then whatever the newly taken in call in aid, and on
    until a turn takes in nothing new.
    """
    held = {style for style, kind in lie.items() if kind != "quietus"}
    while True:
        fresh = {c for style in held for c in calls.get(style, ())
                 if c in lie and c not in held}
        if not fresh:
            return held
        held |= fresh


def the_swell():
    """The closing volume's tale plus what it had to spare, per the archive."""
    with open(os.path.join(REG, "muniment", "last_binding_list.csv"), "rb") as fh:
        lines = fh.read().decode("utf-8").splitlines()
    tales = {}
    spare = None
    for line in lines[1:]:
        cells = line.split(",")
        if cells[0] == "TOTALS":
            spare = int(cells[4])
        elif cells[0] != "IN HAND":
            vol = cells[3].split("-")[0]
            tales[vol] = tales.get(vol, 0) + int(cells[2])
    if not tales or spare is None:
        raise ValueError("the archived list carries no closing volume")
    closing = tales[max(tales)]
    return closing + spare


def main():
    shelves = os.path.join(REG, "shelves")
    muniment = os.path.join(REG, "muniment")

    read, lie, calls = {}, {}, {}
    for name in sorted(os.listdir(shelves)):
        style = name.split("_", 1)[1][:-4]
        day, kind, heft, called = settle(leaves_of(os.path.join(shelves, name)))
        read[style] = (day, heft, name)
        lie[style] = kind
        calls[style] = called

    held = carry_the_wanting_through(lie, calls)
    quiet = [(read[s][0], s, read[s][1], read[s][2])
             for s in read if s not in held]
    in_hand = sorted(held)
    quiet.sort(key=lambda q: (q[0], q[1]))

    swell = the_swell()
    volume = max(int(d[1:]) for d in os.listdir(muniment) if d.startswith("V")) + 1
    place, tale, opened = 0, 0, 0

    rows = []
    for day, style, heft, name in quiet:
        if place == 0 or tale + heft > swell:
            if place != 0:
                volume += 1
            place, tale, opened = 1, heft, opened + 1
        else:
            place += 1
            tale += heft
        mark = f"V{volume:02d}-{place:02d}"
        rows.append((style, day, heft, mark))
        vol_dir = os.path.join(muniment, f"V{volume:02d}")
        os.makedirs(vol_dir, exist_ok=True)
        os.replace(os.path.join(shelves, name),
                   os.path.join(vol_dir, f"{volume:02d}-{place:02d}_{style}.txt"))

    bound = len(rows)
    bound_tale = sum(r[2] for r in rows)
    spare = swell - tale if rows else swell
    with open(os.path.join(REG, "binding_list.csv"), "w", newline="\n") as fh:
        fh.write("style,quiet,heft,shelfmark\n")
        for style, day, heft, mark in rows:
            fh.write(f"{style},{day},{heft},{mark}\n")
        fh.write(f"TOTALS,{bound},{bound_tale},{opened},{spare}\n")
        fh.write("IN HAND," + ";".join(in_hand) + "\n")


if __name__ == "__main__":
    main()
