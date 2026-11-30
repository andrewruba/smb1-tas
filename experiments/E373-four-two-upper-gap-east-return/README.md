# E373 · Check a return into the first 4-2 gap from its east bank

E311 enters the correct source pipe on 7161, the World 8 pipe on
7711 and playable 8-1 on 7933. The ordinary earlier source approach
needs X564.125 at raw 40 with 132 integer camera pixels on 6843.
An actual gain needs destination 47/0 through descent, World 8
entry by 7710, playable 8-1 by 7912 and the original-start
calibrated displayed axe replay.

E366 and E370 examine the first crossing of the gap at X464. Their
direct approaches end when Mario lands on the east bank at Y112.
Returning west off that support and turning east during the fall is
a different way of reaching the X480 deep foot or side. The stock
landing on 6784 is at running speed. A slower first landing could
turn sooner if it crosses the gap before the fall becomes too deep.

## Bounded comparison

1. Verify E128's pinned `upper-shelf-run.fm2` from frame 6775,
   X445.5625/Y112, raw and cached 40, fall force 144, through its
   east-bank landing at X468.0625/Y112 on 6784. Read the actual
   X448, X464 and X480 tiles, small-Mario feet and side offsets,
   normal Y112 support and the first unsupported step. Use
   `DoFootCheck`, `DoPlayerSideCheck`, `ImpedePlayerMove`,
   `GetPlayerAnimSpeed` and `X_Physics` in the verified source.
2. Bound all ordinary no-A approaches from the pinned state to the
   first east-bank support without a prior speed reset. Grant raw
   acceleration by two per update and the relaxed cap and skid
   choices already used by E342. Grant these choices before and
   after support, including in the air. Keep all sixteenth-pixel
   positions. An early return to the west bank may start another
   outward crossing. Grant every fractional phase on departure.
   Require the first arrival at X468 to occur while Y112 support
   is still possible. Check the largest allowed fall age from the
   retained force and pinned movement recurrence.
3. From any admitted east-bank landing, allow any ordinary ground
   movement on that bank followed by a westward drop into
   X461–467.9375, then a forward return inside the same gap. Grant
   a normal east-bank reland even when the vertical allowance is
   uncertain. A recontact may take the earliest admitted deep-foot
   fall age and the more favorable X467 side threshold. Grant a
   zero-speed reset, camera held as long as needed, and the best
   subsequent motion E349 allows, including future eastward
   one-pixel corrections. Compare with the 6843 pace at every
   admitted contact. Allow at most 3 million represented relation
   updates and 200,000 positions per layer through frame 6800.
   No jump, prior speed reset, or later west-bank recovery is in
   this family.
4. If an optimistic contact passes, record its gap departure and
   contact dates and do up to six million additional exact
   E366/E363 movement checks with up to 350,000 states per layer
   for the best two date pairs only. A joint exact pass earns up
   to four native continuations and a pinned original-start
   timing comparison. Preserve all original commands and
   controller 2, and keep bulk evidence in ignored
   `local/experiments/E373/`.

## Result

The pinned E128 trace matches 21 ordinary movement updates from
6775 through 6796. It shows the first departure on 6782, two
falling updates before the Y112 east landing on 6784, and raw
speed 40 at that landing. The loaded foot geometry gives the
unsupported X461–467.9375 interval. For retained gravity 144,
the first four falling movements can still give normal Y112
support. The earliest qualifying deep height takes five.

The relaxed comparison completes **1,769,406** represented
movement checks through 6800, with at most 41,299 positions in one
layer. It permits a first east landing on 6784 at raw 39–40. A
slower landing first reaches raw 18 on 6786. Across every admitted
landing and all subsequent ground movement, the earliest westward
departure is on **6797**. A five-movement drop from there cannot
produce a first X480 reset through 6800, even granting the earlier
and wider side threshold.

A later contact remains too slow. Starting in the gap at X467.9375,
grant a cap-speed step and the normal one-pixel west correction.
The reset leaves at most X469.4375. Even on 6801 the permissive
E349 continuation reaches at most **X554.1875** on 6843. No exact
search or native replay qualifies. The bound applies to this
no-A return without an earlier speed reset or a second west-bank
recovery.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E373-four-two-upper-gap-east-return/return.py \
  | diff -u experiments/E373-four-two-upper-gap-east-return/evidence.json -
```
