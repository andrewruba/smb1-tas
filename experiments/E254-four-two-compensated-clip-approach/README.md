# E254 — Recover a higher acceleration phase before the 4-2 clip

E122 enters the correct source pipe on 7161 and the World 8 pipe
on 7711. A correct source entry by 7160 could carry the roof route
to the previous lives-screen tick. Confirm any actual earlier
playable 8-1 in pinned FCEUX and measure the displayed axe from
power-on before awarding time.

## Measured starting states and hypothesis

E237 produces twelve original-start inputs with the same X438.0625,
Y176 and raw speed 40 after 6772. Their forces span zero to 44 in
steps of four. Without movement compensation they hit the wall on
6786. Its fixed `rescue-208` route uses Left on 6773 and Right on
6775 while keeping A. It restores the wanted path and obtains the
X479.5625/Y128 clip at force 112 on 6796. The higher phases can
change the raw movement on 6779 and 6786 even with that same pair.
Independent steering may keep the game inside the earlier contact
window and carry a distinct force through the clip.

E204's verified approach reaches the same deep position with forces
through 140. At the lower force, E242's two eastward corrections can
reach Y112 early and leave a short camera-hold interval. Here the
diagnostic gates are a zero-raw-speed Y128 clip with at least force
144 and camera no farther east than 361 on 6796. Actual source
qualification needs X564.125 at 6843 with 132 integer pixels of
camera separation under the measured approach.

## Bounded movement and playback comparison

Use the twelve saved E237 positions on 6772. Hold the measured A
profile. Independently test each horizontal direction mask on
6773–6781, followed by the fixed E237 rescue inputs through 6796.
Use the measured jump heights and loaded terrain, the verified
friction, and normal small-Mario head, foot and side probe order.
Retain the positive approaches that stay inside the saved integer
X corridor and preserve its side-contact pattern. Check model
positions, velocity, force and masks against the pinned `rescue-208`
trace before ranking the distinct deep states. Cap the work at
ten million advances or 200,000 states per layer.

Replay up to six distinct modeled leaders from power-on in pinned
NTSC/original-PPU FCEUX to 6843. Use the recorded E242 two-correction
inputs after 6796, with exact camera and Y112 support observations.
A measured support that can reach the pace gate earns an independent
continuation using the actual movement and source entry. Preserve
commands, controller 2 and simultaneous directions. Large traces
and unselected inputs stay in ignored `local/experiments/E254/`.

## Steering through the two foot contacts

The first screen keeps the original steering after 6781. Extend the
independent horizontal inputs through 6790, when the original path
has already taken both deep-foot corrections. Keep the same measured
A profile, per-frame integer X corridor, and side-mask checks. Compare
the deepest states with the same 6796 force and position criteria.
Use the same search bounds. Outside the initial position cutoff,
the widened comparison finds grounded candidates as far east as
X479.4375 with force 196. A greater force can still repay a small
position loss on exit. Replay the three highest forces at each of the
two easternmost new X positions, provided the position is at least
X479.3125 and force is at least 144. This spends at most six replays
on the widened group. Record measured position and separation on
6843 and the exact relaxed movement bound from each usable support.
Earlier or different vertical jump geometry remains outside both
comparisons.
