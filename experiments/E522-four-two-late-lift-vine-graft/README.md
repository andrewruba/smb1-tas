# E522 · Carry the new capped lift landing through the vine

R000 is the timing reference. E520 lands on the descending
lift on 7001 at X974.0625/Y150, raw 40 and camera X851.
Its untouched continuation ties E512's dry shore at gap 123.
E446 and E495 show that a fresh jump from actual lift support
can reach the vine, and the changed vine timing can deny the
X1352 plant its ordinary slot. E520 leaves five fresh launch
dates at a different X, Y and collision phase. Check whether
a jump from that support can preserve full pace and produce
a different actor or camera state at the source.

## Bounds

1. Authenticate the E520 late-hop original-start FCEUX and
   the original-start plant-free E512 comparison. Verify the
   E520 lift support on 7001–7005, the active object flag,
   ordinary X4 fraction, camera and released A. Inspect
   `MoveLargeLiftPlat`, `PositionPlayerOnVPlat`,
   `CheckForJumping`, `HeadChk`, `VineBlock` and the
   existing one-time source plant allocation.
2. After 7001 try every A hold from 1 to 32 on 7002–7006.
   Use Right+B otherwise through 7066. For the earliest two
   dates, also try A12–A28 in steps of two with Left+B+A
   only on the launch update, then ordinary Right+B+A.
   Allow 178 changed histories and 19,000 native advances.
   Require the original restored trace on overlaps. Track
   the real coin-brick and vine metatiles, first occupied
   vine slot, 7052–7055 grounded raw-40 X, camera gap and
   ordinary slots through the first source-plant allocation.
3. A retained camera pixel, cap lead or distinct plant-free
   phase earns a native continuation. Select up to two such
   prefixes. Try fresh A29/A31/A33 from actual cap ground
   on 7053–7055 through the near pipe, then up to four
   distinct useful capped tall-pipe supports and A17/A20/A23
   through the source. Allow at most 30 changed histories
   and 30,000 native advances. Compare actor allocation
   against E506 including its Buzzy window. Pin any materially
   useful lead from power-on. A possible safe foot earns
   independent Down, 47/0 by 7160, World 8 by 7710, playable
   8-1 by 7912 and calibrated displayed axe. Preserve both
   controllers, opposite direction pairs and movie commands.
   Keep bulk data under ignored `local/experiments/E522/`.

## Results

The 178 lift inputs take **18,701 native advances**. They
produce 137 running shore histories, 37 vine activations
and 37 capped shore histories with no X1352 plant. Twenty-seven
of the plant-free histories tie the existing X1109.0625 and
gap 123 while changing the vine date or the allocation state.
The earliest of those stands on dry ground on 7050. E512's
plant-free line already stands on 7047. No new tape banks
a position fraction or camera pixel through the shore.

Fresh A20 on 7002 grows the vine on **7022**. Fresh A21 on
7003 grows it on 7024. E512 grows it on 7018. The later
activation changes where the objects are stored: on 7058
the X1256 plant has slot 1 and the ordinary vine has slot 2.
E512 uses the opposite order. The five ordinary slots are
occupied during the initial source-plant allocation in both
new prefixes.

Their 18 near and 12 tall-pipe continuations take **18,250
native advances**. Both selected prefixes reach the best safe
foot on **7147 at X1339.0625/Y128, camera X1216**. It ties
E512's position with the plant absent. None of the new
continuations shows an ordinary slot vacancy in the X1105–1153
Buzzy window. No new Buzzy appears east of X1380. On the
capped source line, only four ordinary slots remain by the
destination rewrite. It changes to 66/8 on 7149.

The [retained movie](candidates/late-lift-vine.fm2) uses A20 on
7002, A31 on 7053 and A23 on 7094. All 123 saved native
observations match original-start FCEUX through 7163. The
different lift and object phase survives to the source and
ties its closest safe foot. No earlier intended source mouth
or frame-rule gain qualifies.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E522-four-two-late-lift-vine-graft
python3 -B "$experiment/graft.py" | diff -u "$experiment/evidence.json" -
```
