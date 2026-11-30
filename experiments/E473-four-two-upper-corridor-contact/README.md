# E473 · Reach the second 4-2 strip from the earlier upper corridor

R000 remains the full-run reference. E470 closes the fixed
6943 dry lower-floor hold at X745 with a 131.75-pixel maximum.
E431 reaches Y112 support on the X864 row on 6939 from the
lower Y176 starting floor. An earlier Y112 support on the
first stacked row offers a different approach before the
X864 contact. E130's descent archive supplies actual 6912
supports at X788.0625 (facing right) and X788.0 (facing left),
both at raw 40 and camera X676. The cap line first reaches
the second strip's X852 right-foot threshold on 6938.

Test whether a fresh short running jump from that upper
corridor can land at Y112 one frame earlier than E431, or
change the first descending contact enough to open the
camera hold. Measure any early support independently of
the time and turning room needed for a later correction.

## Bounds

1. Authenticate the E130 descent and early-descent archives and
   exact controller movies at 6912. Verify the loaded E423
   X800 to X896 terrain and compare each native restored trace
   against its existing observations. Try fresh Right+B+A on
   6913–6929 while A is released on the preceding row, with
   continuous A lengths 1–8, 10 or 12. Use Right+B otherwise
   through 6982. Preserve both controller fields outside the
   edits, both opposing direction pairs and the FM2 commands.
   Allow at most 340 changed tapes and 40,000 NES advances.
   Separate the earliest live Y112 support at X852 or farther
   right on the second strip, first deep or side reset there,
   exact camera, timer, held X and running bridge.
2. From a new 6938 support or a new X745 low-foot state, look
   for a bounded improvement before discarding the route.
   For an early support, compare one, two, or three Left+B
   updates starting 6936–6938, then B alone or Right+B
   through 6943 before the inherited suffix. For an actual
   eligible low foot, try Left+B on the first or second
   following update, coast with B and restart Right+B after
   four through six updates. Keep no more than two such roots,
   24 changed tapes and 17,700 NES advances through 6982.
   Require a new deepest held X or a measured earlier live
   support to retain a diagnostic. Pin at most one useful new
   history from original start in FCEUX along with its native
   observations. A bridge at X911.625/raw 40 and gap 132
   earns the intended 47/0 source on 7160, World 8 on 7710,
   playable 8-1 on 7912 and calibrated displayed-axe check.

Keep bulk output under ignored `local/experiments/E473/`.

### Earliest west departure from the measured support

At the new 6938 cap-speed support, grant a first-step ground
clamp to raw 24, then a decrease of two raw units per
update and a free skid to zero as soon as the cache reaches
10. Grant full left acceleration by two thereafter. Use this
favorable bound to compare the earliest possible west run-off
from the measured support with E431's falling-height minimum
and E383's last useful reset date. The bound applies to an
ordinary run-off from this one recorded grounded support.

## Results

Both archive roots replay correctly. The 340 changed tapes
take 37,904 NES advances with restored controls. Of these,
234 reach the upper surface of the second strip. The 88
first-reset tapes all stop at camera X741. The best last-held
gap in that group is 121.4375 pixels, well short of the
132-pixel camera requirement.

The [retained FM2](candidates/early-second-support.fm2) uses
the right-facing X788.0625 root. It adds a fresh one-update
Right+B+A on **6918**, then runs right at cap. Mario reaches
his first second-strip support on **6938 at X853.0625/Y112**
with raw 40, force 108, camera X741 and timer zero. E431's
lower-floor control first supports on 6939. The new support
is already at the cap-position limit from this X800 root.
The next frame earlier would reach only X850.5625, below
the X852 right-foot threshold. From the left-facing root,
the same schedule reaches X853 at the same support date.

The unbraked tape reaches **X963.0625/Y132 at raw 40** by
6982 and keeps the ordinary **112-pixel camera gap**. The
18 changes around the landing complete in 8,312 advances.
All keep the second-strip top support and none adds a
horizontal reset.

From the new right-facing support, even the favorable
first clamp to raw 24 and seven maximum brakes leave Mario
at X861.5625 when the free skid is granted. The fastest
leftward restart still needs twelve updates to cross
X851.9375. This puts the first possible west departure on
**6958** and the first deep probe on **6963** or later,
past the 6960 raw-40 recovery deadline. The earlier support
alone does not leave enough turning room to build the
required hold by running back off the west edge.

Pinned FCEUX 2.8.0 verifies all 71 overlapping native RAM
samples from power-on. Two Qt starts timed out without
samples and the native display mode had no screen. The
same tape completes under headless Qt with Fusion styling.
No X745 low-foot state, 132-pixel bridge or earlier source
entry is verified by this comparison.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E473-four-two-upper-corridor-contact
export QT_QPA_PLATFORM=offscreen QT_STYLE_OVERRIDE=Fusion
export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy
python3 -B "$experiment/corridor.py" opening
python3 -B "$experiment/corridor.py" followup
python3 -B "$experiment/corridor.py" pin
python3 -B "$experiment/corridor.py" report | diff -u "$experiment/evidence.json" -
```
