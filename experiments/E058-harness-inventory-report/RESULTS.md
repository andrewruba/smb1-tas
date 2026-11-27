# E058 results

The offline inventory report passes its six-archive regression. It consumes
5,481 existing RAM snapshots across 10 episodes and eight distinct complete
movies, producing 396 selected transition records. This work adds zero new
controller histories, emulator runs or emulated frames. R000 remains 17,868
displayed frames; no timing gain was measured.

## What is now available

[`scripts/report_inventory_events.py`](../../scripts/report_inventory_events.py)
supports the V2/V3 harness, E056 completed-frame FCEUX archives and the pinned
E043 native observation format. The existing harnesses and contact index remain
unchanged. See the [usage guide](../../docs/INVENTORY_REPORT.md).

The report separates observed slot activation and retirement from descriptor
changes, raw collision-byte changes and timer changes. It retains movie hashes,
source references, sparse coverage, both endpoint states and the last inventory
even when no event occurs there. Selected destination and loaded data-pointer
bytes remain separate observations, with no invented room initialization.

## Archived regression

| Archive | Episodes | Consumed snapshots | Emitted transitions |
| --- | ---: | ---: | ---: |
| E056 retreat | 1 | 633 | 49 |
| E056 brake | 1 | 633 | 43 |
| E056 stair pass | 1 | 633 | 62 |
| E043 R000 | 1 | 2,604 | 156 |
| E052 failure | 2 | 839 | 39 |
| E052 children | 4 | 139 | 47 |
| Total | 10 | 5,481 | 396 |

Forty direct input pins and the adapters' manifest hash chains protect the
consumed evidence. Nineteen selected frames supply 38 before/after endpoints;
independent byte extraction checks 2,508 slot fields. Seventeen emitted V3
context rows retain multiple observation sources. Full reports are local-only
under `local/experiments/E058/inventory-001/`; their hashes and selected events
are committed in `evidence.json`.

The decisive acceptance cases pass:

- R0004611 emits a frenzy-timer reload without slot activation. Inactive ID18
  storage does not count as a new enemy.
- R0004653 and5008 separately emit slot5 retirement and timer reset;4654 and5009
  emit the subsequent ordinary-slot activations.
- E0567741 distinguishes slot2 retirement from slot3's changed offscreen mask
  and prepared box. Slot3 remains occupied.
- E0567752 and the living stair-pass7880 replacement begin new observed active
  segments after recorded empty intervals. Sparse32→7300 gaps do not invent
  exact birth times.
- The retreat/brake death signals appear at7859/7793. Stair-pass has no observed
  death through7900, whose five-slot inventory is retained by an endpoint row.
- V3 snapshots receive their own before/at/after-failure labels. A reference
  to a later death does not retroactively label an earlier snapshot.

## Tool validation and corrections before regression

All 102 Python tests pass, including 46 new inventory tests. Synthetic cases
exercise duplicate conflicts, sparse coverage, stale IDs, linked-slot flags,
movie and file corruption, cyclic ancestry, context overlaps and contradictory
failure history. No tests load a game ROM or advance game frames. One existing
V3 test uses the native executable only as a Lua host for a pure context fixture;
the new inventory tests use Python alone.

Review caught and corrected two parser compatibility mistakes before this
archived regression: FM2 controller bits must use R128 through A1, and observations
past the input tail use neutral input. Explicit cases now cover all eight
buttons, simultaneous opposite directions, both ports, space release markers,
reset commands and neutral tails. A contradictory death/history pair is also
rejected. These were new reporter defects during development; old gameplay
inputs, traces, scores and harnesses were not changed.

## Limits and next use

These are sampled transitions, not unique game-object lifetimes or executed
initializer traces. Same-update erase/rebirth can remain invisible. Raw boxes
and masks may be stale or apply only to one collision path. E043 remains native
diagnostic evidence, and complete archive metadata does not independently
certify gameplay. Hook-backed room visits and automatic collision causes remain
unimplemented.

Use the report before expanding an inventory-dependent trial: inspect the last
living state, positions/directions and observed replacements, then define the
specific missing interaction. Preserve contact-changing children when they could
alter a known limit; the tool performs no automatic rejection or timing scoring.
No new gameplay family is justified solely by this successful tooling regression.
