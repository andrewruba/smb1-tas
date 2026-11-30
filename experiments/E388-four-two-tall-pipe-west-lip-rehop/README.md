# E388 · Jump from the 4-2 tall-pipe west foothold to its upper lip

R000 is the parent. The retained E311 route reaches the correct source
pipe on 7161, the World 8 pipe on 7711 and playable 8-1 on 7933.
Use the existing ordinary approach gate of X1336.625, raw speed 40,
132 integer camera pixels and destination 47/0 on 7152. An actual
source latch by 7160 must retain 47/0 through descent, reach the
World 8 pipe by 7710 and playable 8-1 by 7912. Score a faster run with
the calibrated original-start displayed axe and ending.

## Starting state and hypothesis

Use E328's pinned [deep foot](../E328-four-two-deep-tall-pipe-foot/candidates/deep-foot.fm2),
SHA-256 `fe532288519b7fbf1415ac50ec834bf26bc046b37ec1e4ff61449fbcc787f218`,
and `local/experiments/E328/fceux-deep-foot-001`. On 7096 Mario has
X1238.375/Y96, camera X1125, raw speed zero, cache 1, horizontal
force 28, right blocked and side timer 16 after the ground snap.
E328's native recovery archive also contains Y96 supports with
the same coordinates and clock, cache 0 or 1 and force 28, 116,
144 or 172. Authenticate and deduplicate their first grounded
states before using them. E372 bounds the first west-side Y96
landing from the earlier ledge and leaves a fresh jump from it
outside scope. E369 starts from E327's X1247.375/Y80 state.

From the Y96 support a low-speed jump held for three updates
projects Y70 on 7104, when the side probe is above the tall pipe's
Y96 west-side tile, then descending Y67 on 7108.
If the right foot at X+12 reaches X1248, it can snap to Y64 on
the upper west lip. The target range is integer X1236–1245,
outside the raised X1256 plant on the west side. One illustrative
schedule starts Left+B+A on 7097, retains B+A on 7098–7099, then
uses B alone through 7104 and Right+B afterward. It aims to
retain some negative speed through the early wall samples. The
vertical projection does not establish the horizontal state, survival,
or a pace pass for this input.

The archived plant keeps Y72 through the end of 7111 and checks
player collision on odd movie updates. A west-lip walking jump
after 7108 would sample Y60 on 7109 and Y52 on 7111. This can
cross above the plant if the 7109 incoming box is still west
of it. The release must also preserve forward speed and camera
separation. At X1245.9375 after 7116, even full cap for the
remaining 36 updates falls short of the 7152 position gate.

## Bounded model and replay gates

1. Verify the E328 archive inputs, restored control, the loaded
   west wall and top tiles, and match the stock Y96/E327 motion
   controls with E367's dry step. Compare E369's player and plant
   boxes, timer, movement flag, parser slots and internal parity
   against E328 before reusing the plant trace. Source-read the
   walking jump, terrain and contact logic. Report an unclassified
   box or mutable tile separately. Preserve simultaneous directions.
2. From the distinct archived first Y96 roots, allow independent
   grounded dry inputs while remaining on that foothold and fresh A
   on 7097–7104. Branch independent dry inputs through the first
   landing or 7115. Retain only real first Y64 west-lip supports at
   integer X1236–1245; log other first supports as diagnostics. Check
   the explicit three-update hold sequence against the same model.
   Use the validated live plant predicate, the 2.5-pixel cap and a
   favorable joint pace/camera envelope. Allow four million total
   exact advances and at most 450,000 states per root/date layer.
   Report any root, date or tile left outside the completed scope.
3. Deduplicate eligible Y64 landing states by frame, full modeled
   state, plant phase and loaded terrain. Carry at most four with
   the greatest joint projection, allowing independent dry input
   and a fresh jump across the plant. Use at most one million exact
   advances per root and four million total, with the same layer
   cap. Keep the E369 plant check where supported and require both
   clearance and the 7152 gate. Screen exact positions before the
   odd collision updates, including the first rising update. Use
   at most 400,000 favorable bound cache states and six million
   reset checks with the documented conservative fallback.
4. An exact 7152 pass earns up to four native replays, plus one
   original-start FCEUX confirmation of the successful geometry.
   Then use the documented earlier source and World 8 continuation
   to verify the actual split and displayed axe. Leave all movie
   commands and both ports unchanged outside the defined controller
   1 changes. Use no changed emulator histories if the model
   yields no exact route. Keep bulk evidence in
   `local/experiments/E388/`.

## Result

The E328 native archive contains 16 live first Y96 supports that
reduce to eight exact movement states. All share the pinned position,
camera, blocked side and plant state. The pinned E328 trace matches
17 modeled updates from 7092 through 7108. The unchanged control
then touches the coin brick at X1232/Y144 on 7109, outside the dry
model's supported tile set. The two pinned plant traces agree over
the 14 overlapping states from 7096 through 7109. E369's original
checks supply the later validated plant box sequence.

The explicit three-update hold produces a modeled west-lip support
on 7108 at **X1237.75/Y64**, camera X1125, raw and cached speed 3
and timer 4. The path loses its joint projection on 7099. At the
modeled support, the relaxed forward bound alone is X1329.75 on
7152, **6.875 pixels** below the pace threshold.

The independent comparison completes 6,104 exact advances, plus
12 for the explicit witness. The last frontier layer is empty on
7100. The joint screen rejects 4,740 modeled updates. No branch
is discarded for unsupported terrain, a mutable head contact or a
plant collision in those layers. The favorable projection uses
14,722 cache states and 238,888 reset checks, with no fallback or
limit. None of the eight initial states can supply a qualifying
first Y64 reland within this model and the stated first-launch
family. No continuation, native controller replay or timing run
was earned. A different first Y96 root or a release from the
earlier west Y80 support remains outside the comparison.

[Compact evidence](evidence.json)

```sh
python3 -B experiments/E388-four-two-tall-pipe-west-lip-rehop/rehop.py search \
  | diff -u experiments/E388-four-two-tall-pipe-west-lip-rehop/evidence.json -
```
