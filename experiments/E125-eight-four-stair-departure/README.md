# E125 · Test the intervening 8-4 staircase launches

R000 enters the first 8-4 pipe on 15747 and starts the second
room on 15917, with a displayed finish of 17,868. Its ordinary
rightward line runs at 2.5 pixels per update from 15263 through
the pipe. With the same geometry, the earliest pipe entry on
15746 requires X92.5 or farther right on 15263, even granting
maximum speed on every later update.

## Source and starting observation

Replay original-start R000 through 15223 at X40/Y80 with zero
speed and force. The observed staircase has solid tops at
Y112, Y128, Y144 and Y160 ending at X47, X63, X79 and X95.
The player foot probes add 3 and 12 to integer X. Support at
Y80 needs X below 45, and support at Y96 needs X below 61.
`CheckForJumping`, `JumpSwimSub`, `OnGroundStateSub`,
`ImposeFriction` and `LandPlyr` determine whether an input can
launch, face against ground movement, clear the step or land
with running speed. In `X_Physics`, opposing facing can double
friction, and air motion uses the higher cap only at cached
speed 25 or above. Contact timing must be observed in playback.

E115 tested opening jumps on 15224–15225. Its best shallow
support on 15249 reaches X60.8125, raw speed 24, and falls
0.1875 pixels short even under an optimistic acceleration
bound. E034 tested delayed jumps on 15240–15251. E037's
width-limited adaptive search kept a transient lead and never
carried it to the earlier pipe. Test first A on 15226–15239
with an independent ground preparation and air steering.

## Fixed controller test

Begin with Left+Right on 15224, then hold Right+B on the
ground. Replace the update before the jump with either the
same mask, Left+B, Left+Right+B or B only. Launch with
Right+B+A and hold A for one to three updates. After launch,
continue Right+B or add one B-only pulse at four or eight
updates after takeoff, or one Left+B pulse at six or ten
updates. End on 15275. Inherit controller 2 and movie
commands. Use two batches of 420 changed histories plus
direct and restored parent controls. The total ceiling is
74,334 native advances.

Measure accepted A, earliest Y96 and Y112 support, raw X
speed and position on 15263 and 15275. A support that can
clear the X92.5 position gate even under optimistic recovery
earns a separate controller continuation and pipe check. An
earlier pipe or finish requires pinned FCEUX from power-on.
Keep exhaustive logs and unselected movies in ignored
`local/experiments/E125/`.

```sh
for starts in early late; do
  python3 experiments/E125-eight-four-stair-departure/scout.py "$starts" --check
  python3 experiments/E125-eight-four-stair-departure/scout.py "$starts"
done
```
