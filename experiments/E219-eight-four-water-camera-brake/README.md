# E219 · Brake on the water-selection camera step in 8-4

R000 enters the water pipe on 16549, reaches playable water on 16719
and finishes on displayed axe frame 17868. This experiment asks
whether Mario can start turning sooner by dropping his speed on the
same ground update that places the camera at X3345. A timing lead
requires the correct pipe by 16548 and playable water by 16718.
The full-run outcome uses the calibrated displayed axe from power-on.

## Archived setup and prediction

E213's east-floor scout supplies the original-start controller prefixes.
The archive contains 216 grounded selections on 16503, with raw
eastward speeds 33–40. Its return calculation began from already
selected destinations. It placed its best modeled 16548 return at
X3409.75, 4.8125 pixels east of the mouth.

In E213's `r1-j16461-a15-f0-c0-b0` history, the measured floor has
Y128, camera-relative X112, and an expired running timer on 16501.
The stock Right+B inputs give these archived observations.

| Frame | Mario X | Raw east speed | Horizontal force | Camera X | Parser task | Scroll accumulator | Destination |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 16501 | 3453.25 | 40 | 180 | 3341 | 2 | 13 | 101/1 |
| 16502 | 3455.75 | 40 | 152 | 3343 | 1 | 15 | 101/1 |
| 16503 | 3458.25 | 40 | 124 | 3346 | 0 | 18 | 2/0 |

Keep Right+B on 16502. On 16503 use simultaneous Left+Right,
with or without B. `X_Physics` uses the slower cap when the two
direction bits differ from the current moving direction.
`ImposeFriction` still moves east on the mixed direction.
`OnGroundStateSub` stores facing 3. A raw cap of 24 moves Mario
1.5 pixels to X3457.25, with force 104. This advances the integer
camera by two pixels to X3345. The scroll accumulator should
be 17 and the in-progress parser task should still finish.
The actual water selection requires observation. Releasing all input
on 16502 and using Right on 16503 gives another predicted cap of 24,
also at camera X3345, with different facing and force. The 17
archived ground tuples that meet this prediction start with different
force and position, including X3457.0625 forecasts on 16503.

## Bounded comparison

**Camera and selection.** Retain one exact archived movie prefix
through 16501 for each of the 17 distinct X and movement tuples.
Check the pinned E213 archive and each prefix movie digest.
The table shows the ten schedules on 16502–16504. Then hold
Left+B through 16518. Observe the camera, parser, destination,
horizontal force, facing and first floor with water selected.
Use the same three grounded movement equations to compare the
first three updates against the native playback. The comparison
uses 170 changed histories and one direct and one restored R000
comparison, with at most 40,287 native updates.

| Buttons on 16502 | Buttons on 16503 | Buttons on 16504 |
| --- | --- | --- |
| Right+B | Right+B | Left+B |
| Right+B | Left+Right | Left+B |
| Right+B | Left+Right+B | Left+B |
| None | Right | Left+B |
| None | Left+Right | Left+B |
| Right | Left+Right | Left+B |
| Left+Right | Left+Right | Left+B |
| Left+Right | Right+B | Left+B |
| Left+Right | Right | Left+B |
| Left+Right | Left+B | Left+B |

**Prep for the return.** Keep histories that reach the actual
selected water floor with camera at least X3345 by 16505 at
raw eastward speed 0–24. Start E213's bounded ordinary ground
calculation at that first floor and at their observed 16518 floor,
when available. Its envelope assumes level floor from X3422 to
X3506.9375, open collision and no scroll lock or side timer,
and gives the future return generous horizontal movement and
suitable height, mouth support and Down. As in E213, keep
positions that could reach at most eight pixels east of
X3404.9375 on 16548 under that projection. The calculation
checks up to 15 million stock ground updates and 150,000 states
per layer. A limit means incomplete.

**Actual return and entry.** Use up to four prepared histories per
launch update on 16525–16534, retaining the best history per
left/right facing and cached-speed band (19–24 or at least 25).
If the calculation completes without a prepared history, take
the four best observed 16518 loaded floor histories by their
straight Left+B projection through 16532 and launch on 16533.
For each retained history, hold Left+B+A for five through ten
updates. Follow with Left+B or B alone through 16547. Try
Down or Left+B+Down on 16548 and Down alone on 16549–16550.
Resume R000's input after 16550 and observe through 16723.
The upper bound is 960 changed histories and at most 347,307
native updates including direct and restored R000. Check actual
Y80 support at the mouth, engine transition 8 to 3 with
destination 2/0, and destination 2/0 again in playable water
with the water area type and engine state 8. Replaying any new
selected floor or qualifying water arrival in pinned FCEUX
starts at power-on. If playable water precedes R000, a complete
pinned continuation must reproduce an earlier calibrated displayed
axe and the expected ending for a full-run time claim.

```sh
python3 experiments/E219-eight-four-water-camera-brake/route.py check
python3 experiments/E219-eight-four-water-camera-brake/route.py cap
python3 experiments/E219-eight-four-water-camera-brake/route.py screen
python3 experiments/E219-eight-four-water-camera-brake/route.py return
```

Trial inputs and full observations stay under ignored
`local/experiments/E219/`.

## Result

All 170 corrected histories selected water. In 68, Mario was
grounded when the game selected destination 2/0 on 16503 at
raw speed +24. The previous E213 minimum on that update was +33.
Original-start FCEUX confirms the [earliest slow selection](candidates/early-slow-selection.fm2)
at X3457.0625/Y128, camera X3345, force 12 and facing 3. The
camera's right edge advances from X3598 to X3600. The enemy data
offset for the water destination advances from 39 to 42 on the
same update. All 18 FCEUX samples match the native run.

Five other histories select 2/0 on 16504 at raw speed +20.
The [strongest observed return](candidates/closest-return.fm2)
does this at X3457.3125/Y128, camera X3345 and force 216.
It starts moving west on 16512 at X3463.25/raw −2. E213's
observed 16512 turn was at X3459.0625 at the same speed. The
slower initial selection leaves this route 4.1875 pixels farther
east at the reversal than that existing route.

The ground calculation checks 510 observed updates and completes
2,501,216 model updates from 272 observed starts. It finds no
launch that meets the defined return envelope. The four
straight Left+B preparations supply 96 actual return attempts.
On 16548 the westernmost is X3425.6875/Y81, raw −24 and
20.75 pixels east of the mouth. The changed histories have no
correct pipe entry or playable water through 16723. The
unchanged comparison enters on 16549 and reaches water on 16719.
Pinned FCEUX verifies the strongest observed return from
power-on, matching 45 shared full-RAM samples. The experiment
improves the raw speed at the early selection, with no timing gain.

The first batch used a harness-packed FM2 mask as ordinary
game-order input and failed the full-RAM check at 16501.
Its controller prefixes differed from the archived setup.
The corrected preflight reconstructs and compares all 170
original input prefixes byte-for-byte through 16501 before
starting the replacement batch. Only the corrected batch
contributes results.

```sh
python3 experiments/E219-eight-four-water-camera-brake/catalog.py \
  | diff -u experiments/E219-eight-four-water-camera-brake/evidence.json -
```
