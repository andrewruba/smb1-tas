# E506 · Check the late star and enemy slots on the faster 4-2 source

R000 is the timing reference. E500 and E503 bring two new
plant-free cap lines to the 4-2 source mouth on 7151. They
select 66/8 too soon. E054 identifies full occupation of
all six slots as a conditional way to avoid dispatching the
enemy-data record. The late X1296 star can occupy slot five.
E054 considered older, slower routes. The faster attached
vine changes the actual ordinary slot order before the
second Buzzy window. Measure whether the new cadence leaves
a slot for that actor and enough live ordinary objects at
the source. A row-$0E record can load through slot five when
it is empty, even with all five ordinary slots filled.

## Bounds

1. Authenticate the E500 and E503 pinned source movies and
   their native tall-jump batches. Read verified `GameEngine`,
   `EnemiesAndLoopsCore`, `ProcessEnemyData`, `ParseRow0e`,
   `OffscreenBoundsCheck`, `VineObjectHandler`, and `SetupPowerUp`.
   Decode the X1408 Buzzy record and X1520 destination anchor
   from the stock level stream. Derive its admitted camera
   window and the first-plant erase threshold independently.
2. Check every ordinary slot and live enemy record in the two
   original-start movies and the 57 archived changed histories.
   Compare samples in the Buzzy window, between that window and
   source, and on source-camera crossing. Some E503 native
   windows omit the Buzzy interval. Count those as missing.
   Compare the loaded star at X1296/Y144 and actual rising head
   sample with the pace needed for the intended 7160 mouth.
   Track occurrence of both the special power-up and five
   ordinary actors. Allow at most 10,000 selected saved rows.
3. Independently replay one added Down pulse at the first
   measured possible E500 mouth on 7151, through 7239 with
   original-start FCEUX. Verify all overlapping unedited data,
   actual occupied slots at the latch, destination through
   descent, and the room that loads. Permit one conditional
   follow-up input tape only if the first leaves a new plausible
   five-actor, star, or continuously held parser state. Preserve
   controller 2, commands and opposing directions.
4. A new 47/0 source by 7160 earns World 8 by 7710, 8-1 by
   7912 and the calibrated displayed axe. Keep bulk traces
   under ignored `local/experiments/E506/`.

## Results

The byte-verified level records place the extra Buzzy at X1408
and the destination change at X1520. The Buzzy can allocate
from camera X1105 through X1153. The old X1160 plant can first
erase on camera X1177, 24 pixels beyond that allocation window.

Both pinned lines fill all five ordinary slots throughout the
Buzzy window. The first plant then erases and the game skips
the extra Buzzy. Of 57 changed native histories, all 25 wide
histories and one fast history have samples in the Buzzy window.
None of those 26 shows a vacancy there. No sampled level history
has a fifth ordinary actor at the source rewrite. None has a
rising head probe on the late star or a star in slot five. The
star by itself would still leave a vacant ordinary slot. This
comparison does not close unrelated ways to change that earlier
actor inventory.

The one-row Down edit latches on **7151** at X1348.8125 with
camera X1225 and destination 66/8. All 49 descent observations
retain 66/8 and have at least one empty slot. The bonus room
appears on **7225**, seven updates earlier than the archived
E320 wrong-room comparison. The initial four new samples
match the unchanged movie byte for byte. The replay establishes
an earlier unusable entrance, with no intended 47/0 or World 8
timing gain. The changed FM2 is reproduced by the script under
ignored `local/experiments/E506/`.

[Compact evidence](evidence.json)

```sh
set -o pipefail
python3 -B experiments/E506-four-two-late-parser-inventory/inventory.py \
  | diff -u experiments/E506-four-two-late-parser-inventory/evidence.json -
```
