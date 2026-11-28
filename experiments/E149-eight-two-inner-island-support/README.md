# E149 · Turn into the final 8-2 island from its west side

R000 starts playable 8-3 on 13122 and finishes in 17,868
displayed frames. An earlier comparable ending needs the
six-interval timer armed by 12828 and playable 8-3 on 13101.
Any full-run gain needs original-start verification.

Branch from E144's independently verified `second-stomp.fm2`
at 12309. Mario is at X3236.4375/Y103, raw zero, force 60,
with the right movement bit cleared by the first invalid foot
contact. The local Koopa is at X3225/Y124 and its contact bit
has just cleared. In the saved movie the next two foot
responses push Mario west and the second stomps the Koopa.

`DoFootCheck` uses the moving direction to choose the sign of
`ImpedePlayerMove` when the sample is too deep to land. Left+B
on 12310 can flip the next response east. Neutral on 12311
can make a second eastward response. Enemy collision uses
the bounding box built before that correction. The predicted
pre-correction X3237.375 on 12311 still overlaps the Koopa
at X3226, despite the corrected X3238.375. Native playback
will show whether the alternate moves change the stomp or
produce a distinct inside Y112 support.

Try all eight combinations of Left, Right and B on each
of 12310 and 12311. Use either B alone or Right+B on 12312,
then hold Right+B through 12329. Keep commands and controller
2 intact. Allow up to 128 changed histories and a control.
Record live Y112 ground at or beyond X3236, ground at the
east lip at Y192, and the lower next stair at X3284/Y192.
Only a distinct useful contact earns a further jump and flag
continuation. Bulk observations stay in `local/experiments/E149/`.

```sh
python3 experiments/E149-eight-two-inner-island-support/island.py
```

## Change the Paratroopa's first stomp

The first batch completed 128 changed histories. Thirty-two
made both eastward corrections, reaching X3238.375/Y111
on 12311. All 128 still stomped the Koopa that update. None
reached the inside support. The widened X comes after the
position used to decide the enemy overlap.

E144's observed first stomps all occur on 12293. Brake before
E144's earliest test to miss that contact while still west of
the Paratroopa. An approach moving right on 12295 may stomp
the bird from farther west and delay the walking Koopa's eastward
progress. The collision direction, initial step and survival need
native observations. This stage preserves the original enemy
setup through 12253 from E015's `slot0-completed.fm2`.

Use Left or Right+B on 12257. Start A on 12258 for 30–33
updates. Use Left+B beginning on 12281–12286 and ending
on 12290–12296, inclusive. Use Right+B elsewhere, retaining
A during the overlap. Compare eight more routes using Left on
12257, A on 12258–12289, and eight Left+B updates beginning
on 12280 or 12281. Coast with B alone until Right+B resumes
on 12308 or 12309. Use Left+B on 12314 or 12315, then two
neutral updates before resuming Right+B. The slower coast can
miss the Y112 landing and restore an eastward correction before
the Y128 row. The predicted X3238/Y128 on 12316 only helps if
the Koopa overlap and subsequent floor can be managed.

This is 344 changed histories and one control through 12336.
Record first stomp, position and direction of the Koopa, west
face contact, and any inside support. Compare actual actor
positions and X at the new collision frame before spending a
continuation.

```sh
python3 experiments/E149-eight-two-inner-island-support/actor.py
```
