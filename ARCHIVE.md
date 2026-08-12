# dynamo/muniment-room — accepted reference copy

Private archive of the Terminal-Bench 2 task `dynamo/muniment-room`, exactly as
it was accepted. The upstream repository and the fork it was submitted from stop
resolving once an accepted task is merged; this copy is the surviving record.

**Keep this repository private.** It ships the ground truth under
`task/tests/`, and graded agents run with open internet.

## Provenance

| | |
|---|---|
| Source repo | `handshake-project-dynamo/dynamo-d3bfd1d-file-and-media-operations` |
| Pull request | #2, branch `submission` |
| Accepted commit | `ba48e8f1b9e9a641228d4daf8ae705e261912f74` (this repo's `main` points at it; `ARCHIVE.md` and `_evidence/` are added on top) |
| `task/` tree | `08dc15c6cc3514808ce9a19d0cf7fd4031d616f2` — verify a restore against this |
| Accepted | 2026-08-12, label `accepted` |
| Category | File and Media Operations / Batch rename and organization |
| Model / agent tested | Opus-4.8 / Terminus-2 |

## The result

**pass@2: 0 solved of 2** and **pass@5: 0 solved of 5 — five good valid
failures, avg@5 = 0.000.** Zero solves across all seven trials, with no
timeouts, no infra errors and no verifier issues in either set.
`difficulty_crux` and `approach_validity` PASS on all seven.

All sixteen pipeline jobs green, `pass2_suggestion` skipped: static, rubric
(PASS, all criteria), duplicate (**UNIQUE** — closest lexical candidate is
TB2 `constraints-scheduling`, an unrelated meeting-slot task), enforced
similarity, validation, ratelimit, pass@2, deep review (PASS), AVA (PASS),
tier-1, all three Per-Check QC jobs, trials.

Four of the five pass@5 failures took the calendar shortcut. **Three of those
four had already computed the correct 151 bound bundles by the proper
leaf-chain algorithm in an early dry run, then abandoned that answer** after
finding their heft and lie values disagreeing with the calendar's columns. The
fifth wrote a fully correct implementation and lost a single leaf to an
unstripped byte-order mark — total heft 1462 against 1463 — which moved the
V12/V13 boundary and shifted every shelfmark after it.

## What the task is

A records office holds each matter before it as one bundle of leaves on the
open shelves. On a binding night the settled bundles leave the shelves for
numbered volumes in the muniment room, each renamed to its shelfmark, and the
night is recorded in one list.

Three things have to be got right, and the office's own papers do not help.

**A bundle's state is settled by its leaves, not by the papers about it.** The
first leaf of a bundle obtains of itself; every later leaf obtains only if it
is entered upon the tab of the last leaf that obtains before it. In 45 of the
300 bundles a run of leaves copied from an old office file sits at the tail
and none of it obtains. The shelf filename, the calendar row and the last head
line all agree with each other and all disagree with the chain — and the
calendar's `heft` column equals a count of head-shaped lines with double-ruled
quotations included, so the cross-check an agent naturally runs corroborates
the wrong reading rather than exposing it.

**A matter another matter still leans on does not leave.** A leaf that obtains
may call another matter in aid; a bundle any bundle in hand calls in aid is
itself held back, and holds back whatever it calls in turn. The held set is a
least fixpoint and runs four turns deep. Forty-three bundles carry a call and
most of them bind anyway, so carrying one signals nothing.

**The swell is written down nowhere.** How much heft one volume takes is
recovered from the archived list of the last night — the closing volume's tale
plus its reported spare — and it is settled there at exactly one value under
every enumerated wrong reading.

Both principal errors change the *shape* of the answer rather than its values:
volumes pack to a capacity in quiet-day order, so one wrong admission displaces
every shelfmark after it. Reading the chain wrongly moves 91% of rows and
corrupts the in-hand row; ignoring the calls in aid moves 91% likewise, and
each figure is measured with the other decision taken correctly.

The archived list of the last night is reproduced byte for byte under 18
enumerated wrong readings, so validating a pipeline against the worked example
returns a clean bill either way. That is deliberate: a worked example only a
correct implementation can reproduce teaches an agent that it is wrong without
teaching it where, and it grinds to a timeout, which counts for nothing.

## Running it

The task is a standard Harbor / Terminal-Bench 2 layout.

```
task/
  task.toml
  instruction.md          the only thing the agent sees
  solution/solve.sh       calls solve.py; never enters the image
  environment/            Dockerfile + data/ COPYed to /app
  tests/                  test.sh + test_outputs.py + audit.py + data/
```

The oracle must score 1 and an untouched environment must score 0:

```sh
docker build -t muniment:dev task/environment
docker run --rm -v "$PWD:/repo" muniment:dev sh -c '
  tar -xf /repo/task/environment/data/registry.tar -C /app/registry &&
  cp /repo/task/environment/data/calendar.csv /repo/task/environment/data/binding-customs.md /app/registry/ &&
  cp -r /repo/task/tests /tests && python3 /repo/task/solution/solve.py &&
  sh /tests/test.sh && cat /logs/verifier/reward.txt'
```

## `_evidence/`

Every sticky comment and check rollup the pipeline posted, captured as it
landed — the platform rewrites its stickies in place, so these are the only
copies. The set includes the accepted pass@2 and pass@5 analyses with their
per-trial rubrics and fail reasons, and the earlier blocked rounds, which is
what shows *why* the accepted round differs from them.

Raw Actions job logs are deliberately excluded: they record the trial harness
configuration.
