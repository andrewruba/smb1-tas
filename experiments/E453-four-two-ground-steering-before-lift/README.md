# E453 · Refine the grounded acceleration before the 4-2 lift jump

R000 is the full-run reference. Start immediately after E130's
final second-strip hold on 6963. Mario is on the floor at
X876.75/Y176, raw 24, force 140 and camera X745. The retained E441
fast shore uses Left+B on 6969, fresh A on 6970 held for six
updates, and the later lift sequence. It reaches X917.75 at raw
40 and camera separation 131 on 6982, lands on the lift and reaches
the live far shore on 7019. E452's earlier jump reaches farther on
6982 and falls before the shore. Keep the E441 jump and lift inputs
fixed and vary only how Mario sets up the launch from the floor.

`X_Physics` selects friction using the old facing before ground
control updates it. Right+B early in the window builds speed. By
using Left, Left+Right or a release while still moving right, the
next update can use doubled friction or wake up in a different
force phase. The fresh jump uses the pre-jump cached speed for its
vertical profile. Check the actual platform pickup and shore even
for leading horizontal predictions.

## Bounded comparison

1. Authenticate the E130 and E441 original-start FCEUX traces.
   Check the model against the measured E441 ground and bridge
   trajectory. Enumerate all eight horizontal and B combinations
   on each of 6964–6969, including simultaneous Left+Right. Keep A
   released before launch and preserve all later E441 inputs. Rank
   projected X in sixteenths on 6982, recording all reachable
   pre-launch motion states and the best phase in each jump-speed
   class. Bound the model to 600,000 evaluated movement updates.
2. Select up to 36 distinct leading launch states for native
   playback through 7056, prioritizing predicted X on 6982. Include
   representatives for the quick jump-speed classes and the leading
   variation with unchanged X when available. Verify the restored
   control and compare the actual 6982 position, lift support,
   first live shore and X/raw speed/camera on 7044 and 7056. Allow
   up to 11,000 native NES advances. Preserve the other controller,
   FM2 commands and all input dates outside 6964–6969.
3. Verify one useful new lead independently in original-start
   FCEUX. A measured separation of 132 with an on-pace live shore
   qualifies for a source continuation. Score an earlier frame
   rule only with the correct destination and comparable 8-1 and
   calibrated displayed axe times.

Keep unselected controller movies and exhaustive output under
ignored `local/experiments/E453/`.

## Results

The model checks every one of the 262,144 input schedules through
5,296 distinct six-update launch states, using 84,040 movement
updates. Five launch states tie X917.75 on 6982, including E441.
The four changed ties reach the same X, speed, facing and force
on 6969 with different running timers. They keep the same bridge
position, lift support on 6987–7009 and first live far-shore
support on 7019. Each reaches X1072.75/Y176 at raw 40 and camera
separation 131 on 7044. Omitting B on 6968 is the smallest change
among the ties.

The 36 changed controller schedules used 10,497 native NES
updates including the restored control. The control matches all
94 available original-start FCEUX RAM samples. All 684 changed
movement updates through 6982 match the projection. Of the 36
changed controllers, 35 reach the live shore, including all four
projected ties. The best strictly slower variation uses Left
alone on 6967 and trails the control by **4/16 pixel** both on
6982 and 7044. The highest modeled launch with speed below 28
that still reaches the shore is **12/16 pixel** behind on 7044.
The leading cached-speed-24 launch uses Left+Right on 6969 and
falls before the far shore. The best measured separation among
live shore outcomes stays at 131. No candidate qualified for a
new original-start pin or source continuation in this window.

```sh
experiment=experiments/E453-four-two-ground-steering-before-lift
python3 -B "$experiment/steer.py" --pin | diff -u "$experiment/evidence.json" -
```

[Comparison evidence](evidence.json) · [Result row](results.csv)
