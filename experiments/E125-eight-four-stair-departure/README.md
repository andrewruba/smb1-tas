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

## Staircase movement model

Screen all distinct A/B/direction movement classes using the
stock dry-land movement, including the descending foot check,
both side corrections and the solid ceiling at Y32. Begin at
the verified 15223 state. Check movement fields against four
original-start FCEUX traces and the saved E115 native side
contact. Keep exact modeled states within a frame. To discard
a state, grant it either two raw speed units up to raw 40, or
a one-pixel correction that clears speed, on each remaining
update. Only discard it if neither option can reach X92.5 on
15263. The model bounds staircase movement from this state and
does not vary the room entrance or introduce other objects.

First exclude an accepted jump on 15224 or 15225 to cover the
intervening and no-jump routes. Then run the same screen with
both updates available. Cap each run at 2,600,000 retained
states per frame and 220,000,000 transitions. A cap hit leaves
the corresponding bound incomplete. A state passing the gate
earns a real controller trajectory and replay before it can
be counted as an earlier pipe opportunity.

```sh
python3 experiments/E125-eight-four-stair-departure/check_model.py \
  > local/experiments/E125/model-evidence.json
python3 experiments/E125-eight-four-stair-departure/check_model.py --all-starts \
  > local/experiments/E125/model-all-evidence.json
```

## Verified result

Both batches completed all 840 changed histories and both
restoration checks. The strongest changed position on 15263
is X86.625. The best ordinary projection from a recorded
middle or lower support is X89.0625.

The [no-hop catch](candidates/middle-step-coast.fm2) uses
B alone on 15238 while airborne. A on 15239 does not launch.
Mario reaches X60.9375/Y96 at raw 21 on 15251, inside the
ledge that the straight E034 run-off missed. Even allowing
two raw speed units per update afterward gives X85.875 on
15263. Pinned FCEUX confirms all 53 full RAM samples from
the native replay. No earlier pipe continuation qualifies.

Both arithmetic screens pass all 198 saved updates. With
the first two jumps excluded, 21,073,820 transitions leave
no state that can reach the gate on 15251. With all initial
jump inputs available, 23,470,516 transitions exhaust the
same reachability test by 15253. This broader run includes
49,248 transitions with a ceiling head contact. These bounds
cover the modeled staircase, its ceiling and the saved
entrance. A different room arrival or object interaction
requires its own evidence.

[`catalog.py`](catalog.py) checks the [evidence](evidence.json)
against both native batches and the original-start replay.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E125-eight-four-stair-departure/candidates/middle-step-coast.fm2 \
  --out local/experiments/E125/fceux-middle-step-coast-001 --start 15223 --end 15275
python3 experiments/E125-eight-four-stair-departure/catalog.py
```
