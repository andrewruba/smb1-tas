# E577 · Launch to the 4-2 roof from the earliest Y96 stair

R000 is the timing reference. E400 verifies two real full-speed
Y96 footings at X692.0625 on 7520. The two approaching jumps
retain Y fractions 32 and 224. E400 only compares A1–3 for
its next jump, followed by a further short jump from Y64.
E568 varies A4–32 but begins its launches on 7524 or 7525.
Try a fresh longer A on 7521–7523 and check where the feet
actually first meet the main roof. Earlier or intermediate
feet can change the next vertical trajectory. A fresh dry
jump resets its old Y fraction, so the two parent footings
are also a check that this reset holds across the real stair.

## Bounds

1. Authenticate the two original-start E400 floor replays
   and their input movies. Require correct 7161 transition
   and intended room, the matched real Y96 support, raw and
   cached speed 40, released A and loaded stair and roof.
2. From each actual 7520 footing, hold Right+B and compare
   a fresh A on 7521, 7522 or 7523 with hold 4–32, inclusive.
   Compare ordered dry movement, first post-launch support,
   first actual Y32 main-roof support and the lock through
   7596. Keep all differing ground updates and both fractions.
   Limit the screen to 174 schedules and 14,000 ordered
   moves, with one unchanged comparison per parent.
3. Allow up to four representative native continuations,
   one restored control per applicable parent and at most
   16,500 native advances. Only an actual new X ceiling,
   dry fall collision signature, useful head or roof-side
   contact, or other first support outside the checked
   running/slow approach envelopes qualifies to continue
   past the lock. Check that action in original-start
   FCEUX, at most one pin through the first useful footing.
   Ahead of an ordinary release, use the observed cap pace,
   both stock fall signatures and E417's date/position
   bounds to avoid repeating a fixed later departure.
   Preserve both ports, movie commands and simultaneous
   directions. Store full output under ignored E577.

## Results

Both E400 movies preserve the 7161 source and 7236 room.
Their 7520 Y96 footings differ in vertical fraction.
All 87 matched A schedules converge in the measured movement
model on the takeoff update and stay equal through 7596.
The 174 schedules use **13,224 ordered movement updates**.

| First support after takeoff | Schedules | Earliest support | Farthest grounded X through the lock |
| --- | ---: | --- | ---: |
| Y32 main roof | 106 | 7546 at X757.0625 | 882.0625 |
| Y48 tread | 46 | 7540 at X742.0625 | 756.0625 |
| Y64 stair | 22 | 7538 at X737.0625 | 739.0625 |

The 106 direct roof routes first ground on 7546–7563 at
the running cap. Twenty-two use the fraction-0 dry fall
pattern and 84 use the fraction-248 pattern. A16 on 7521
keeps carry 16 at the first Y32 contact. A32 on 7523
reaches the roof on 7563 with carry 64. Neither crosses
the speed or X ceilings. The cap line is at X754.5625 on
7545, west of the X756 first roof foot threshold.

The lower stair routes have no solid head hit or live
inner side sample. The farthest measured-model Y48 and
Y64 positions stay west of E391's respective grants at
X761.3125 and X749.5625. The ordinary Y32 approaches fall
within the two dry pattern envelopes on 7546 in E407 and
E412 and on later dates in E414 and E417.

Four changed tapes and two restored controls use 15,648
native advances. The four changed tapes match all 308
modeled player states and verify warp control 6 with camera
X770 on 7596. No path qualifies for a new right-pipe or
original-start candidate replay. The verified World 8
latch remains 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E577-four-two-earliest-y96-roof-contact
python3 -B "$experiment/direct.py" --play | diff -u "$experiment/evidence.json" -
```

The script authenticates the local E311 transfer, E400
floor replays and E568 native archive before comparison.
