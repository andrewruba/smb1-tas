# E230 · Brake the overlooked left-facing 1-1 flag descent

R000 and E167 reach playable 1-2 on 2486 and the displayed
axe on 17,868. E167's direct flag grab on 1288 leaves Mario at
X3266.75 on 1413, one quarter pixel short of the X3267 castle
probe. Both routes reach castle task 2 on 1414 and start the
six-interval timer on 1817. On the same load sequence, a timer
write by 1816 can catch playable 1-2 on 2465. Verify the actual
split and full finish from power-on for any improvement.

## Observed setup

E164's completed scouts provide 81 distinct eligible 1278
states per parent under E167's selection rule. E167 retained
the two furthest states per height and parent, 12 per parent.
All 13 direct-contact leaders from E167's complete model come
from one stock Y149 start. E208 used all 22 distinct Y141
starts. It covers a higher descent and does not include the
Y149 state here. The E164 contact continuation used one
direction choice on 1280 and never held Left on all three
falling updates 1279–1281 from this faster-surface start.

Use the exact E164 faster-surface
`scout-lead-001/candidates/j1202h14-j1230h3.fm2`. Its SHA-256 is
`211b8c0201fda0ca95c41653169565d0e3e06e1d3548b3a8361e27701cf91c5c`.
At 1278, Mario is X3149.0625/Y149, raw and cached speed 40,
moving right, facing left, with horizontal force 144.
The falling speed is 4 and vertical fraction is 248.
Both faster Y149 starts used by E167 face right. During the
first three unobstructed falling updates, their ordinary
braking can remove at most one raw speed unit per update.
That leaves X3156.1875 or farther east on 1281, where the foot
samples the flag base and snaps to Y160. At the overlooked
start, facing opposes movement and doubles the dry running
brake to 456/256. Hold Left through 1281 to reach the projected
pose just west of the first base support.

| Frame | Mario X | Mario Y | Raw speed | Horizontal force |
| --- | ---: | ---: | ---: | ---: |
| 1279 | 3151.4375 | 153 | 38 | 200 |
| 1280 | 3153.75 | 157 | 37 | 0 |
| 1281 | 3155.9375 | 161 | 35 | 56 |

All positions after 1278 in this table come from the checked
game arithmetic. The 1281 position sits 1/16 pixel west of
the first foot overlap. Whether the later base contacts can
produce a better grab still depends on the next controller
inputs. Using already recorded E167 tails after an extra
direction choice on 1282 did not give a direct grab in the
source arithmetic.

## Finite continuation

Confirm the archived movie and milestone hashes and verify the
inherited movie rows byte-for-byte through 1278. Keep controller 2,
movie commands and simultaneous directions. Fix Left alone on
1279–1281. From the single predicted 1281 position, apply E167's
checked exact movement and contact step through 1289, trying
all its effective airborne and grounded input classes. Merge
equal states and apply the E167 permissive later contact cuts.
Stop at 250,000 states per update or two million advances.
A limit leaves the model incomplete.

Rank direct engine-5 grabs by frame, height, moving direction
and the castle timing projection. For Y164, use the measured
48-update flag setup and castle walk with clock 370 on 1288 or
369 on 1289. Earlier, differently placed or projected
timer-1816 contacts earn up to six actual native continuations.
If the model completes with only a slower direct grab, replay
the strongest one for comparison. In all cases replay one
fixed diagnostic holding Left through 1281 and retaining the
archived suffix afterward. Use R000 through the shared branch,
plus the direct and restored R000 controls. At most 15,768
native updates through 2520.

Observe the archived 1278 state, actual 1281 air and near-edge
position, flag mode and contact height, castle task 2,
six-interval timer and playable 1-2. A new actual split needs
pinned FCEUX original-start timing through the displayed axe
and the ending. Keep real game observations separate from the
model's projected gate.

```sh
python3 experiments/E230-one-one-overlooked-flag-descent/contact.py check
python3 experiments/E230-one-one-overlooked-flag-descent/contact.py model
python3 experiments/E230-one-one-overlooked-flag-descent/contact.py play
```

Generated trials and full observations stay under ignored
`local/experiments/E230/`.

## Result

The eight-update model completes 22,572 advances. Eight
direct contacts on 1288 reduce to one contact class. The
[retained native continuation](candidates/left-facing-direct-grab.fm2)
matches the archived 1278 state and reaches X3155.9375/Y161,
raw speed 35 and force 56 on 1281. The independent fixed
diagnostic reaches the same 1281 pose and stays outside the
direct grab with its inherited later inputs.

The retained movie takes a direct flag grab at X3161/Y164 on
1288, with leftward moving direction and zero position
fraction. On 1413 it reaches X3265.3125, 1.6875 pixels west of
the castle probe. Castle task 2 runs on 1415 and the timer
starts on 1818, each one update after R000 and E167. Playable
1-2 still starts on 2486. The route confirms a different
braking setup with the same section time. The replay ends on
2520.

Pinned FCEUX reproduces the direct grab and playable 1-2
from power-on. All 43 shared full-RAM samples agree with the
native run. [Compact evidence](evidence.json)

```sh
python3 experiments/E230-one-one-overlooked-flag-descent/catalog.py \
  | diff -u experiments/E230-one-one-overlooked-flag-descent/evidence.json -
```
