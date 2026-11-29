# E298 · Check 1-1 terminal descents that reach the flag floor one update early

R000 reaches playable 1-2 on 2486 and the displayed axe on 17,868.
E295 reaches X3266.75 on 1413, a quarter pixel short of the earlier
castle trigger. The timer must write by 1816 for the preceding 2465
playable 1-2 split under the observed ending.

A terminal descent at Y153–155 on 1278 samples Y165–167 on 1281,
Y169–171 on 1282 and Y173–175 on 1283 before landing at Y176 on
1284. This looks like a chance to move the usual three foot corrections
one update earlier. E090's exact `combined-force-j1232h1-r0` native
archive has X3149.0625/Y153 and raw/cache 40 on 1278, then a westward
foot correction to X3155.5625 on 1281 and a side correction to
X3154.5625 on 1282. The E291 exact contact screen did not sample
Y153–155. E298 checks independent right-facing Y154 and Y155 starts.

## Exact controller preparations

- **Y154:** Start from the retained E293 `direct-grab-01.fm2` through
  1230 at X3029.0625/Y2, raw/cache 40, facing and moving right, with
  raw vertical speed −3, vertical force 128 and position fraction 192.
  Release A on 1231, shortening the fresh Right+B+A hold at 1215 from
  17 to 16 updates. Keep Right+B through 1278. The dry running-jump
  calculation predicts X3149.0625/Y154, raw/cache 40, raw vertical
  speed +4, vertical force zero and vertical position fraction 32.
- **Y155:** Start from the retained E258 `leading-contact.fm2` through
  1219 at X3001.5625/Y48, grounded at raw/cache 40, facing and moving
  right. Keep Right+B through 1278 and add A only on 1221–1228. This
  removes the original 1220 takeoff and restores Right+B over the late
  Left inputs. The expected 1278 terminal pose is X3149.0625/Y155,
  raw/cache 40, raw vertical speed +4, vertical force zero and vertical
  position fraction 48.

Capture each edited preparation in native V2 with unchanged and restored
controls. Check the old root RAM against the original-start FCEUX traces.
The two changed movies run to 1278, for at most 2,770 emulated updates.
Continue only when the intended terminal pose is measured. Preserve the
original-start controller history, every command row and controller 2.

## Bounded foot and shaft comparison

From each qualifying movie branch after 1276. Use constant Right+B or
Left+B on 1277–1281. On each of 1282–1284 choose Right+B, Left+B or B
without a direction independently. This is 54 explicit histories per
height and at most 108 overall. Apply Left+A on 1285, neutral on 1286,
Right on 1287 and neutral on 1288–1293. Include the unchanged base movie
and its automatic restored comparison. The total ceiling is 4,456
native updates. Log every update from 1276 through 1293. The exact Y154
Left+B route followed by Right+B, Left+B and Right+B should avoid the
first foot probe at X3155.9375 and take two deep corrections; the Y155
Right+B control through 1284 should reach the first deep foot probe.

The source bound grants raw +40 travel before the first foot, two raw
units of acceleration after a stop, a full one-pixel eastward correction
when moving left, and up to one positive raw unit from velocity carry
against a masked Right. The right foot reaches base X3168 at integer
player X3156. A first-foot overlap on 1281 can only move west and
leaves X at most 3155.5625. Delaying the first hit to 1282 permits
X3158.375 after the best second correction on 1283, but the grounded
side probe then moves west and limits X to 3157.5 on 1284. See
`DoFootCheck`, `DoPlayerSideCheck`, `HandleClimbing`, `ImposeFriction`
and `ImpedePlayerMove` in `prg.asm` at 11180, 11235, 11371, 5091
and 11547. At Y168–176 the side probe blocks Right from integer X3155.
Before the first rising shaft-height update, a pose west of that side
can enter at X3157.4375 or less at full running speed; from within it
the more favorable carry still leaves X at most 3157.5625. The shaft
needs X3158. Compare recorded first feet, each ejection, grounded X and
cache, and the fresh jump against this bound. The calculation is scoped
to the observed terminal fall and ordinary pole-base collision layout.

Pin both named diagnostic movies from power-on in the reference FCEUX
setup and compare all shared RAM observations. Up to two observed
engine-5 contacts through 1289, if any, earn native timing through 2520
and a pinned replay of the strongest timing candidate. Measure the
castle task, timer write and the correct next playable section. An
earlier playable split earns an independently timed complete replay
against the E001 finish. Keep raw traces in ignored `local/experiments/E298/`.
