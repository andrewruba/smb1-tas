# E091 — Carry a faster 8-3 opening to the flagpole

R000 starts playable 8-3 on frame 13122 and playable 8-4 on
15223. In the observed 8-3 replay, Mario first reaches raw speed
40 on 13154 at X78.0625. There are only 2/16 pixel of horizontal
movement losses from there through frame 14485. Most of the
approach's movement loss occurs during the opening acceleration.

E074 ran below the final floating step and reached the last floor
at full speed. Its lowest early flag grab was Y161 at clock 244.
E028 reached a direct low grab five frames after the clock fell to
243 and paid for three fireworks. An earlier horizontal position
could give Mario time to enter the base from the lower corridor or
take a different jump from the last step. Its effect on the flag,
castle timer and next section requires a separate measured replay.
The ordinary earlier gate is the six-interval timer by 14929 and
playable 8-4 on 15202. A full-run improvement requires a pinned
FCEUX replay and the calibrated displayed axe endpoint.

## First two jumps

The opening uses Left+Right to prepare facing, then a short first
jump with Right. `X_Physics` doubles acceleration when the prior
facing and movement disagree. Its walking-limit test can hold a
short jump at raw 24 until Mario is grounded again. `ProcJumping`
and `ImposeFriction` select the next jump and acceleration using
the current grounded state and carried fraction. Test a different
first landing and a quicker second launch before any obstacles.

Replay R000 from power-on through 13122, when small Mario stands
at X40/Y176 with raw speed 0. Before the second jump, hold Right
and use one of nine first-jump schedules. The first set starts with
Left+Right or Left+Right+B on 13123, then jumps on 13124 while
holding A one, two or three updates. The second set uses Right+B
on the ground and either omits the first jump or jumps with
Right+B+A on 13123 or 13124 for one update.

Cross those schedules with a preparation beginning on 13142–13149.
Test Right+B for one update, Right+B for two updates, Left for one
update, Right+B then Left, or neutral then Right+B then Left. Start
Right+A immediately after the preparation and use Right through
13154 or through four updates after that jump, whichever is later.
After the Right interval use A alone until 13160 or 13178, then
neutral through 13203. Inherit R000 again from 13204. Use a distinct
unchanged baseline replay for comparison.

The 720 combinations give 636 distinct changed histories through 13215,
bounded by 72,456 native updates including the original prefix and
repeated baseline.
Observe first full running speed and Mario's position, height, motion,
and horizontal force through the opening and at 13215. Rank grounded
full-speed histories at 13215 by horizontal position, then keep motion
and force information for evaluating the inherited jumps. A lead here
earns a separate, defined continuation through playable 8-4.

```sh
python3 experiments/E091-eight-three-opening-pace/opening.py
python3 scripts/try_inputs_v2.py --config local/experiments/E091/opening.json \
  --out local/experiments/E091/opening-001
```

Generated configurations and complete run data are kept under ignored
`local/experiments/E091/`.

## Opening results

All 636 changed histories completed the opening check. The earliest full
running speed remained 13154 at X78.0625. No changed history was ahead
on 13215. The nearest two were at X230.4375/Y176 and raw speed 40, one
eighth of a pixel behind R000. Their horizontal force was 84 versus 244.

An original-start replay of the nearest changed opening in pinned
FCEUX matched the native samples at 13154 and 13215. The inherited Left
on 13244 reduced speed to 39, where R000 kept 40. By 13500 the changed
movie had stopped at X834.5 while R000 was at X943.0625. The replay did
not reach playable 8-4 or the ending. The exact candidate and replay
are local-only. [Compact evidence](evidence.json)

## Flagpole prerequisites

The final live Hammer Bro is at X2975 on 14300 in the original-start
R000 trace. It's defeated by 14310 and has left the active slots by
14340. `MoveHammerBroXDir` caps its ordinary rightward movement at
0.25 pixel per update. Even if it moved right on every update and
stayed active, that measured actor could only be at X3015.25 by 14461,
when the castle star appears at camera X3233. `OffscreenBoundsCheck`
normally removes a Hammer Bro after the camera gets about 17 pixels
ahead of it. The observed castle star takes slot 0 with the pole flag
in slot 5. This measured enemy layout offers neither a late stomp at
the flag nor the five occupied slots required by E051.

On E074's upward route, the previous Y171 update must stay at
X3410.9375 or farther left to clear the base. The next Y166 update
can reach at most X3413.4375 at raw speed 40, 9/16 pixel short of
the shaft. A faster approach alone cannot change that one-update gap.
The demonstrated E028 clip instead enters the base while descending
and takes six updates from first base hit to the direct Y164 grab.
Preserving clock 244 requires the grab by 14490. Translating the
observed sequence to that deadline needs first base contact by 14484,
where the uninterrupted R000 position is X3402.9375. Matching E028's
X3414.25 approach there takes 11.3125 pixels of lead. These bounds
apply to the observed contacts. A new way to get into the base or
land in the Y165–167 band would change the prerequisites.
