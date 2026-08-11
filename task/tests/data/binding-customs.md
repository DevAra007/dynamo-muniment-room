# The customs of the registry

## Bundles and their leaves

Every matter before the office keeps one bundle on the open shelves: a plain
text file holding the matter's leaves in the order the office entered them.

A leaf opens with its head line. The head line carries its fields in one
order, separated by single spaces:

    L041 1996-08-14 step upon L038

- the tab: the letter L and three figures, the leaf's own reference within
  its bundle;
- the day: year, month and day in figures, joined with hyphens;
- the kind: `step` or `quietus`. A step carries a matter onward; a quietus
  discharges it;
- for every leaf after the bundle's first: the word `upon` and a tab;
- for a leaf that calls another matter in aid: the words `in aid of` and that
  matter's style.

The lines under a head line are the leaf's matter, and run to the next head
line or to the end of the bundle.

The office has kept its bundles on more than one machine over the years. A
line may be ended with a newline alone or with a carriage return before it,
and a bundle may open with a mark of the encoding it was written in. Neither
the carriage return nor that mark belongs to the line it stands in.

Matter set out in full from another paper is copied between double rules. A
double rule is a line of four equals signs and nothing else. Whatever stands
between double rules is matter set out under the leaf above it; it is not
leaves of the bundle.

## What a bundle's leaves settle

The first leaf of a bundle obtains of itself. Every later leaf obtains if,
and only if, it is entered upon the tab of the last leaf that obtains before
it.

A bundle is read from its last obtaining leaf. If that leaf is a quietus,
the bundle lies quiet, and the day on that leaf is the bundle's quiet day.
If that leaf is a step, the bundle is in hand.

A bundle's heft is the count of its leaves that obtain.

These three — the lie, the quiet day and the heft — a bundle's own leaves
settle, and no paper of the shelves settles them.

## What a matter still wanted comes to

The office does not part with papers another matter is leaning on. A leaf
that obtains may call another matter in aid; a call carried by a leaf that
does not obtain calls nothing.

A bundle any bundle in hand calls in aid is wanted, and a wanted bundle is
in hand as well, whatever its own leaves settle. Being in hand, it wants in
its turn whatever it calls in aid.

Wanting is carried through until it reaches no further. Begin with the
bundles their own leaves leave in hand. Take in every bundle those call in
aid; then every bundle the newly taken in call in aid; and so on, until a
turn takes in nothing new. Every bundle not taken in by then lies quiet and
is bound.

A bundle's quiet day and its heft stand as its leaves settled them, whether
it is bound or wanted.

## The papers of the shelves

The calendar, `/app/registry/calendar.csv`, lists every shelved bundle in
style order, with a day, a lie and a heft against each style.

A shelved bundle's filename opens with a letter for the lie, `q` for quiet
and `h` for in hand, then the day in eight figures, an underscore, the
style, and `.txt`.

## Binding night

On a binding night, every bundle that lies quiet is bound off, and every
bundle in hand stays on the shelf exactly as it stands.

The quiet bundles go to the binder in quiet-day order, earliest first;
bundles sharing a quiet day go in style order. A volume takes bundles as
they come until the next bundle would carry the volume's tale of heft past
the swell; that bundle opens the next volume instead. A binding night opens
with a fresh volume, whatever the last night's closing volume still had to
spare, and volume numbers carry on from the standing run in the muniment
room.

The swell — how much heft one volume will take — is the bindery's own
custom, held since the registry began and written down nowhere.

## The bound bundle

A bound bundle is moved to its volume's folder and takes its shelfmark for
a name. The shelfmark is the volume and the place: V09-04 names the fourth
bundle laid into volume nine. On disk that bundle stands at

    /app/registry/muniment/V09/09-04_<style>.txt

with the volume in two figures twice over, the place in two figures counted
from 01 as the volume takes its bundles, and the style as the calendar
gives it. The shelf filename goes with the shelf; nothing of the lie letter
or the day carries over.

Binding moves papers and alters nothing. Every bundle reads byte for byte
after the night as it read before, wherever it now stands, and nothing else
under `/app/registry` is changed, added or removed.

## The binding list

The night is recorded at `/app/registry/binding_list.csv`. The first line
is the header:

    style,quiet,heft,shelfmark

Then one row per bound bundle, in the order the binder took them: the
style, the quiet day as the leaf gives it, the heft, the shelfmark. Then a
totals row:

    TOTALS,<bundles bound>,<tale of heft bound>,<volumes opened>,<tale to spare in the closing volume>

Then the closing row, naming every bundle left in hand, in style order,
joined with semicolons:

    IN HAND,<style>;<style>;<style>

The archived list of the last night stands at
`/app/registry/muniment/last_binding_list.csv`, laid out the same way.
