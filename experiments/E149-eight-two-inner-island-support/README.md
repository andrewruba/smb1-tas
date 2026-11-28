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

The later-stomp batch completed all 344 histories. Forty
demote the bird on 12295, two updates later than E144.
The [selected movie](candidates/late-stomp.fm2) demotes at
X3206.5/Y101 while the Paratroopa is at X3216/Y101.
The Koopa is at X3225/Y133 on 12312, 1.5 pixels farther
west than E144's Koopa on that update. Mario's right side
hits the island first, leaving X3234.8125/Y114 at raw zero.
The four Y112 ground histories finish their corrections
at two positions west of X3236. None reaches inside Y128.

Pinned FCEUX 2.8.0 from the original start matches all 21
full game RAM observations for the [eastward foot movie](candidates/east-foot.fm2)
and all 33 for the later-stomp movie. [Evidence](evidence.json)
pins the inputs and compared traces.

## Drop lower before crossing the west-side probe

Move the first jump one update later. The projected first
stomp occurs on 12297, farther west. The new descent can
pass 12311 at X3234.9375/Y113, still west of the first
right-side probe. Then a running update can reach beyond
X3237 before the first too-deep foot contact. Use a fresh
Left input to direct the next correction east, then sample
the inside Y128 floor on descent. Check the actual stomp,
preparation and foothold independently. The source model
does not decide the live enemy overlap.

Use E015's original start through 12257. Use Left on 12258,
then A on 12259–12290. Test eight updates of Left+B starting
on 12275, seven starting on 12271, or a one-update change
to either start or duration. Use Right+B before the brake,
B alone from its end until a running recovery on 12300,
12301 or 12302, and retain the A window. Use Left+B on
12313 or 12314, neutral for two updates, Left+B again,
then another neutral update before Right+B resumes. Compare
that base input against a fresh six-update A hold beginning
on 12316, 12317 or 12318. For the two exact brake patterns
also test A alone on 12316, held one or three updates. The
436 changed histories and one control end at 12338. A distinct inside support at Y128 or
east lower ledge earns follow-up only if it survives.

```sh
python3 experiments/E149-eight-two-inner-island-support/lower.py
```

The lower approach completes all 436 histories and finds 20
inside supports on 12315. In the [surviving replay](candidates/inside-row.fm2),
the 12297 stomp leaves the Koopa west of the island check.
Mario passes X3234.9375/Y113 on 12311, then reaches
X3237.3125/Y128 with a live grounded state on 12315.
Left+B+A on 12316 launches before the Koopa catches up.
The jump reaches live upper ground on 12334 and
X3248.5625/Y96 at raw 25 on 12338. Pinned original-start
FCEUX matches all 29 shared full game RAM samples and
confirms the upper recovery.

## Carry the surviving jump across the last gap

Use the surviving movie through 12338. The next target is
the west foot of the last stair at integer X3284/Y192.
E135's earlier route already starts lower on the east lip.
This branch instead approaches that stair from an upper
running departure. A controlled fall can test the foot at
Y192 directly as the first overlap from the west.

On 12339 use Right+B, Left+B or Left+Right+B. Otherwise
use Right+B until a Left+B brake on 12340–12353. Hold
Left+B throughout the brake or switch to B alone after
the first update. Resume Right+B on 12355–12374. Also test
uninterrupted Right+B. The 1,681 changed schedules and one
control per batch end on 12390. Score live Y192 support and any
progress to the stair head probe at X3288. A viable result
still needs the actual earlier 8-3 transition and finish.
The initial combined job exceeded the harness's 1,000-trial
limit before playback. Two batches preserve the same inputs.

```sh
for mode in brake coast; do
  python3 experiments/E149-eight-two-inner-island-support/gap.py "$mode"
done
```

The two batches complete 1,681 changed schedules. There
are 1,237 west-stair contact diagnostics. None reaches
grounded X3284/Y192 after the side correction. The [closest
stair movie](candidates/stair-side.fm2) reaches X3282.9375
while falling at Y192 and raw 24 on 12374. The next update
uses 1.5 pixels of rightward displacement and lands briefly
before the one-pixel westward correction. Mario is grounded
at X3283.4375/Y192 with raw zero on 12375, 9/16 pixel short
of retaining foot overlap. On 12376 he is falling again.

Pinned FCEUX matches all 21 overlapping full game RAM samples
from 12365 through 12385. The five batches total 2,589 changed
histories. They establish the different island landing, a
surviving jump and a brief next-stair contact. No tested
history earns a flag continuation or a new 8-3 timing.

```sh
cp experiments/E149-eight-two-inner-island-support/candidates/stair-side.fm2 local/experiments/E149/stair-side.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E149/stair-side.fm2 \
  --out local/experiments/E149/fceux-stair-side-repeat --start 12365 --end 12385
```
