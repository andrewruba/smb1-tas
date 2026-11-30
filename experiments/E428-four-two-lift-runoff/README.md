# E428 · Run off the 4-2 lift without bumping the vine

The best verified source latch is 7161, followed by the World 8
pipe on 7711 and playable 8-1 on 7933. An earlier source route
needs the 47/0 latch by 7160 and must preserve that destination
through descent. Measure the actual World 8 pipe, playable 8-1
and displayed axe before scoring a run gain.

## Starting point and prediction

Use pinned E311 `remake-from-r000.fm2` through 7010. On the
unchanged update 7011, Mario rides the downward lift at
X983.5/Y132, raw and cached speed 40, camera X851. E311 jumps
on 7012, bumps the X1024 vine block on 7025 and reaches the far
shore on 7054. `LargePlatformCollision` and
`PositionPlayerOnVPlat` use the lift box and write the vertical
position. Keeping Right+B with A released should run off the
east edge, start falling by 7013 and land at Y176 near
X1023.5 on 7027 at running speed. This should also avoid
allocating the vine parent and child. E128's reported far-shore
search used positive A holds on a different lift phase.

The ordinary E311 cap line is 5/8 pixel behind the earlier
zero-scroll pipe approach. An earlier landing on the same line
matters for the source request only if another contact, actor
allocation or parser state changes the later approach. Compare
the X1352 and X1432 plants and the second Buzzy record. E384
shows that either retaining offset 13 with five occupied ordinary
slots, or occupying all six slots at offset 15, is necessary to
prevent the later destination write solely through slot pressure.
Check those prerequisites from the changed controller history.

## Bounded comparison

1. Authenticate the original-start E311 movie and trace. With
   the native V2 harness and a direct/restored E311 control,
   compare one Right+B run-off and fresh A on 7011–7013 for
   1, 2, 3, 4, 6 or 10 updates. Release A otherwise through 7038,
   then use the E311 suffix. Preserve all FM2 commands, controller
   2 and the exact opposing directions present in other rows.
   Run through 7164 with at most 19 changed schedules and
   12,000 native advances. Identify first ordinary far-shore
   support, pace and camera, vine bump, each relevant plant and
   Buzzy, pending record offset, free slots and actual 47/0
   request. Confirm the tile and actor load order in the original
   PRG0 disassembly. Score f7152 pace and actual f7160 Down
   eligibility independently of the far-shore landing date.
2. A living near-cap route with an earlier far-shore support or
   a distinct late actor sequence earns one original-start
   pinned FCEUX replay through 7245. Compare native and pinned
   RAM over their common frames. A changed route that reaches
   the mouth by 7160 and satisfies one of the slot-pressure
   conditions earns up to four Down-only pulse checks through
   7245. Use only the already tested controller histories with
   a measured prerequisite. Cap this timing repair at 8,000
   native updates per prefix and 14,500 pinned updates across
   two replays. If a correct earlier latch survives, define the
   transfer to the World 8 pipe and calibrated finish before
   proceeding. Keep larger evidence under `local/experiments/E428/`.

## Results

The 19 changed schedules and replay control use 10,244 native
updates. The [run-off movie](candidates/no-vine-runoff.fm2)
releases A on 7012–7038 and lands at **X1023.5/Y176 on 7027**,
27 updates before E311's far-shore landing. Raw speed stays 40
and the integer camera gap is 132 at landing. Pinned original-start
FCEUX through 7245 matches all 155 native RAM samples, and the
FM2 comparison confirms only the intended controller 1 edits.

The allocation difference is visible before the source pipe.

| Event | E311 | No-jump run-off |
| --- | ---: | ---: |
| Vine parent and child enter | 7025 | Absent |
| X1352 source plant enters | Suppressed | 7068 |
| X1432 plant enters | 7097 | Suppressed |
| X1160 plant erases | 7142 | 7142 |
| Data offset 13 advances to 15 | 7143 | 7143 |

The run-off leaves a slot for the X1352 plant when its pipe first
renders. The first Buzzy fills the slot left by the lift, so the
X1432 plant is suppressed. The old plant still erases before the
47/0 mouth and the second Buzzy is skipped. The run-off enters
the death routine on **7155** at **X1342/Y128**, with the source
plant at Y136. It never reaches the 47/0 latch.

The 17 schedules without the vine all die on 7155. The two A10
routes bump the vine and keep the source plant suppressed. The
earlier one jumps on 7011 and lands on 7052. Both reach
X1348.0625 on 7160 with saved scroll +1 and enter 47/0 on 7161.
No schedule supplies the slot-pressure or zero-scroll prerequisite
for an earlier latch. The verified World 8 latch remains 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E428-four-two-lift-runoff/runoff.py
diff -u experiments/E428-four-two-lift-runoff/evidence.json \
  local/experiments/E428/runoff-report.json
```

All 19 detailed native schedule summaries are in the ignored
`local/experiments/E428/all-schedules.json`.
