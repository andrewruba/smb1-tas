# E508 · Compare the gap-123 lift's side contact with its top landing

R000 is the timing benchmark. E500's plant-free gap-123 movie is
X1108.875 at raw 40 on frame 7055. The measured lift landing on
6997–6998 preserves the capped X line and later vine setup.
E466 tests a gap-132 jump that skips the lift, while E495 and E503
retime the lift jump and vine without changing horizontal inputs.
Test whether a nearby change between a side collision and a top
landing can add eastward displacement or a camera pixel on E500.

## Bounds

1. Authenticate E500's `second-strip-gap123.fm2` and its pinned
   FCEUX trace. Start on 6972 at X901.375/Y176, raw 40 and camera
   778. Read the verified `RunLargePlatform`, `PlatformSideCollisions`,
   `MoveLargeLiftPlat`, `PositionPlayerOnVPlat`, `ImpedePlayerMove`
   and `ScrollHandler`. Distinguish the vertical X940 lift (`$27`)
   from the horizontal platforms that write `Platform_X_Scroll`.
   Record ordinary X movement, the lift's fixed X and moving Y,
   actual support, timer, signed movement and slot allocation.
2. Preserve the 6973 A17 launch and every later A row except a
   single release on 6977–6985. Test all nine dates through 7059
   against the restored original. Select at most two distinct
   approaches that pass closest to the lift's west edge, including
   a real first side collision if observed. Around the selected
   contact or closest passage, try Left+B, Left+Right+B or B only
   for one, two, or three updates, starting within two updates
   of that date. Preserve the underlying A bit and use the same
   inherited vine inputs. Test at most 90 new direction schedules
   through 7059 and at most 25,000 native advances in both stages.
3. Compute an optimistic recovery for any ordinary first reset
   while entering or passing the lift on 6981–6999. Give the full
   rightward cap and a free one-pixel correction on the first
   reset. Thereafter allow maximal doubled friction, unlimited
   subsequent single-pixel terrain resets, no camera growth, and
   maximum fraction on resets. A retained lead requires 7055
   X at least 1108.875 with gap at least 124 or actual extra X and
   a live, grounded, plant-free shore. Pin one distinct contact
   or qualifying lead in original-start FCEUX. Source 47/0 and
   earlier playable 8-1 require separate downstream measurement.

Keep ordinary FM2 commands and both controllers intact. Bulk
output stays under ignored `local/experiments/E508/`.

## Results

Releases on 6977–6980 change the lift landing into a real
west-side collision on **6983**. The [gap-129 diagnostic movie](candidates/lift-side-gap129.fm2)
uses the earliest release and applies Left+Right+B on 6984–6985
while preserving the inherited A bit. Its original-start FCEUX
trace matches all 50 sampled native states. At the 6983
`ImpedePlayerMove` instruction, the object index is the X940
lift's slot 3, and the incoming raw speed is 40 with a left-edge
collision. The lift pushes Mario west from the pre-collision
X928.875 to X927.875 and sets the 16-update side timer.

Releases on 6981 and 6982 preserve full cap, the vine and gap
123. The moving lift never supplies a horizontal carry. All 915
observed top supports conserve the ordinary horizontal step, and
`Platform_X_Scroll` stays zero. The 90 short direction schedules
produce 45 first side stops. Their widest result reaches gap
129 on 7055 at **X1017.375/raw 32**, 91.5 pixels behind E500.
The fastest trials tie E500 at X1108.875 and still have gap 123.

Even with a free eastward pixel at the first reset, favorable
fractional force, repeated corrections and no camera growth, the
best projected X on 7055 is **1083.75**, 25.125 pixels behind
the full-speed route. This comparison covers the observed lift
side and top mechanics. No lift input tested banks a camera
pixel while keeping source-relevant pace. The two native batches
use 22,905 NES advances. No earlier 4-2 split was established.

```sh
experiment=experiments/E508-four-two-gap123-lift-side
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/lift-side-gap129.fm2" \
  --out local/experiments/E508/fceux-lift-side --start 6972 --end 7059
set -o pipefail
python3 -B "$experiment/lift.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
