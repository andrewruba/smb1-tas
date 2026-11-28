# E248 · Try the missing jump lengths from the early 1-1 stair

R000 reaches playable 1-2 on 2486 and finishes at the displayed
axe on 17,868. The E235 flag ending writes the timer on 1817, one
update after the conditional 1816 cutoff for playable 1-2 on 2465.
It needs another quarter pixel at the castle probe on 1413.
A sufficiently low direct grab may instead trigger the ending at
the flag base itself, as [E060](../E060-full-flagpole-donor/README.md)
verified on a slower controller route. The distinction is also
described in [MrWint's publication notes](https://tasvideos.org/Forum/Topics/19992?CurrentPage=4&Highlight=467171).

## Original-start prefix and input bounds

Use [E164's early stair movie](../E164-one-one-early-stair-descent/candidates/early-stair-floor.fm2)
through 1226. The pinned FCEUX state is X3019.0625/Y48, raw and
cached speed 40, facing and moving right, X force 72 and vertical
position remainder 96. Its inherited 1227 jump holds A one update.
E164's scout sampled second jumps with only one or three A updates
at spaced takeoffs. E167 and E235 covered local steering from the
selected E164 archives. Two-update A examples from E080 produce
different descents including Y146 and Y150 on 1278. The earlier
stair movie and these differing fall profiles have not been combined.

Replace the existing 1227 jump. Put a fresh A edge on 1227–1234
and hold it for two, four, five or six updates with Right+B.
Inherit all horizontal movement through the approach except for
one variant at 1275 or 1277. Compare no edit, Left on 1275, Left
on 1277 and Left+Right on 1277. This gives 128 native schedules
through 1278. Preserve the original movie commands and controller
2. Record the actual live small Mario state before the flag base.

Skip exact poses already covered at 1278 in E167, E208 and E235.
Use the E167 collision and automatic castle-walk model on the
new roots through 1289. Preserve exact motion states and use
its permissive ground and rising-height cut. From integer X3158
through X3161 the flag's base is under the right foot at Y162–167.
The descending foot path either snaps to Y160 or exits through
the deep-foot correction before the shaft test. That is why the
necessary cut tests a rising pose even though the shaft handler
itself can also attach during a high descent. At level-floor
Y176, apply E235's equivalent grounded state treatment. Group by
the measured 1278 height. Allow 24 million model transitions and
one million live states per group, up to 96 million transitions
total. Report any incomplete group.

Carry up to six distinct modeled contact leaders through the actual
castle, timer and playable 1-2 checks. Prioritize a new direct height
or earlier timer. If no modeled contact qualifies, replay the strongest
direct contact or one new measured descent with its inherited ending.
Check that diagnostic or each earlier timing candidate from power-on
in pinned FCEUX. Only a confirmed earlier playable start earns a
retimed full-run attempt. Keep large logs under `local/experiments/E248/`.

```sh
python3 -B experiments/E248-one-one-stair-jump-holds/stair.py check
python3 -B experiments/E248-one-one-stair-jump-holds/stair.py scout
python3 -B experiments/E248-one-one-stair-jump-holds/stair.py model
python3 -B experiments/E248-one-one-stair-jump-holds/stair.py replay
```

## Verified result

All 128 scout inputs and the restored parent completed. The
permissive reachability cut retains 60 distinct new 1278 roots.
All ten height groups finish, covering 1,713,238 modeled movements.
Only Y150 supplies direct contacts, with seven classes at Y164.
All retain leftward moving direction at the grab. Their best
timer projection is 1817.

The [selected history](candidates/late-stair-grab.fm2) jumps on
1228 with four A updates and adds Left on 1275. It reaches
X3148.8125/Y150 on 1278 and grabs at X3161.1875/Y164 on 1288.
Pinned FCEUX matches the 12 native approach samples and four
timing milestones from power-on. On 1413 it is X3265.5.
The actual castle task starts on 1414, the timer on 1817 and
playable 1-2 on 2486. The new descent gives a direct grab but
ties the original section start. The earlier E235 castle probe
still comes closest to the 1413 cutoff.

[Compact evidence](evidence.json)

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E248-one-one-stair-jump-holds/candidates/late-stair-grab.fm2 \
  --out local/experiments/E248/fceux-leading-001 --start 1278 --end 2520
python3 -B experiments/E248-one-one-stair-jump-holds/stair.py report \
  | diff -u experiments/E248-one-one-stair-jump-holds/evidence.json -
```
