# E458 · Tune the first 4-2 stacked-brick contact

The parent record is R000. E311 takes the source pipe on 7161,
World 8 on 7711 and starts playable 8-1 on 7933. The earlier
boundary requires the intended 47/0 source by 7160, World 8 by
7710, playable 8-1 by 7912 and an earlier calibrated displayed axe.

E179's 6898 running jump has six eastward foot corrections by
6920, reaching X797.8125 with camera X680. The X798 side probe
misses by 3/16. E329's generous bound leaves the direct X680
handoff at least 1/8 short. One update later, the 6899 running
jump has time to prepare a faster first foot while keeping X681.
E220 and E337 vary the recovery from E218's fixed openings. Their
best held pose is X812.6875 with camera X681 on 6938. That is 5/16
short of a 132-pixel hold.

## Bounds

Use the original-start E179 west-camera movie after 6909 and the
64 E218 west-camera coast movies after 6908. Authenticate the
stock NES ROM, toolchain, terrain and full-RAM controls. Preserve
the 6898 and 6899 jumps and the 11-update A holds. Independently
vary effective horizontal and B input through the first foot
(6914 and 6915 respectively). Keep all FM2 command bytes,
controller 2 and simultaneous direction inputs.

Use the source order for dry friction, scroll and the three
background collision probes. No earlier head, ground or side
contact is in scope. Keep the E179 contact at camera X680 and
the 6899 contact at camera X681. A minimum pre-correction
fraction of X792.8125 for E179 and X793.75 for the 6899 jump
keeps the search close to the observed position margin. Compare
the six eastward contact updates with exact dry motion and all
horizontal/B choices. For the later contacts, reuse the E337
recovery through 6938, ignoring duplicate contact states from
E218. Compare stronger and tied held positions independently
of the model's optimistic pace to 6982.

Allow at most 6,000,000 exact checks and 180,000 states per
layer. Replay up to four novel leaders and one matched
unchanged comparison in pinned FCEUX from power-on through
6982. First compare the unchanged control to its archive.
Retain a tape only for a measurable gain at the hold or at
the bridge with equal or better camera separation. The real
bridge gate is X911.625 at raw 40 and 132 integer camera pixels.
A pass earns the source and World 8 timing replay. Keep bulk
receipts under ignored `local/experiments/E458/`.

## Results

The two openings reproduce 453 archived control updates and
complete 724,680 gameplay movement and probe checks. The X680
arm produces 13 new first-foot states. After the six inward
feet on 6920 it ties E179 at X797.8125. Testing all 4,008 next
inputs across its 501 retained states reaches at most X797.9375
before the Y66 side probe on 6921. No left probe reaches the
brick and no east correction occurs.

The X681 arm produces 318 new first-foot states. The selected
opening reaches X792.9375/Y54 with force 244 on 6915. It gains
1/16 pixel by the last deep foot on 6921 and keeps that lead
through both side corrections and the lower-brick landing.
The [selected running movie](candidates/refined-stacked-strip.fm2)
retains **1/16 pixel** on the last held update and through the
frame-6982 bridge. Horizontal force matches the E220 control
from the 6923 contact through the tracked downstream samples.

| Checkpoint | E220 control X | E458 selected X | Shared camera | Shared raw speed |
| --- | ---: | ---: | ---: | ---: |
| Last deep foot, 6921 | 798.8125 | 798.875 | 681 | 0 |
| Lower-brick support, 6934 | 807.3125 | 807.375 | 681 | 18 |
| Last held update, 6938 | 812.6875 | 812.75 | 681 | 24 |
| Bridge, 6982 | 914.3125 | 914.375 | 783 | 40 |

Pinned FCEUX 2.8.0 replays the control and two leaders from
power-on. The control matches 62 archived full-RAM samples and
each new movie matches all 30 modeled movement updates.
The second leader ties the held X at raw 23, reaching
X913.6875 on 6982. The improved hold is **1/4 pixel short** of
the next camera pixel. The selected bridge has running pace
and 131 integer camera pixels. No source or World 8 timing
replay qualifies under these bounds.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E458-four-two-stacked-strip-contact-phase
out=local/experiments/E458
mkdir -p "$out"
python3 -B "$experiment/contact.py" model > "$out/model.json"
python3 -B "$experiment/contact.py" export
observer=experiments/E105-eight-four-nearer-fish/verify.py
control=experiments/E220-four-two-upper-side-timer/candidates/refined-first-strip-hold.fm2
export QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy
python3 -B "$observer" --movie "$control" --out "$out/pin-control" --start 6921 --end 6982
for leader in leader-1 leader-2; do
  python3 -B "$observer" --movie "$out/$leader.fm2" --out "$out/pin-$leader" --start 6908 --end 6982
done
python3 -B "$experiment/contact.py" report | diff -u "$experiment/evidence.json" -
```
