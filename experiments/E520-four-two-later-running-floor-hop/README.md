# E520 · Try running jumps after the low second-strip brick

R000 is the full-run reference. E519 pins a 2.5-pixel capped
lead from the 6956 running jump, but its longer arcs hit the
low brick before the lift. E492 checks earlier hops from the
slower gap-122 prefix. E500 and E512 test the later lift takeoff
from 6970 onward. The unused gap-123 takeoff dates 6961–6969
could maintain left-facing acceleration and clear the overhead
row before the head gets high enough to meet it.

The loaded low row extends to X911. The running arc with at
least five A updates first tests it on the eighth jump update.
The small head is at X+8, so Mario must reach X904 on that
check to pass east of the brick. The actual E512 launch on 6966
projects X904.0625 on 6973. Left+B preparation may keep the
stronger opposing-facing friction during the jump and changes
the fraction available at that critical probe.

## Bounds

1. Authenticate and compare the original-start E512 and E516
   ground traces through 6971, with the E512 capped shore as
   the 7055 reference. Check the dry Y176 support, prior A bit,
   raw and cached speeds, facing, and loaded X880–911/Y144
   terrain on each launch date. Use the real cap and lift
   state from the replay.
2. On both prefixes try a fresh A on 6961–6969 for 5, 17
   or 27 updates, retaining the previous input or replacing
   it with Left+B. Also try A3/A4 on 6965–6966 with those
   two preparations, and A17 on 6965–6967 after Left+Right+B.
   Use Right+B after the initial jump through 7059. This is
   at most 130 changed controller histories and 28,000
   native advances including restored controls. Track first
   upper brick bump, live raw-40 bridge, actual lift support,
   and dry 7055 shore pace and camera gap.
3. From up to two real capped lift supports carrying a lead,
   compare fresh jumps on the first two allowed dates with
   A15/A18/A22. Otherwise compare up to two useful surviving
   dry prefixes with a narrower A-hold grid around the
   observed no-bump transition. Allow up to 12 changed
   histories and 16,000 advances through 7059. A useful
   live shore lead, extra camera column at pace, or a
   distinct retained lift phase earns one original-start
   FCEUX replay. A genuine source-time candidate warrants
   its own test for 47/0 by 7160 and the earlier World 8 rule.

Keep both controller ports, simultaneous directions and original
FM2 commands. Bulk observations belong under ignored
`local/experiments/E520/`.

## Results

Both original-start floor prefixes match the restored controls.
The opening compares 130 changed movies in 27,318 native
advances. Twenty E512 variants and sixteen E516 variants reach
the live dry shore at raw 40 and gap 123. The fastest E512
variant ties X1109.0625 on 7055. Every tested E516 shore is at
least 13/16 pixel farther west.

The 6965 A4 jump after Left+B on 6964 clears the low brick
with a 1/16-pixel lead and reaches X926.625/Y146 at cap on
6982. It misses the lift. A5 first hits the X896 tile on
6972 at X901.625/Y141. Six additional holds from that exact
approach all hit the low brick and yield no capped dry shore.
They use 7,759 further native advances.

The [retained lift movie](candidates/late-hop.fm2) uses Left+B
on 6965 and fresh A17 on 6966. It reaches X904.0625/Y140 on
6973, one sixteenth east of the head threshold. It keeps raw
40 and reaches a real lift support at **X974.0625/Y150 on
7001**, with left facing, force 224, camera X851 and gap 123.
It reaches the dry shore at the E512 cap position and camera
gap. Original-start FCEUX matches all 101 native samples.
The new lift phase establishes no earlier source entry or
frame-rule gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

The comparison reads the ignored E512 `fceux-faster-shore`
and E516 `fceux-held-sixteenth` archives.

```sh
set -o pipefail
experiment=experiments/E520-four-two-later-running-floor-hop
python3 -B "$experiment/later.py" | diff -u "$experiment/evidence.json" -
```
