# dynamo/muniment-room

A solicitors' registry works its year-end binding night. Three hundred matter
files — bundles of dated, chained leaves — stand on the open shelves. The agent
settles each bundle's state from its own leaves under the registry's written
customs, binds the settled ones into numbered volumes packed to an unstated
capacity, moves and renames every bound file to its shelfmark under the
muniment room, leaves the live ones untouched, and records the night in
`/app/registry/binding_list.csv`.

## Approach

Everything the agent needs is under `/app/registry`: the customs (every rule
and the record layout), the shelves, the office calendar, and the muniment
room holding the volumes and archived binding list of earlier nights, bound
under the same customs. The task is won or lost on reading the bundles as the
customs read them; the packing, renaming and record-keeping downstream are
exact but ordinary.

## Environment

One image built from the pinned python base. The registry ships inside a tar
so its bytes survive any checkout, and is laid out under `/app/registry` at
build time. No network, clock or randomness is involved anywhere.

## Verification

`tests/test.sh` runs pytest. Structure is asserted before values on the
binding list (with cosmetic line-ending and byte-order-mark differences
levelled), and the final state of the whole registry is compared in both
directions against an expected manifest, byte for byte. The stored answer is
itself recomputed by an independently written evaluator inside `tests/`, and
negative controls assert that the tempting shortcut readings are refused.
