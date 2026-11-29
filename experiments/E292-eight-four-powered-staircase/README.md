# E292 · Bound the powered 8-4 staircase departure

R000 enters the first 8-4 pipe on 15747 and starts room two on
15917. With the ordinary approach, entering on 15746 needs at
least X92.5 on 15263 and the running cap thereafter. E125 closes the
Small Mario opening from X40/Y80. E287 shows that an extra update at
the raised pipe would change the useful Fire Mario jump, so check
whether standing or crouching can gain that update in room one.

## Archived starts and model

Use the unchanged original-start Fire Mario observations from E240.
Both donors start the first castle room upright at X40/Y80, facing
right with zero speed and acceleration remainder. MrWint's `3665M`
begins there on 64514. HappyLee and Mars608's `3728M` begins there on
64472. Both reach X90.0625 at raw speed 40 after 40 updates. Compare
the model to 40 archived updates per donor, including stance and the
horizontal and vertical movement bytes, before evaluating the bound.

Reuse the E125 staircase terrain, movement and pruning formulas.
Add Fire Mario's stance to the tracked state. The standing head
samples Y+4 and the upper side samples Y+8. Crouching restores the
small head sample at Y+18 and the side samples at Y+24. The lower
sides and feet are shared. Effective Down sets crouch on the ground,
and the engine preserves it in the air. Grounded Down with a direction
clears effective Down and horizontal input together. The source
anchors are `PlayerCtrlRoutine`, `PlayerMovementSubs`, `ChkCollSize`,
`SideCheckLoop`, and the `BlockBuffer_*_Adder` tables.

Start at the archived X40/Y80 state. Check every distinct grounded
movement/stance input class and both A states with all four horizontal
masks in the air. Keep exact matching states together at each update.
For pruning, grant two raw speed units per update up to raw 40, or
one pixel of rightward correction with speed reset. A state survives
only if its resulting optimistic X can reach 92.5 on elapsed update
40. Retain E125's limits of 2,600,000 live states per update and
220 million transitions. The model treats the opening staircase and
ceiling only. The E027 and E076 platform timing is a separate bound.

## Result

All 80 archived updates match. The search completes 35,689,792
modeled advances, including 194,560 ceiling contacts, and peaks at
537,218 retained states. Every potentially qualifying state has
been eliminated by elapsed update 30, equivalent to R000 frame
15253. In that last expansion the best surviving parent projects at
most X91.5 on the X92.5 checkpoint, even with the extra movement
granted by the pruning rule.

This closes the standing and crouched staircase openings within the
measured start and modeled geometry. A different arrival, a new
forward position change, or a route that can exceed the later
running envelope would need its own evidence. There were no new
gameplay trials and no measured timing gain.

The reproducer reads the original movies and pinned traces. It
compiles the stance variant into a temporary directory and removes
the build and trace extracts afterward. [Compact evidence](evidence.json)

```sh
python3 -B experiments/E292-eight-four-powered-staircase/compare.py \
  | diff -u experiments/E292-eight-four-powered-staircase/evidence.json -
```
