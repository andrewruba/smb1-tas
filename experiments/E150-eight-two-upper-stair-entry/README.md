# E150 · Reach the last 8-2 stair above the low landing

R000 starts playable 8-3 on 13122 and finishes in 17,868
displayed frames. The earlier comparable 8-3 start is
13101. A different setup needs the actual section change
and original-start finish verification.

E149's direct fall from Y96 approaches the tall X3296 stair
at Y192. The right side reaches its solid column at X3283.
From the last clear X3282.9375, retaining X3284 after the
one-pixel side response requires raw speed 33 or more. The
observed drop has already lost its running cache, so its
airborne cap is raw 24. A continuously rightward running
fall would reach the side well before Y192. The column is
solid from Y80 through Y224 in the observed map.

Test the earlier first contact while the running cache is
still high. If the frame reaches a solid foot too deep for
grounding, `DoFootCheck` uses the moving direction for the
one-pixel response. A subsequent Left input can turn an
invalid-foot response east once the right foot overlaps the
column. Preserve the resulting upper foothold and test X3288
for the head probe and X3294 for the left side probe. These
are intermediate game states. The lower route and ending
remain separate tests.

Start on 12338 from E149's pinned `inside-row.fm2` at
X3248.5625/Y96, raw 25. Use Right+B, with zero or one
B-only, Left+B or Left+Right+B update on 12339–12345.
Begin the contact input on 12351–12361. Compare one or four
Left+B updates, or one Left+B followed by three or seven
B-only updates. Resume Right+B afterward and include pure
running after each preparation. The 990 schedules and one
native control run through 12370. Preserve original commands
and controller 2. Record the actual side and foot response,
height, position and any resulting ground. Keep bulk data
under ignored `local/experiments/E150/`.

```sh
python3 experiments/E150-eight-two-upper-stair-entry/entry.py
```

## Verified higher ground

All 990 changed schedules produce a higher west-side stop.
163 reach upper ground with X at least 3284. None produces
an inward foot correction or reaches the X3288 head probe.
The [furthest landing](candidates/upper-ground.fm2) reaches
X3282.9375/Y112 at raw 38 on 12355. On 12356 the right foot
lands on the Y112 row. The side correction leaves grounded
X3284.375, raw zero and cached speed 39. The next rightward
input leaves X3283.375 with another westward correction.
Pinned FCEUX matches all 23 original-start RAM observations
from 12348 through 12370. See [evidence](evidence.json).

## Shallow jump to the west face

From the same 12338 island movie, use the running jump's
initial vertical speed of −5 and falling force 144. Releasing
A early can leave the apex close to the Y69–79 deep-foot
band above the standard Y64 snap. A slow descent there may
allow several consecutive inward corrections after the first
right-foot stop. The relevant side, foot and landing routines
are `BlockBufferColli_Side`, `DoFootCheck` and `ImpedePlayerMove`.

Use Right+B, with zero or one B-only or Left+B update on
12339–12349. Start A on 12339–12346 and hold it for 1, 2,
3, 4 or 6 updates. Preserve the special directional mask
where it overlaps A. The 920 schedules and one control end
on 12370. Observe first X3284 overlap at Y69–79 and speed
sign. A real stop there with retained foot X earns a separate
Left and neutral continuation. Ordinary stair-top support
is a diagnostic. Score actual 8-3 or full-run timing only
after original-start replay.

```sh
python3 experiments/E150-eight-two-upper-stair-entry/hop.py
```

The 920 changed hops produce 74 shallow stops with the
right foot still on the stair's horizontal span. The two
furthest start their stop at X3284.3125 on 12356, one at
Y69 and the other at Y70. The inherited motion gives them
three more updates in Y69–79 before the next legal snap.
The other reported contacts include 116 normal stair-top
landings. No initial hop reaches the head-probe depth in
the lower band.

## Follow both shallow stops inward

Use the `p12349-b-j12344-a1` and `p12349-b-j12342-a2`
original-start histories through 12356. Compare every
combination of the four horizontal masks on 12357–12360,
with B held. Resume Right+B through 12370. Replay from the
same 12338 branch, replacing the prefix with the exact
controller masks from the two exports. Score the maximum
inward X, ground at the next row, and probes at X3288 and
X3294. This is 512 variants before removing any duplicate
or unchanged history, plus one native comparison. The
expected three corrections allow at most X3287.3125 before
the next ordinary contact, even ignoring the left input's
westward fraction. Native playback checks that bound and
any difference in the collision sequence.

```sh
python3 experiments/E150-eight-two-upper-stair-entry/inward.py
```

## Verified inward contacts

All 512 continuations complete. 256 produce an inward
contact and 64 make three. 160 reach the Y80 floor inside
the face. In the [deepest replay](candidates/inward-foot.fm2),
the three eastward corrections advance Mario to X3287.25
on 12359, 3/4 pixel short of the head probe. The next foot
contact grounds him at Y80. The westward side response
leaves X3286.3125 on 12360. No branch reaches X3288 or
X3294 in the lower band.

Pinned FCEUX matches all 21 full game RAM observations
from 12350 through 12370. The three batches total 2,422
changed histories and three controls. The new higher
landing and inward sequence produce no earlier 8-3 split.

```sh
cp experiments/E150-eight-two-upper-stair-entry/candidates/inward-foot.fm2 local/experiments/E150/inward.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E150/inward.fm2 \
  --out local/experiments/E150/fceux-inward-repeat --start 12350 --end 12370
```
