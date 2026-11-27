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

## Adapt the low flag contact to the measured lead

The 250 fixed histories complete. Moving the Right input forward gives
X2634.0 at 1070, 1/4 pixel ahead of R000 with the same speed 24, force 240
and grounded Y144. The combined speed and force changes leave the
[retained surface movie](candidates/faster-surface-start.fm2) 5/8 pixel
ahead on the final stair at 1231. The unaltered final jump reaches
X3156.5625 and lands on the top of the flagpole base at Y160 on 1281.
Only the stock-position variants get the direct low grab with their
inherited contact inputs. The best matches E047's 7/16-pixel fraction
and rightward movement at 1288.

Search from 18 measured states after 1278. For each of the three faster
surface schedules (`shift`, `combined`, `combined-force`), use the
no-final-jump, 1232 single-frame jump and 1233 single-frame jump. Keep
each with its two existing force preparations. This pairs full-speed
approaches at Y149 or Y153 with a lower route where Mario is already on
the floor. The ground route can build a different jump from the floor
while the full-speed approaches can change the direction of the first
base contact.

Use the unchanged E080 native search worker. Each seed keeps up to
256 controller histories per frame and tries all 16 combinations of
Left, Right, B and A through 1293. Preserve a still-live unchanged seed
and record the position, height, horizontal fraction and movement
direction of every direct low flag grab. The width and state grouping
are search heuristics. Each batch of six has a ceiling of 368,640
branches plus the fixed prefix and replay comparisons. The total
adaptive ceiling is 1,105,920 branches. Compare actual castle arrival,
timer write and playable 1-2 in a separate fixed replay for useful grabs.

```sh
for surface in shift combined combined-force; do
  python3 experiments/E090-one-one-surface-lead/contact.py "$surface"
done
```

### Grounded Down inputs and actual section timing

The adaptive search completes 702,912 branches. The quarter-pixel
schedule yields 128 direct grabs on 1288–1290, each at Y164 with leftward
movement stored. The two larger leads yield no direct grab in their sampled
histories. Try a distinct input available only while standing. `PlayerCtrlRoutine`
clears the effective directions when Down and a horizontal direction are
held on the ground. `GetPlayerAnimSpeed` still sees the saved controller
directions. Below the running-speed threshold, this can change the skid
or stored movement direction while leaving facing alone.

Use E090's fast run-off at frame 1278, E080's earlier floor on 1284 and
E047's forward-movement control on 1285. Replace one update in
1281–1285, 1285–1287 or 1286–1288 respectively with Down, Down+Left,
Down+Right or Down+Left+Right. Remove A from the preceding rows.
Jump one or two updates later with A alone or any of the three
horizontal choices. Hold A for one or two updates and use Right
beginning two or three updates after the jump. Remain neutral between
the chosen pulse, jump and steering changes. The three batches add
1,408 changed histories through 1296. Record whether the Down input
actually found grounded speed below 28 and whether a direct flag grab
follows.

Time the direct grabs from both searches through 2520. Group by the
observed height, horizontal and movement state, clock and camera bytes.
Use up to 128 representatives, preferring high direct grabs and then
the earliest grab with the lowest timer units, rightward movement and
largest fraction. Also time the original and E047 controls and the
faster approach with its ordinary flag grab. The score is actual
playable 1-2, with the castle arrival and six-interval timer retained
as intermediate evidence.

```sh
for route in fast-floor early-floor stock-floor; do
  python3 experiments/E090-one-one-surface-lead/pulse.py "$route"
done
python3 experiments/E090-one-one-surface-lead/timing.py
```

## Verified outcomes

The three Down-input batches record 1,024 presses from the intended
grounded state, with zero direct low grabs. Their unchanged E047 control
retains its 1288 contact. All 15 selected adaptive grabs replay with the
same full grab-frame RAM and start playable 1-2 on frame 2486. The
earliest changed low grab reaches the castle on 1415 and writes the
six-interval timer on 1818. The 5/8-pixel approach with an ordinary
flag descent starts 1-2 on 2507.

Pinned FCEUX confirms the faster surface start, the 5/8-pixel lead on
the last stair and the resulting landing on top of the base. The
[quarter-pixel low grab](candidates/quarter-pixel-low-grab.fm2) also
replays from power-on. It reaches 1-2 on 2486, the internal axe on
17867, the displayed finish on 17868 and the ending on 18757. Its
three captures around the displayed axe frame match R000 exactly.
R000 remains the project best.

This experiment adds 1,675 fixed entries, including the timing replays
and their two explicit comparison movies, plus 702,912 adaptive gameplay
branches. [Compact evidence](evidence.json) pins the input histories and
verified events. Rebuild it with
`python3 experiments/E090-one-one-surface-lead/catalog.py`.
