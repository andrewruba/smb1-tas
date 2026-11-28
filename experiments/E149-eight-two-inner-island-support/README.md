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
