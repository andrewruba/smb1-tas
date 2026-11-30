# E604 · Try the earlier lift jump on the wide source route

R000 is the displayed-axe reference.
E596's gap-133 movie first stands on
dry shore on 7053 at X1088. It
reaches X1333 at raw 40 on the
7151 source foot. At that position
E602's new left-facing handoff
still needs 18/16 pixel on the
ordinary 7160 brake. E566 already
samples the right-facing force
cycle at the same cap line.

E572 and E576's measured faster
donor reaches dry shore on 7052,
uses a 7053 A10 and a 7075 A28,
and reaches true tall support on
7112. Its camera gap is 132 and
its position is half a pixel farther
east. Those observations establish
the donor geometry. Its position
and camera cannot be transferred
by copying its controller rows.
E596's first lift trial opens at
7007. An earlier real lift launch
at gap 133 may reach the dry shore
one update earlier and admit the
measured donor's grounded edges.

## Bounds

1. Authenticate E596 and E602's
   actual original-start wide line,
   E566's earlier source margin,
   and E576's original-start faster
   donor. Compare raw 40 and
   actual camera at the shared
   dry, near, tall and source
   checkpoints. Check the stock
   lift carrying routine, head
   probe and fresh-A ground gate.
2. From E596's actual descending
   lift support on 7004, test
   fresh A on 7005 or 7006 held
   8–18 updates. Keep Right+B
   otherwise and compare E596's
   matched 7010 A10 as a control.
   Stop before the next jump can
   obscure first dry support.
   Allow 23 changed movies and
   9,000 native advances through
   7053. Record any cap loss,
   vine start and first real
   Y176 support. Require gap 133
   and full cap on 7052 or earlier
   to try the earlier donor input.
3. From at most two such actual
   shores, use E576's 7053 A10
   and 7075 A28 if each preceding
   update is genuinely supported.
   Compare A9/A10 and a 7076
   neighboring direct launch if
   needed to preserve true tall
   support. Keep E602's 7114
   Left and 7115 Right+B+A8 on
   a phase that still stands on
   the tall pipe. Allow eight
   movies and 9,000 native
   advances through 7153. Compare
   the actual 7151 floor, force,
   source plant and retained gap.
4. A distinct physical source
   state with better pace or a
   plant-free earlier setup earns
   the existing exact 7160 brake
   check, with at most 250,000
   movements. Replay any real
   earlier qualifying Down from
   original start through the
   intended room. One new capped
   plant-free early shore can be
   pinned even if 7160 fails.
   Verify 47/0 through descent,
   World 8 by 7710, playable 8-1
   by 7912 and calibrated displayed
   axe before scoring a frame rule.

Preserve both ports, commands and
opposing directions. Keep bulk
traces under ignored
`local/experiments/E604/`.

## Results

The faster E576 donor is **8/16 pixel**
farther east through the 7112
footing at gap 132. On its measured
7151 source foot that lead is
7/16. The wider E596 line keeps
gap 133 at the same checkpoints.

The 23 lift comparison tapes use
8,229 advances. Four reach dry
shore at the running cap and gap
133 on **7048–7051**, two to five
updates earlier than E596. They
miss the vine. Both A9 jumps are
descending as the head moves into
the X1024 column on 7025. Both
A10 jumps take a west correction
on 7023 at X1012/Y71 before the
head gets that far. At this
observed height the side sample
has to stay west of X1024. From
the cap line at X1013 on that
update, avoiding the side alone
costs at least 33/16 pixel.

| Lift input | First dry shore | First vine | Gap at cap |
| --- | ---: | ---: | ---: |
| E596 A10 on 7010 | 7053 | 7025 | 133 |
| A8 on 7005 | 7048 | | 133 |
| A9 on 7005 | 7050 | | 133 |
| A8 on 7006 | 7049 | | 133 |
| A9 on 7006 | 7051 | | 133 |

The eight donor-geometry tapes
take 8,494 advances. A10 on
7053 reaches the first near-pipe
foot on 7074 at X1140.5, raw 40.
The donor's 7075 A28 makes the
next launch from real support,
then hits the tall pipe west
face on 7113 at **X1237/Y71,
raw zero**. At full speed the
wide route is X1235.5 on 7112,
half a pixel west of the tall
right-foot column the faster
donor already reaches.

Delaying the second jump to
7076 restores the exact earlier
7113 tall support. The 7114
Left and 7115 rehop then give
the same **X1333/raw40,
left-facing, force-168** source
motion on 7151 as E602.
The X1352 source plant has
been active since 7068 in all
eight trials. This is no new
source position or braking
phase, and the plant-free
E602 comparator still needs
18/16 pixel on 7160. No new
tape qualifies for a source
attempt or original-start pin.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E604-four-two-earlier-wide-vine-transfer
python3 -B "$experiment/transfer.py" | diff -u "$experiment/evidence.json" -
```
