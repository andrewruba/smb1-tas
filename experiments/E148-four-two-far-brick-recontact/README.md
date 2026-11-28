# E148 · Return to the east face of the last 4-2 brick

R000 finishes at 17,868 displayed frames. E122 latches the
correct 4-2 source pipe on 7161. An actual source latch by
7160 with destination 47/0 is the earlier gate to test.

E136 crosses the last X1280–1311 strip at full speed, but
it advances the camera beyond 1216 before reaching the
source lip. Its tall-pipe departures include full-speed strip
support at X1308/Y112 on 7120. A two-stage brake can change
the strip departure and allow an earlier return into its
east face while below the top. The predicted example from
a slower 7127 foothold returns at about 7137 and preserves
47/0, but even the relaxed horizontal projection misses
the source pipe. An earlier and deeper side correction is
the new target.

Use the six recorded `hold29` tall-pipe prefixes from E136,
covering both facings and the zero-, four-, and twelve-update
coasts. Reuse each through 7108 from its exact original-start
near-pipe parent. Test an initial Left+B interval of two,
four or six updates starting on 7110–7117, plus the
continuous-running alternative. Then use Right+B until a
final sustained Left+B begins on 7119–7126. Exclude an
initial brake that runs past the final brake's start, and
merge identical movies within each facing. Use at most 600
changed schedules per facing and two native controls.

Run through 7139. Use `ScrollHandler` and `ImpedePlayerMove`
to distinguish a true rightward side correction. Require
Y120–143, the left-side collision bit, timer 16, zero raw
speed, a leftward moving direction, and the actual 47/0
destination. Score the correction by its frame and the
optimistic rightward position on 7160 with +2 raw units per
update up to 40. A real pose reaching the X1348 gate under
that allowance earns a separate jump, camera and Down test.
Keep exact controller commands and controller 2 unchanged.

```sh
for face in left right; do
  python3 experiments/E148-four-two-far-brick-recontact/recontact.py "$face"
done
```

Bulk results stay under ignored `local/experiments/E148/`.

## Results and replay

Both facings completed 549 changed schedules and one
native control each. All 1,098 changed schedules reached
the upper support. None returned against the east face
while holding destination 47/0. The full trace contains
4,686 samples at Y120–143 and X1300–1375 with 47/0.
Mario was still moving right in every one. Another 198
side corrections occurred farther east at Y140 after the
camera loaded destination 66/8.

The [closest surviving movie](candidates/closest-return.fm2)
is the left-facing twelve-update coast, with Left+B from
7113 onward. It leaves support after 7125 at X1310.5625
and raw 18. On 7130 it reaches X1314.5625/Y120 with raw
10 and camera 1202. Speed becomes negative on 7137 at
X1315.875/Y148, below the tested contact band. No pose
earned a source-pipe continuation.

Original-start playback in pinned FCEUX 2.8.0 matches all
24 full game RAM samples from 7116 through 7139. The
[compact evidence](evidence.json) pins both batches and
that replay.

```sh
cp experiments/E148-four-two-far-brick-recontact/candidates/closest-return.fm2 local/experiments/E148/near.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E148/near.fm2 \
  --out local/experiments/E148/fceux-near-repeat --start 7116 --end 7139
```

## Limit of one return from this approach

On the first sample at X1309 or farther, all 1,098 changed
histories already have camera at least 1197. The camera never
moves west here. The left side probe at X+2 can touch the last
brick through X1309.9375. Even granting the one-pixel kick,
the last correction starts recovery at most at X1310.9375
with zero speed.

The timer gives 15 subsequent movement updates before normal
scrolling resumes. Granting two raw units of acceleration on
every update gives 15 pixels, for a maximum hold position of
X1325.9375. That is at most 128 integer camera pixels of
separation. Normal scroll takes every rightward integer step
at separation 112 or more. With camera at most 1216, this
puts integer X at most 1344, four short of the source mouth.
The bound applies after a stop at this face from the measured
approach. An earlier camera hold or another position change
farther east would be a separate setup.
