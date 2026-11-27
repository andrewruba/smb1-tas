# Growth-state recovery: observation and one conditional hop

This note follows root's separately committed E053 acquisition pilot. The
original source predictor files remain unchanged. I launched no emulator and
generated no new controller history. The new run is native evidence only.
`recovery-evidence.json` pins the run and selected actual RAM snapshots.

## Observed pickup, then obstruction

The primary history matches the predicted source setup:11634 ground at
X1608.8125/raw9/force124;11635 skid atX1608.875/raw1/force160/facing3;11651 pickup
atX1609.875/Y127. Engine9 then holds position. Cleanup changes to engine8 on11710,
and the first movement update is11711. The one-frame-later pickup jump does not
collect the item in its declared horizon.

The primary11710 full RAM contains state0, raw1, force160, cache1, facing3,
moving1, vy−2, vertical fraction0/dummy0, vertical force32/fall112, collision253,
status1/size0. PreviousA_B_Buttons and A_B_Buttons are both128. TimerControl has
just cleared. This is an unsupported nominal-ground state produced by growth.

With the tested Right+B continuation,11711 sets facing1 and BG changes state
tofall2. Slow upward drift reachesX1611.1875/Y121 on11715. Frames11716–11721
then perform six negative corrections while the feet overlap the block with
invalid height; frames11722–23 push right again. At11730 the resulting state is
X1608.8125/Y159/raw5. It is alive and powered, but this tested recovery loses too
much time to assume the Bill wait can pay it back.

## Fresh-A requirement and exact proposed repair

`HandlePowerUpCollision`/`SetPRout` sets state0 (`10448–10457`, `10601–10610`).
`ProcJumping` tests that state, not a fresh geometric support test (`4910–4942`).
Thus the first ordinary update after growth could initialize another jump
before BG changes it to falling. However the tested history leaves previousA128
through growth: `PlayerChangeSize` does not reload A_B_Buttons, and GameEngine's
SaveAB copies that stale value (`4538–4561`, `4139–4141`). Merely adding A11711
to the existing parent would not be a fresh press.

The narrow proposed prerequisite is therefore:

1. On11651 clear A with neutral input. Current position integration still predicts
   the sameX1609.875/Y127 pickup; gravity force is changed after that displacement.
   Vertical fraction becomes64 instead of0, but the later fresh jump resets it.
   SaveAB now stores0, which growth preserves.
2. On11711 hold Right+B+A through11727,17 frames, then Right+B. The fresh jump
   resets vertical speed/force/dummy and retains facing3 because it skips grounded
   facing update. The two-direction face supplies doubled friction416, but cached
   speed below25 initially selects walking cap24.

Minimal comparison: original pickup parent, release-only control, and release
plus this17-frame jump, through11775. No further hold sweep is suggested here.
The exact new definition and original-start exports belong to root.

## Source-predicted first useful support

Starting from the measured11710 X/raw/force/facing and resetting jump physics,
the fixed17-hold calculation gives:

| Frame | X | Y before collision | Raw X speed | Meaning |
| ---: | ---: | ---: | ---: | --- |
|11711|1610.0625|123|3|New jump from nominal ground state|
|11724|1621.5625|82|24|Walking cap reached|
|11730|1630.5625|71|24|21.75px ahead of tested RB recovery|
|11754|1666.5625|144|24|Right foot1678 is before cannon|
|11755|1668.0625|148|24|Right foot1680 samples cannon176; nibble4 permits landing|

The expected last event aligns toY144 on the cannon, preserving raw24. It is a
particularly narrow contact:16 held frames predict arrival too low; a long
32-hold arc delays landing. Those comparisons are source calculations, not
additional attempted histories. The main17-frame calculation also assumes no
unpredicted enemy, head or side interference; actual replay must check them.

On a successful11755 landing, Right+B can set the running cap. Granting the
ordinary subsequent acceleration with no further obstacle gives11775
X1710.8125/raw40, losing7.25px versus instantaneous cap40. From there, reaching
the first accepted flag-X threshold3446 cannot occur before12470. This is an
optimistic lower bound, not an ending prediction; it ignores all later contact,
Bill synchronization, size-dependent collision and final alignment costs.

The revised parent is therefore not closed by the tested RB-only endpoint's
bound. It is also not a demonstrated saving. The immediate gate is actual
released pickup plus fresh post-growth jump and live powered cannon support,
followed by a measured comparable-section continuation if that gate succeeds.

Source anchors refer to the same pinned verified `prg.asm`; full input and run
identities are retained separately. This is a controller-reachable state-reset
hypothesis, not RAM injection or a modified emulator state.
