# E164 · Skip a 1-1 staircase landing before the flag approach

R000 starts playable 1-2 on 2486 and finishes on 17,868 displayed
frames. E047's castle walk misses the earlier collision by a quarter
pixel. E080 still writes the six-interval timer on 1817. An ordinary
ending can reach playable 1-2 on 2465 if it writes the timer by 1816
and retains the measured loading path. Verify any qualifying split to
the displayed axe and ending from power-on in pinned FCEUX.
[E047 evidence](../E047-flag-moving-direction/RESULTS.md) ·
[E080 timing](../E080-one-one-stair-descent/README.md#timing-outcome)

## Earlier staircase setup

R000 is at X2955.9375/Y96, grounded at raw speed 40 on 1201.
Its two-update jump on 1202 lands at Y64 on 1212. E080 starts
changing A on 1213. E116 and E127 also inherit this earlier jump,
and E157's bonus-pipe work supplies no additional running lead.
Use the distinct Y96 support as a launch. A longer first jump
can clear the Y64 intermediate landing and may reach full-speed
Y48 support before R000 on 1231. A fresh jump before the old
run-off changes the fall schedule. Walking off Y48 preserves
the vertical position remainder left by that landing.

In the pinned PRG0 source, `CheckForJumping` selects gravity
from cached speed and clears `$0416` on a fresh jump. `LandPlyr`
snaps integer Y and clears vertical speed and force while
preserving `$0416`. `DoFootCheck` can land on the flag base
or eject Mario depending on the vertical sample and rise or
fall. `HandleClimbing` also requires the narrow integer X gate.
The original-start R000 trace and a read-only calculation with
the E127 movement model support screening the longer launch.
Grounded contact and the ending require actual controller replay.

## Fixed scout and contact continuation

Branch after 1201 on exact R000 and E090's pinned faster surface
movie. Use Right+B through 1239. Start A on 1202–1205 and hold
for 6–17 updates. Choose no second A or a one- or three-update
hold starting on 1221, 1224, 1227, 1230, 1232 or 1234. Inherit
the rest of each movie, including controller 2 and all commands.
This is 621 distinct changed histories per parent through 1293, plus
the automatic direct and restored comparison. Watch early
Y48 support, X and vertical phase before the flag base on 1278,
near-base floor support, and direct engine-5 grabs.

Select up to six exact controller histories with Y48 ground at
raw 40 by 1229 and a live pose of X at least 3145.5, raw speed
at least 24 and Y145–176 on 1278. Use one leader per parent and
Y band across that range, ordered by X and raw speed. Skip
duplicate branch RAM. From each selected movie, vary horizontal
input on 1280, the single update before a fresh A on 1283–1286,
and the direction on the A update. Use one A update and test
Right on the second or third update after launch. This gives
up to 384 changed contact histories per selected movie through
1293. The complete setup and continuation ceiling is 159,442
native advances including restoration and prefix playback.

Replay up to twelve direct-contact representatives from the
scout or contact batches. A grab through 1287, a distinct direct
height through 1289, or a Y164 rightward grab at 1288 with at
least 11/16 pixel of X fraction qualifies. Measure castle task
2, six-interval timer write and actual playable 1-2 through
2520. The timer/section batch has a separate 23,128-advance
ceiling. Retain meaningful intermediate gains and selected
movies. Any native 1-2 split improvement needs a pinned FCEUX
original-start replay and calibrated full-run measurement.

```sh
python3 experiments/E164-one-one-early-stair-descent/scout.py check
python3 experiments/E164-one-one-early-stair-descent/scout.py scout stock
python3 experiments/E164-one-one-early-stair-descent/scout.py scout lead
python3 experiments/E164-one-one-early-stair-descent/scout.py contact
python3 experiments/E164-one-one-early-stair-descent/scout.py timing
```

Bulk traces, generated configurations and unselected FM2s stay
under ignored `local/experiments/E164/`.
