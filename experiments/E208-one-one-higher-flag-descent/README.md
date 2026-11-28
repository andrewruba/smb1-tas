# E208 · Test the higher 1-1 staircase descent at the flag

R000 starts playable 1-2 on 2486 and finishes on 17,868 displayed
frames. E167's direct Y164 grab reaches the castle probe at X3266.75
on 1413, a quarter pixel short of the earlier collision. It sets the
six-interval timer on 1817. The earlier write is due by 1816 on this
ending path, for playable 1-2 on 2465.

## Higher stair departure

E164's fixed scout recorded approaches after frame 1278. The archives
contain 11 distinct rightward running poses at Y141 from R000 and 11
from E090's faster surface prefix. Both groups use a three-update A
hold starting on 1232. Each descends at raw vertical speed 4 with
fraction 248. The stock X is 3148.4375 and the faster X is 3149.0625.
The horizontal acceleration force varies within each group. E164's
contact follow-up and E167's exact model both required Y145–176 on
1278, so these observed higher approaches were outside those screens.

With the recorded fall profile, unimpeded descent places Mario at
Y165 on 1284 and Y177 on 1287. A qualifying foot sample can snap him
to Y176 on 1287 if the intervening foot and side collisions permit it.
A fresh A on 1288 with cached horizontal speed at least 25 uses the
running jump: Y171 on 1288 and Y166 on 1289. The flag needs the narrow
shaft alignment at integer X3158–3161. The ordinary low-speed jump
would still be at Y168 after two updates. A running cache and the
necessary X therefore have to coexist after the actual floor contact.

`DoFootCheck`, `LandPlyr`, `DoPlayerSideCheck`, `ImpedePlayerMove`,
and `HandleClimbing` determine whether that sequence is reachable.
E060 verifies a Y166 direct flag grab from a separate below-floor
route and castle task 2 on the following update. That result establishes
the potential payoff of the contact height. The higher stair approach
still needs its own actual grab, ending and next-section timing.

## Finite comparison

Read the pinned E164 native milestone files. Use all distinct live
Y141 starts with raw horizontal speed 40, falling speed 4 and
vertical fraction 248 from the two archived scout batches. Check their
movie and archived RAM digests. Reuse the E167 movement recurrence,
effective controller masks, existing pinned model comparisons and
permissive vertical reachability checks. Starting after 1278, compare
all effective NES A/B/directional inputs through 1289. Run the two
parent groups independently, each limited to one million retained poses
per update and 12 million transitions. Mark a capped arm incomplete.
Merge exact modeled poses. Keep the observed stock and faster-surface
prefixes and both controller ports through the branch.

Reconstruct the archived input history of one fixed witness per group
plus at most six modeled contacts, prioritizing a new contact height,
an earlier grab, or an earlier projected timer write. Also replay the
original R000 timing comparison and its restored control. The native
horizon is 2520, with at most 17,240 frame advances. Observe the f1278
RAM, first near-base floor and running cache, actual flag height and
phase, castle task 2, six-interval timer write and playable 1-2. Replay
the useful diagnostic or any qualifying exit from the original start in
pinned FCEUX. A timing improvement requires an actual earlier playable
1-2 and calibrated displayed finish replay.

```sh
python3 experiments/E208-one-one-higher-flag-descent/higher_approach.py check
python3 experiments/E208-one-one-higher-flag-descent/higher_approach.py model
python3 experiments/E208-one-one-higher-flag-descent/higher_approach.py replay
```

Generated configurations, complete traces and unselected FM2s stay in
ignored `local/experiments/E208/`.

## Results

Both arms completed with no direct flag contact. The stock group used
5,048 modeled updates and the faster-surface group used 4,168. The
permissive reachability checks found no remaining viable modeled pose
after 1283 in the stock group or after 1282 in the faster-surface group.
The calculation covered all 22 archived starts.

The two unchanged archive witnesses attach at Y157 on 1282 and enter
ordinary flag lowering. This happens five updates before the proposed
Y176 support. Both witnesses are still attached at Y159 on 1287 and
1289. They start playable 1-2 on 2507, one interval after R000.

| Route | Flag contact | Castle task 2 | Six-interval timer | Playable 1-2 |
| --- | ---: | ---: | ---: | ---: |
| R000 | 1288 / Y164 | 1414 | 1817 | 2486 |
| [Higher stock](candidates/higher-stock.fm2) | 1282 / Y157 | 1443 | 1846 | 2507 |
| [Higher faster-surface](candidates/higher-lead.fm2) | 1282 / Y157 | 1444 | 1847 | 2507 |

The native comparison completed 8,408 frame advances and matched the
restored R000 control over 1,472 updates. Both power-on FCEUX replays
reached the measured split and matched 20 full-RAM native samples each.
The earlier pole contact yielded no timing improvement in these
approaches. The selected replays ended on frame 2520.
[Compact evidence](evidence.json)

```sh
for parent in stock lead; do
  QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E208-one-one-higher-flag-descent/candidates/higher-$parent.fm2" \
    --out "local/experiments/E208/replay-$parent" --start 1278 --end 2520
done
```
