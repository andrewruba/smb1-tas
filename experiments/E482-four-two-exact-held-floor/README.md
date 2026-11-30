# E482 · Compare all grounded preparations for the faster 4-2 jump

R000 is the full-run reference. E480 gains 36/16 pixels over
E461 at the bridge and far shore, at camera gap 131. The
new 6941 A tap uses a Left row on 6940 to keep improved
airborne acceleration after takeoff. E461 varies up to two
rows around the 6938 camera release with its A tap fixed.
E480 fixes the 6938 state. Combine all normal grounded
input effects with the faster jump.

## Bounds

1. Authenticate the pinned E480 power-on samples from the
   first Y112 floor on 6934 through 6954 and the far shore.
   Check the stock block buffer and the horizontal recurrence
   across the 20 common observed updates. Mario starts at
   X807.375 with camera X681 and timer 5. Between that point
   and the 6941 jump, the inspected floor and clearance
   must support each ordinary non-jump step. Track camera
   motion at timer expiry using the stock full integer
   movement for this relative X.
2. Compare all 32 direction/B masks without A on each of
   6935–6940. Deduplicate exact horizon states while saving
   one controller prefix. Measure the largest held X on
   6938 separately. For 6941 use the one-update running
   A tap and Right+B thereafter, with ordinary dry
   horizontal movement through 6954. Require cached
   running speed at least 25 before A; score farther X at
   raw 40 with at least the starting camera separation.
   The post-jump calculation omits any terrain correction,
   so check the selected routes in actual local gameplay.
   Limit the calculation to 2,000,000 modeled advances.
3. Replay at most six predicted leads with their real
   controller prefixes, plus restoration of the E480
   movie through 7055. Compare actual X, raw speed and
   camera at the bridge, lift and first live dry shore.
   Allow up to 8,000 native moves and one pinned
   original-start movie for a meaningful gain. A paced
   gap-132 result earns the actual intended 47/0 source
   by 7160, World 8 by 7710, playable 8-1 by 7912 and
   calibrated displayed-axe checks. Preserve both ports,
   opposing directions and FM2 commands. Keep bulk
   observations in ignored local/experiments/E482.

## Results

The horizontal recurrence matches all 20 pinned updates.
The six grounded layers end with 6,445 exact input states
after 6940, including 156 with the required running cache.
Across 80,744 grounded and post-launch comparisons, the
last held X reaches at most **812.75** on 6938, with camera
X681. The next whole camera pixel still needs **4/16**.

The best projected raw-40 X on 6954 is **847.5625**, with
gap 131 and force 172, matching the pinned E480 state.
Every route tying both the best X and camera gap has that
same terminal force. No modeled lead qualified for
additional native or FCEUX replay. This bound covers
the exact 6934 floor, grounded preparation through 6940
and the fixed 6941 running jump.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
set -o pipefail
experiment=experiments/E482-four-two-exact-held-floor
python3 -B "$experiment/ground.py" | diff -u "$experiment/evidence.json" -
```
