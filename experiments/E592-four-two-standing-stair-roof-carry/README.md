# E592 · Carry a standing stair jump into the 4-2 roof fall

R000 is the timing reference. E579 reaches the right pipe
at X935.5625 on 7660 and projects X814.0625 on 7710.
E348 rules out a 7710 mouth with retained dry fall force
96 or 112. Its broad slow-jump allowance still offers
force-112 right-pipe grants at X937.5625 on 7659 or
X934.5 on 7660, both west of the respective verified
supports. A final slow jump from the Y48 stair to Y32
could establish this force without a same-height roof hop.
Check the actual airtime and X cost of that supported
transition before relying on the looser grant.

## Bounds

1. Authenticate E579's original-start support, E577's
   actual E400 Y96 starting stair, the intended 7161
   source and 7236 room, and E025's loaded stair and roof.
   Verify the dry jump classes and the final jump's
   retained falling force in the stock movement code.
2. Compare force 96 and 112 continuous A holds through
   their gravity saturation. Grant each of the room's
   ordinary support heights from Y32 to Y176. To reach
   the main roof require a descending shallow foot
   at Y32–36, and allow any of the possible eligible
   ages. Confirm from the map whether a head hit can
   shorten an arc that still reaches that band. Grant any
   legal initial raw speed for the corresponding cached
   jump class, movement changes of at most two raw units,
   a raw-24 air cap and sign-compatible corrections.
   After Y32 support grant the full E342 ground-speed
   relation, with cap pace before the last slow launch.
   Screen known right-pipe improvement dates and the
   favorable 7710 X against E348. Allow 2 million
   arithmetic checks and keep every surviving release.
3. Verify the first actual low-gravity support with
   a small gameplay comparison. From the pinned E400
   Y96 origin at 7520, use E577's A13 on 7521 for a
   Y48 side footing near the roof. Allow one or two
   grounded neutral-direction B updates while the
   old speed cache clears, then fresh Right+B+A for
   A1–8. Use Right+B afterward through 7615. Allow
   16 changed native movies and a restored control
   within 10,000 advances. Check the actual launch
   class, first Y32 support and warp lock, with both
   controller ports, commands and opposing directions
   preserved. Pin the strongest grounded force-112
   roof arrival and warp activation, if any, from
   original start. A joint position-and-pace improvement
   earns a separate bounded final fall and actual World 8
   entry test. The 7710 gate, playable 8-1 on 7912 and
   the calibrated displayed axe remain the timing criteria.

### Resolve the remaining force-112 departure and pin the real roof

The grant leaves 148 possible X and speed pairs on
7632 at raw +17 or faster. The archived X813.0 projection
uses raw +10. Run the ordered relaxed fall from each of
the 148 pairs through first pipe height for all six
force-112 vertical patterns. Give the same favorable
return and wall bound as E348 and allow at most two
million additional movement checks. The complete 7632
force-96 grant and later force-112 dates remain available
as independent older comparisons.

The native standing jumps all reach Y32 but do not
activate the warp by 7615. Continue only the farthest-east
arrival at that horizon with Right+B
through 7630 and pin that single movie from original
start. Verify the measured second support and actual
warp lock. Use the later lock as a diagnostic of this
supported transition's position cost.

## Results

The fastest granted slow-class Y32 landing starts from
the Y64 stair. It takes 13 airborne updates with force 96
or 12 with force 112. From the Y48 tread, the respective
minimums are 20 and 17. A solid head hit has Mario at
Y46 or deeper when it turns the rise into a fall, outside
the shallow Y32–36 landing band.

The airborne and ground position calculation takes
**124,471** checks. It leaves no outward walk-off through
7631 for either slow class. On 7632 it grants 148 pairs,
all at raw +17 or faster. The borrowed force-112 projection
at X813.0 requires the excluded raw +10. The six ordered
fall comparisons of the remaining pairs take **15,150**
checks and reach no improving footing or bypass. The
complete force-96 grant on 7632 reaches only X815.0625
without the wall. The later force-112 grant reaches only
X815.5. Even the separate wall grant X814.25 stays east
of E579's favorable X814.0625.

The 16 changed native movies and restored control use
**9,230 advances**. All 16 reach the main roof with force
112. In the [retained movie](candidates/standing-stair-roof.fm2),
A13 on 7521 reaches the Y48 side footing on 7546. B alone
on 7547 clears the speed cache. A1 on 7548 then reaches
Y32 on **7564 at X760.1875**, raw +12, with vertical carry
128. The original-start FCEUX replay matches all 96 shared
native RAM samples. Continuing Right+B activates warp
control 6 at camera X770 on **7624**, 28 updates after the
usual lock, with raw +40 and retained falling force 112.
The new phase is physically verified through the lock.
It earns no final fall or frame-rule replay.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E592-four-two-standing-stair-roof-carry
python3 -B "$experiment/standing_roof.py" --play | diff -u "$experiment/evidence.json" -
```

The comparison authenticates the local E400 and E579
FCEUX traces and the E348 fall receipts.
