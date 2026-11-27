# E127 · Model the final 1-1 flag-base contacts

R000 starts playable 1-2 on 2486 and finishes on 17,868
displayed frames. An earlier ordinary ending must write the
six-interval timer by 1816. E047 is a quarter pixel short of
the earlier castle collision. E116 found an earlier ground
contact on 1284 but no qualifying direct flag grab.

## Starting state and hypothesis

Use the measured E116 approach states on 1280 from its four
completed surface batches, including their original-start
controls. The local flag tiles and small-player probes are
the ones measured in E047. A different duration of foot or
side contact, a fresh jump or a change in saved moving
direction might make the direct flag entry early enough.
The short fixed ending models conditioned on one Y schedule.
This screen computes the actual dry-land jump and drop from
each retained beginning state instead.

Use the verified source `CheckForJumping`, `JumpSwimSub`,
`DoFootCheck`, `DoPlayerSideCheck`, `ImpedePlayerMove`,
`FlagpoleRoutine` and `ClimbingSub`. Reuse E047's horizontal
movement arithmetic. Validate position, movement and grab
routine against the actual saved inputs and read-only RAM
through the first flag contact. Check both independent
power-on controls and native batches before trusting the
arithmetic.

## Finite screen

Enumerate through 1289 from each distinct measured movement
state on 1280. Allow all effective A/B/Left/Right/Up/Down
movement classes, with the real grounded Down filter. Merge
only identical modeled positions and movement states at each
update. Grant 2.5 pixels of rightward motion per remaining
update when pruning states west of the narrow shaft gate.
Stop with incomplete evidence above 600,000 retained states
per layer or eight million transitions. No game state is
written. Full arithmetic output stays in `local/experiments/E127/`.

Archive direct contacts through 1289. A direct contact at a
new height, a grab earlier than 1288, or a better candidate
under E047's castle walk earns fixed input playback through
actual 1-2. Compare written timer and section timing before
claiming a gain. Full reconciliation of a new record requires
pinned FCEUX from the original start and the displayed axe
and ending.

The first search passed the observation comparisons and
hit the state ceiling on 1287. Apply a final-two-update
vertical cut. A direct grab from either side needs Y162–167
with rising speed. A descending foot overlaps the base before
the shaft check, and a single update from Y160 or Y176 ground
cannot enter the direct band. In the last two updates, a head
bump or a new landing cannot supply a rising contact in time.
Check the remaining one or two vertical updates without
depending on the future horizontal inputs.
