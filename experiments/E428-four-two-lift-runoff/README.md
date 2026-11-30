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
