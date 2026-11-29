# E331 · Coast after braking on the 1-1 flag approach

## Starting state and hypothesis

Use the stock original-start [R000 NTSC warps movie](../../movies/reference/happylee-smb-warps-1715M.fm2), SHA-256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Use its exact command and controller rows through frame 1048. For the
later setup, recover the 64 original-start [E295](../E295-one-one-y150-coast-phases/README.md)
phase movies from the archived schedules, with zero to 36 coasting
updates on the two E293 parents. Check each movie and full RAM
against the E295 receipts and check both phase trace hashes against its
compact evidence. At 1272 each root has right-facing and rightward
airborne Mario at X3134.0625/Y126, raw/cache 40, with a measured
horizontal force in `0, 4, …, 252`. Use the stock Japan/USA PRG0 ROM
and native V2 harness from [toolchain.json](../../toolchain.json).

E295 used Right+B and Left+B on 1273–1278. When Mario is airborne,
`JumpSwimSub` skips horizontal friction on a direction-free update.
After a brake, B alone can therefore retain the reduced speed and
acceleration remainder through later approach updates. The changed
position and remainder can change the foot landing and the fraction
retained when the pole snaps X to 3161. E258 searched four direction
masks with right-facing Mario at Y149 and retained raw/cache 40. E257
searched the four masks at Y150 with left-facing Mario and also retained
raw/cache 40. Both starting states differ from this arm.
[Movement reference](../../docs/ACCELERATION.md) ·
[E258](../E258-one-one-right-facing-stairs/README.md) ·
[E257](../E257-one-one-subpixel-flag-approach/README.md)

On the E295 force-zero root, use Left+B on 1273 and B alone on
1274–1278. The horizontal calculation gives X3148.6875, raw/cache
39 and force 28 on 1278. Its horizontal endpoint is absent from the
2,166 distinct endpoints of the prior E295 Right/Left approach.
The unchanged fall predicts Y150. This witness is an approach
check, with flag contact and timing still to be tested.

## Bounds and decision gates

1. Reuse the checked E295 phase preparations and the E127/E167
   movement and terrain model. For each of the 64 seeds, compare
   Right+B, Left+B and B independently on 1273–1278 with A released.
   The new contact candidates come from the 42,560 histories with
   at least one B-only row. The full three-mask tree uses at most
   69,888 model advances. Right+Left+B has the same horizontal
   arithmetic as Right+B while these roots remain airborne,
   right-facing and unobstructed. Check those conditions on every
   modeled approach. Keep all distinct exact poses, including reduced
   cached speeds, and exclude overlaps with the E295 Right/Left
   endpoints and the E293/E248 comparison archives. Check the
   explicit force-zero witness in the native V2 harness through 1278
   with a same-movie repeat and at most 1,400 native advances.
2. Use the checked E127/E167 contact calculation through 1289,
   including its permissive vertical cut and full supported modeled
   contact masks. Preserve simultaneous directions in all contact
   schedules and exported movies. Allow at most 36 million contact
   advances and one million live poses. If a limit is reached, report
   the completed layers and unsearched horizon. Retain up to three
   distinct contact classes. Give priority to an estimated timer write
   by 1816, a changed direct-contact height or a grab before 1288,
   then to the strongest rightward projection toward the castle probe.
3. Play the selected contact movies and stock repeat from the common
   R000 prefix through 1048 to frame 2520 in the native V2 harness,
   with a ceiling of 9,880 advances. Compare RAM at the approach and
   flag, record X/collision on 1413 and 1414, and measure castle
   task 2, the timer write and first playable 1-2. Independently
   replay the strongest retained movie from power-on up to 2520 in
   pinned FCEUX 2.8.0, NTSC and original PPU, after coordinating the
   replay lane. Keep both controller ports and movie commands intact.

R000 and the verified E235, E258 and E295 leaders start playable 1-2
on **2486**. For the ordinary ending, castle task 2 must start by
**1413** at clock 370 or by **1414** at clock 369 to write the six-tick
timer by **1816**. The verified rightward Y164 grab on 1288 has
X3266.75 on 1413 and needs X3267, a quarter-pixel gap. Under the
same rightward walk, that requires at least X3161.6875 when snapped
onto the pole. The measured section goal is playable **1-2 on 2465
or earlier**. A qualifying split triggers a retimed R000 suffix and
original-start FCEUX verification of the calibrated displayed-axe
finish against **17,868** before reporting any full-run saving.
[E054 ending clock](../E054-route-prerequisite-audit/ending-clock/README.md) ·
[Timing convention](../../docs/TIMING.md)

## Verified result

The native V2 witness uses 1,296 advances and matches all seven
approach poses through frame 1278. Left+B followed by five B-only
updates reaches X3148.6875/Y150 with raw/cache 39 and force 28.

All 42,560 coast-containing histories produce 3,231 distinct approach
poses. Comparing those with the E295 Right/Left endpoints and earlier
archives leaves 1,272 new contact roots. The contact model completes
all 4,784,674 advances through 1289, peaking at 56,916 live poses in
one layer. It gives 13 direct contact classes, all at Y164. The sole
rightward class has the strongest castle projection.

For that class the [selected original-start movie](candidates/right-facing-y150-contact.fm2)
uses the E295 force-zero setup, Left+B on 1273–1275, Right+B on
1276–1277 and B alone on 1278. It reaches X3148.4375/Y150 with
raw/cache 39, then grabs the pole at X3161.4375/Y164 on 1288 and
retains rightward motion. Native timing uses 6,936 advances. The
original-start FCEUX replay through 2520 matches all 26 native
full-RAM samples. Mario reaches X3266.75 on 1413, a quarter pixel
short of the castle probe. Castle task 2 starts on 1414, the timer
writes on 1817, and playable 1-2 starts on **2486**, tying E295
and R000. The defined coast arm supplies another verified approach
to the same boundary with zero frames saved to playable 1-2.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Bulk native output and FCEUX traces live under `local/experiments/E331/`.

```sh
for stage in check witness model timing; do
  python3 -B experiments/E331-one-one-coast-flag-approach/coast.py "$stage"
done
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E331-one-one-coast-flag-approach/coast.py pin
python3 -B experiments/E331-one-one-coast-flag-approach/coast.py report \
  | diff -u experiments/E331-one-one-coast-flag-approach/evidence.json -
```
