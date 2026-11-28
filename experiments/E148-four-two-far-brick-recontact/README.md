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
