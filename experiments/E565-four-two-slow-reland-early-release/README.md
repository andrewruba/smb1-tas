# E565 · Advance the slow 4-2 roof reland's release

Use R000 for timing. E253's actual slow-support route
relands at X954.6875/Y32, raw +13, on 7631. It walks
off on 7634 and lands on the right pipe at X937.625
and raw −24 on 7662. Its low positive speed and late
horizontal turn differ from the 7625–7626 relands in
E543/E548 and the ordinary 7615 roots in E561. E253
varies three grounded directions after selected observed
relands. Vary the earlier flight and earliest ground
steps together to see whether the slow pose can use
a 7632 or 7633 roof release.

## Bounds

- Authenticate the E253 slow-support original-start
  movie, its intended 7161 source, and the truth of
  the 7631 reland and 7662 right-pipe support. Match
  the signed vertical and ordered terrain model from
  the actual 7614 airborne state. Check the loaded
  room and active warp control 6 at camera X770.
- From that fixed earlier state, compare all four
  independent airborne horizontal effects on
  7615–7631, keeping A released and B held. Require
  first ordinary Y32 roof support on 7631, with no
  side reset. Then compare every non-A stock ground
  effect and first east dry release on 7632 or 7633.
  Test all four airborne directions through first
  Y128 support on 7660 or 7661, excluding another
  reland or the separately bounded east wall. Require
  raw −24 at X942.625 or less on 7660, or X940.125 or
  less on 7661, which tie E253's favorable 7710
  projection at the earlier dates. Compare E556's
  same-date X936.25 on 7660 separately. Allow eight
  million ordered moves and 220,000 states per
  layer per release, with the same limits for the
  incoming flight.
- Replay up to two improving paths and a restored
  control in up to 8,000 native advances and pin
  the strongest result from original start in
  FCEUX. Score the actual 7710 position separately
  from an earlier local landing. A candidate that
  reaches the earlier World 8 mouth needs dedicated
  Down by 7710, playable 8-1 on 7912 and calibrated
  axe timing. Preserve both ports, commands and
  simultaneous directions. Store bulk output under
  ignored local E565.

### Continue the same flight past the roof instead of relanding

The 7632 and 7633 ordinary run-offs do not reach the
comparison supports. Use the same pinned 7614 airborne
root. Keep branches that reach X957 or farther east on
the first descending roof-height sample on 7631, with
no normal Y32 support. Compare all four independent
horizontal effects throughout the flight through first
Y128 support on 7655. Use the same stock ordered
terrain and exclude the separately bounded east wall.
Rank actual support X and signed speed by the favorable
7710 return projection. Compare E197's direct drop at
X826.25 and E543's earlier right-pipe route at X820.125.
Allow six million steps and 200,000 states per layer.
One useful direct support earns a restored native
comparison and original-start FCEUX through 7655. This
check retains the actual support and its prospective
return as separate results.

The first direct pass reaches 7653 before exhausting its
move budget. Preserve that incomplete receipt. Allow two
million additional moves with the same exact input and
geometry so the terminal 7654–7655 layers can finish.

The completed model gives a new 7655 direct support
whose favorable position is weaker than E197. Replay that
single best direct case to verify the earlier contact and
keep its movie in ignored output as a diagnostic. The
movement comparison keeps the stronger routes as targets.

## Results

The original-start E253 control matches 48 ordered
movement updates. Its airborne root on 7614 is
X927/Y−33 at raw 40 facing left. The reland comparison
completes 137,984 incoming moves and retains 1,245
normal 7631 relands. The 7632 and 7633 release
comparisons complete 155,746 and 191,858 moves.
Neither finds a first right-pipe support that matches
E253's favorable return projection at an earlier date.

The initial direct comparison stops on 7653 at its
move limit, checked after a full layer. The extended
pass matches every partial layer and completes in
7,663,648 moves. It admits 12,573 roof-height poses on
7631 and 961 first direct right-pipe supports on 7655.
It retains at most 162,258 poses at one frame.

The best direct path reaches **X957/Y33, raw +16**
on 7631 without landing on the roof. It first lands
on the right pipe on **7655 at X955/Y128/raw −13**.
The changed tape and restored control take 7,737
native advances. Original-start FCEUX matches all
42 RAM observations. The diagnostic movie remains
under ignored E565 output.

That contact is an update earlier than E197's
direct support. The extra eastward position and lower
westward speed put its favorable 7710 projection at
**X828.0625**. E197 projects X826.25 and E543's
same-date right-pipe route projects X820.125. The
new direct support earns no timing continuation.
The verified best World 8 latch remains 7711.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E565-four-two-slow-reland-early-release
mkdir -p local/experiments/E565
python3 -B "$experiment/slow_reland.py" --initial > local/experiments/E565/report-direct-initial.json
python3 -B "$experiment/slow_reland.py" --play | diff -u "$experiment/evidence.json" -
```
