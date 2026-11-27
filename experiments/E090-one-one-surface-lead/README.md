# E090 — Carry a faster 1-1 surface start into the flagpole

R000 starts playable 1-2 on frame 2486 and finishes in 17,868 displayed
frames. E047 reached the castle late by a quarter pixel. Its six-interval
timer starts on 1817, one update past the conditional earlier gate at 1816.
The actual section target is playable 1-2 on 2465 or earlier. Measure
the full run from power-on in pinned FCEUX before promoting a record.

E047's Right input on 1078 gains 5/16 pixel after returning from the
bonus room. The original first short hop also has neutral on 1066 and
Right on 1070. The verified `X_Physics` and `ImposeFriction` routines
predict that moving that Right update to 1066 reaches speed 24 and force
240 one update earlier. Neutral on 1070 should retain that force and
speed at the landing while adding a quarter pixel of total movement.
Right on 1082 and 1083 may also change the stored force at speed 40,
helping the Left preparation at 1176 retain running speed. At the same
stair times, the combined changes could supply a lead of 10/16 pixel.
These positions require gameplay verification.

The existing 5/16 lead makes Mario land on the flagpole base instead of
slipping past its side. The lower flag contact requires a clear path to
the shaft at integer X3158–3161 and a contact height that lets Mario start
the castle walk without the flag-lowering wait. Explore the last stair
jump with the new position and force. `DoFootCheck`, `LandPlyr`,
`HandleClimbing`, and `FlagpoleRoutine` govern those contacts.

## Fixed surface and stair screen

Replay exact R000 from power-on through 1048 in native nesl with the
unmodified NES game. Use five surface schedules through 1083: inherited,
Right1078, move Right1070 to 1066, combine those two changes, or combine
them and add Right on 1082 and 1083. The remaining inputs through the
early stairs are inherited. Test leaving the final stair without A or
taking off with A on 1230–1235, held one to four updates. Either leave
1234–1239 horizontal inputs alone or add Right on those six frames,
preserving A. Use Right on 1288 to test the forward-facing grab.

This gives 250 changed inputs and the direct and restored R000 controls,
bounded by 62,788 native updates through 1293. Observe actual grounds and
positions at 1070, 1072, 1081, 1176–1177 and the final stair, and the first
floor and flag contacts. A competitive contact earns a separately defined
timing replay through the first playable frame of 1-2. Inherited later
rows, the second controller, and reset history are preserved.

```sh
python3 experiments/E090-one-one-surface-lead/scout.py --check
python3 experiments/E090-one-one-surface-lead/scout.py
```

Generated configs, full trial logs and unselected movies stay in ignored
`local/experiments/E090/`.
