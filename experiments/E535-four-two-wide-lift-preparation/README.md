# E535 · Compose held gap-131 phases with a clear lift takeoff

R000 is the timing reference. E470's camera-X746 hold reaches
X912.0625 at raw 40 on 6982 with its earlier low launch. E472
finds real clearance from the later 6973 launch, but its live
gap-131 shore is 14/16 pixel short of the conditional source
pace. E472 changes one preceding input or a small number of
air rows. E453 closes the different earlier E441 floor.
Compare the measured late E470 hold phases with all effective
forward ground motion and a ceiling-aware running jump.

## Bounds

1. Authenticate the E470 `native`, `east` and `neighbors`
   receipts and E472 original-start X745 and X746 lift movies.
   Deduplicate actual ordinary Y176 floor states on 6966 with
   camera X745 or X746, timer 1 and at least gap 131. Reproduce
   the measured E472 motion and vertical path through 6982.
   Verify the loaded X864–911 overhead row and floor below.
2. From every admitted 6966 state, compare all effective
   nonnegative grounded controls and fresh running-class A
   on 6971–6975. Test holds of 5, 6, 7 and 8 updates. Propagate
   all ordinary nonnegative horizontal air choices until 6982.
   On each actual dry vertical sample, reject the ordered head
   check if it requires a collision under the loaded low brick.
   Retain the farthest X per exact horizontal state, date and
   measured camera gap. Match both E472 controls and allow
   12 million movement checks and 120,000 states per layer.
3. Use the best two physical approaches that beat the E472
   shore pace projection and retain at least gap 131. From
   their own actual input prefixes, replay the exact directions
   and jump, plus neighboring A holds within 4–10 if useful for
   lift overlap. Allow 12 changed histories and 17,000 native
   advances through 7056. Compare a real lift-side or top contact
   and dry 7044/7056 shore. Verify the best physically new paced
   state from original start in FCEUX. A qualifying improvement
   needs the real earlier 47/0 source, World 8 and playable 8-1
   before scoring a frame-rule gain.

Preserve both controller ports, simultaneous directions and FM2
commands. Keep bulk output under ignored `local/experiments/E535/`.

### Shorter arcs before the confirmed ceiling edge

The longer-arc search first clears on 6973. Compare A3 and A4
on 6969–6972 with the same exact ground and air passes, since the
first head sample moves one or two updates later on those shapes.
Allow another eight million movement checks within the same state
bound. A faster capped projection earns up to two distinct input
prefixes. Replay their exact A length and at most two immediate
neighbors, keeping the same independent direction changes.
Allow 17,000 native advances through 7056. Record the actual lift
and dry shore before deciding whether a pinned lead qualifies.

The earliest short cap projection matches E472's archived
6970 A3 geometry. Replay the exact 6972 A4 candidate once,
because E472's same-date grid compared A1, A2, A3 and A6.
Measure the layer contrast against the 6972 A5 theoretical
first head check on 6979, briefly granting passage of that
check to report the best incoming X. Allow 500,000 model
checks and one additional movie in 7,400 native advances.
If the A4 path reaches raw 40 and gap 131 at the bridge with a
distinct later lift contact, pin that same movie from original
start as a diagnostic. Keep its contact separate from shore pace.

## Results

The three E470 archives supply 137 qualifying controller tapes
and **12 distinct held floor states**. The exact path matches
all 30 compared E472 horizontal updates and its collision-free
vertical samples. The longer-arc search takes 5,730,323 movement
checks. Every 6971 or 6972 A5–A8 route meets a loaded brick probe.
The earliest long clear on 6973 reaches X910.75/raw 40/gap 131
on 6982 and ties E472. Starting on 6974 or 6975 loses 4/16 or
8/16 pixel respectively at the same bridge date.

The short comparison takes another 783,923 checks. Its best
projected X911.75 on 6982 for A3 from 6970 is already present
in E472's verified native archive. The six short retests at
that and the following launch date do not land on the lift
or reach a dry shore. The targeted first-head calculation takes
181,160 checks. A5 on 6972 enters the head band on 6979 at
Y141 and can get no farther than **X903.5625**, 7/16 pixel
west of the clear column X904.

The [retained A4 movie](candidates/wide-lift-a4-edge.fm2) jumps
on 6972 and reaches X911.0625/Y138 with gap 131 and raw 40 on
6982. It is **six pixels higher** than E472's same-date A3 at
the first platform contact on 6989. The lift top is Y138 and
Mario is Y146. The actual west correction leaves X927.5625
at raw zero. The route reaches neither the lift top nor the
dry shore. Original-start FCEUX matches all 91 native samples.
The seven native tapes take 14,922 advances. No new paced
shore, correct earlier source or frame-rule gain is verified.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Reproduction uses the ignored E470 `native`, `east`, and
`neighbors` archives and the E472 original-start lift replays.

```sh
set -o pipefail
experiment=experiments/E535-four-two-wide-lift-preparation
python3 -B "$experiment/lift.py" | diff -u "$experiment/evidence.json" -
```
