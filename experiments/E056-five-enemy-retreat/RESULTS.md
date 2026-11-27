# E056 survival, braking and enemy turnover

Three fixed controller-only histories now establish a living five-slot setup
through7900, but do not establish the castle overwrite or a timing improvement.
Together they complete23,700 verified FCEUX frames,1,899 full-RAM snapshots and
1,353 historical prefix pairs. One earlier SDL startup failure is preserved.

| History | Changed intervention | Measured outcome |
| --- | --- | --- |
|retreat48|Left7670–7717|Avoids oldcollision; replacement7752; death7859|
|active-brake|Right7711–7730|StopsX3372.25/Y112 at7740; originalSpiny catchesMario7793|
|stair-pass|A7776–7823 afterbraking|PassesSpiny, lands7828, replacement7880, alive7900|

The final selected movie is validated only through7900. Its remaining original
suffix is preserved but **unverified**. At7900 the oldest Spiny isX3240 moving
left0.5/update. Even the earliest castle-star camera3328 requiresX≥3256 for
this enemy to survive. It is already16pixels short before any departure time.
A turn, replacement or other retention mechanism is therefore still required;
the living count of five does not justify a castle continuation on its own.
No timing saving is claimed, and R000 remains17,868 displayed frames.

The separate [8-2 inventory check](eight-two-inventory-review/README.md) confirms
the prior missing fifth occupant: three cannon slots plus the finalparatroopa
provide four; the grounded Buzzy cannot follow. A12-pin/19-enemy-record audit
finds no additional Bill frenzy allocator. This closes no arbitrary changed
early route; it supplies no new affordable pilot.

## Initial retreat evidence

One new controller history completed an original-start7900-frame FCEUX replay.
633 full-RAM snapshots and402 historical prefix pairs pass independent checks.
The first display-initialization failure is preserved separately; it supplies no
gameplay observations. The explicit retry uses byte-identical inputs and settings.

The retreat avoids the E051 death at7697. Mario remains alive with five ordinary
slots at7697 and7770. Slot2's old right-moving Spiny clears7741; Lakitu fills it
with a new egg on7752 atX3322. These two source projections are now observed.

Neutral is not a brake while falling. At7717 Mario is X3382.8125/Y91 with raw
speed−24. On7723 he briefly lands atX3373.8125/Y112, then continues down the
stairs, finally stopping atX3308.6875/Y176. Camera remains3188. Slot2 lands7845
atY168 and moves left. At7858/internalcounter59 the collision boxes still have a
one-pixel vertical gap; at7859/counter60 they overlap and Mario enters death11.
The previous neutral wait died7697, so survival is162 frames longer. This does
not measure a faster route.

No EndFrenzy, pole flag, castle star or missing-flag ending occurs in the living
prefix. The old far-left Spiny cannot be counted as usable at castle loading.
The post-death state is explicitly excluded from inventory objectives.

`check_results.py` reconstructs evidence.json and20 checkpoint rows from pinned
local artifacts, validates the complete callback/frame sequence and402 RAM
pairs, and checks source/movie identity. The full selected FM2 is a diagnostic:
its living7770 prefix is useful, but the frozen continuation still dies7859.

## Follow-up evidence and stopping condition

Right braking was separately defined and executed after this observation. Its
source model matched372 historical fields before launch; all360 predicted
changed-path fields then matched actual FCEUX through7740. This model covers
only the declared movement window and terrain, not arbitrary enemy outcomes.
The measured static hold indeed fails to the approaching originalslot4.

The separately defined early A pulse clears that pursuer, reachesminimumY46,
lands7828, and stays alive through7900. Slot3 erases7870 and refills7880 atX3382.5,
confirming the second shared-timer replacement opportunity on a living history.
No EndFrenzy, pole flag, star or missing-flag ending appears. All later suffix
behavior is outside the executed horizon. Keep this fixture for a concrete new
turn/retention hypothesis; simply waiting longer or departing with the current
left-moving oldest enemy does not satisfy the measured spatial gate.

```sh
python3 experiments/E056-five-enemy-retreat/check_results.py
python3 experiments/E056-five-enemy-retreat/active-brake/check_results.py
python3 experiments/E056-five-enemy-retreat/stair-pass/check_results.py
python3 experiments/E056-five-enemy-retreat/eight-two-inventory-review/audit.py
```
