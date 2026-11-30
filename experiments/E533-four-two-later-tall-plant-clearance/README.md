# E533 · Prepare a later jump past the tall 4-2 Piranha

R000 is the full-run timing reference. E523 uses the fast
gap-131 approach and finds a real last-brick contact. Its
ordered source screen ends at X1347.9375 at camera X1216.
E485's original-start movie stands on the tall pipe on 7110
at X1237.5625/Y64 and raw 40. Its successful short rehop
launches on 7113. E478's nearby launch on 7114 hits the
Piranha on 7115. The later launch would put the ceiling and
source contacts in a new phase. Test actual horizontal
preparation on the existing tall-pipe support.

## Starting state and bounds

Authenticate E485's `direct-near-to-tall.fm2`, its pinned
FCEUX trace, and the `rehop` archive. Confirm the live X1256
plant and true Y64 support. Holds of A12 already hit the solid
ceiling in the archived comparison. The untested change is
the **later launch with an upstream position lag**, not another
long hold on an unchanged trajectory. A short Left+Right+B
walking-cap step can delay horizontal overlap. A following
Right+B can recover cached speed 25 before the jump and
preserve the running-class vertical impulse.

1. Start on the actual 7110 support. Before a fresh A on
   7114 or 7115, check each sequence of Right+B, Left+B,
   Left+Right+B and B-only during the three or four intervening
   grounded updates. Keep A released during preparation. Use
   Right+B+A afterward through 7122 and sample the actual
   vertical profile, apparent plant overlap, collision, and
   first cap recovery. Keep zero and wrong-class opportunities
   separate. Allow at most 320 histories and 12,000 native
   advances, including the restored control.
2. From the six strongest distinct live later running launches,
   compare A1, A2, A3, A4, A6, A8, A10, A12, A16 or A24.
   Keep the measured preparation and use Right+B otherwise
   through 7160. Allow at most 60 tapes and 11,000 native
   advances. Score live cap, first ceiling or source contact,
   last safe shallow X, and integer camera separation. A new
   downward origin on 7146 at gap 131 and within two pixels
   of the source cap line earns the E450 ordered test, capped
   at nine million advances. Require any actual mouth to keep
   destination 47/0 through descent, World 8 by 7710, playable
   8-1 by 7912 and calibrated displayed axe.
3. Pin one useful new physical phase in original-start FCEUX.
   Preserve both controllers, opposing directions and commands.
   Keep all bulk output under ignored `local/experiments/E533/`.

## Results

The 320 preparation movies produce four live running-class
jumps on 7114 and 16 on 7115. The selected route uses
Left+Right+B on 7111–7112, Right+B on 7113, Left+B on 7114,
and **A8 on 7115**. The last left input prepares the facing
while retaining cached speed 25. It gains the running jump's
initial vertical impulse. On 7115, the player box's right edge
is one integer pixel west of the Piranha's left edge. On 7117
Mario is already above the plant box as the horizontal boxes
meet. This clears the same live plant two updates later than
the E485 jump.

The [retained movie](candidates/late-tall-plant-clearance.fm2)
reaches the ceiling at Y28 on 7122 and returns to raw 40 on
7123. Original-start FCEUX matches all 51 native samples.
It reaches the source top on 7151 and reaches **X1347.625**
at Y128, raw 40, camera X1216 and destination 47/0 on 7157.
That is one sixteenth east of E523's best native safe position,
at a later date. The retained camera gap remains 131, and the
source still needs another 6/16 pixel to reach the mouth.

The 60 follow-ups produce 48 ceiling contacts and 23 first
source resets. Some first resets now occur on 7152, but only
near X1333.125. None of the measured 7146 origins is within
two pixels of the original cap line, so none qualifies for
the ordered comparison. The two batches use 21,184 advances.
No earlier intended source latch or playable 8-1 is verified.

```sh
experiment=experiments/E533-four-two-later-tall-plant-clearance
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/late-tall-plant-clearance.fm2" \
  --out local/experiments/E533/fceux-late-tall --start 7110 --end 7160
set -o pipefail
python3 -B "$experiment/plant.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
