# E384 · Preserve the pending second Buzzy at the 4-2 source pipe

R000 is the parent. A correct source latch by 7160 must keep destination
47/0 through the entire descent. The E128 zero-scroll latch on 7160 holds
camera X1217 and still loads 66/8. E054 studies all six occupied enemy
slots. A different conditional lock can use five ordinary flags if the
second Buzzy record at enemy data offset 13 remains pending. The empty
sixth slot rejects that ordinary record before it can reach the special
destination record at offset 15.

## Archived evidence and scope

Use E128's pinned original-start `plant-free-approach.fm2`,
`early-latch-wrong-destination.fm2` and the local pinned zero-scroll
7159–7160 latch replay, plus the plant-bearing native sibling with
the same `p7063-h27-q7101-h20` transfer and its recorded Down pulse.
Use E320's pinned `earliest-distinct-entry.fm2` and `closest-camera.fm2`
as independent early approach controls. E218's pinned transfer ends
at 6982; use that bound as an approach control and E222 for its
documented later comparison. Keep native plant-bearing data distinct
from independently pinned FCEUX observations.

The initial review observed plant X1160 erasing at camera X1178 on
7140 in the E128 plant-free approach, then offset 13 becoming 15 on
7141 at camera X1181. The zero-scroll latch changes 47/0 to 66/8 on
7160 at camera X1217 with ordinary slot 0 and special slot 5 free.
The plant-bearing sibling contains X1352 at Y136 at the mouth and
has four ordinary flags after X1160 erases. Check the enemy offscreen
routine, ordinary record spawn window and room-object allocation
order before drawing a conclusion about other plant heights.

## Bounded audit

1. Authenticate the pinned movies and archived traces. Extract the
   six actor flags, actor types and positions, enemy data offset,
   area-parser task, renderer column, camera, scroll, pipe engine
   and destination at the relevant observations between 7038 and
   7245. Limit the comparison to the five pinned late movies and
   E218's control described above, the two plant-bearing E128 native
   batches, and the pinned early E130 source-plant comparison.
2. Read `EnemiesAndLoopsCore`, `ProcessEnemyData`, `ParseRow0e`,
   `VerticalPipe`, `OffscreenBoundsCheck`, `MovePiranhaPlant` and
   the 4-2 object and enemy streams in the byte-verified original
   PRG0. Reproduce the ordinary Buzzy spawn window, the earliest
   old-plant erasure, the 47/0 overwrite and the next vertical pipe
   allocation deadline against the actual stopped renderer column.
   Check whether another already loaded slot writer, or changing
   a plant's height without replacing it, plausibly closes the
   observed one-flag deficit.
3. Record compact results and distinguish source conclusions from
   native and independently replayed states. A useful later proposal
   needs a concrete controller prerequisite that can preserve five
   ordinary flags with offset 13 pending by 7160 at camera X1217 and
   keep those flags through the descent. Keep E054's unverified
   early plant suppression and orphan-vine setup separate. Do not
   launch new gameplay histories or emulator runs for this audit.

## Result

The five-flag hold works only while offset 13 is still pending.
`EnemiesAndLoopsCore` skips the loader for occupied flags. On an
empty slot 5, `ProcessEnemyData` rejects offset 13's ordinary
second Buzzy. Once an ordinary slot loads or skips that record,
the row-$0E record at offset 15 can use slot 5. Holding all five
ordinary flags after that transition does not hold 47/0.

The second Buzzy is eligible at camera X1105–1153. The old X1160
plant is erased once camera exceeds X1176, regardless of its
height. The pinned E128 plant-free run shows five flags and
offset 13 at X1176 on 7139, four flags at X1178 on 7140, and
offset 15 at X1181 on 7141. The second Buzzy never spawns in that
transition. Offset 15's X1520 destination first enters the extended
camera range at X1217. The pinned source states agree with that
ordering.

| Archived replay | Observations |
| --- | --- |
| E128 early wrong latch | 47/0 on latch 7159 at camera X1217, then 66/8 on 7160 at X1218 |
| E128 zero-scroll latch | 47/0 at X1217 on 7159, then offset 18 and 66/8 on latch 7160 at the same camera |
| E320 early entry | Offset 18 and 66/8 on 7157 at X1218, then latch on 7158 |
| E320 closest camera | 47/0 at X1216 on 7159, then 66/8 at X1217 on 7160 |

The zero-scroll movie has four occupied ordinary slots and an
empty sixth slot throughout 7160–7208. After the outstanding
renderer tasks finish, the next column is X1600, task 0, with one
pixel toward the next scroll batch. The next stock vertical pipe
starts at X1712 and would allocate plant X1720 on its first
column. Two 16-pixel columns render in each 32-pixel scroll
batch. Four more batches require at least 127 pixels of added
scroll from the measured idle state, placing that allocation at
camera X1344 or later. The stationary descent supplies zero.

The native E128 plant-bearing sibling keeps X1352 at Y136 and
has no X1432 plant by the mouth. The native trace starts after
X1432's one-time first-column allocation, so its missing flag is
observed and the missed allocation is inferred from the loader.
The two archived Down variants are already in the death routine at
X1343.875/Y128 on 7155. The independently pinned early E130
comparison activates X1352 at Y160 on 7039 and has it at Y155 on
7048. An earlier plant has a different height clock, but it still
occupies an ordinary flag and does not change the horizontal
erasure of X1160.

The stock `EnemiesCollision` excludes Piranha Plants in either
slot, so an ordinary moving shell cannot clear X1160 to reopen
the Buzzy window. The corridor's other item writers are the
X880 power-up, X1024 vine and X1296 star. The recorded normal
vine clears before the later plant allocation. The star uses
slot 5. Its first head position is X1288, requiring at least 135
pixels of separation to bump it before camera X1153. The E128
plant-free transfer has 131 in that region. E218 ends earlier on
6982 at the same gap. E054's alternative vine lifetime and early
inventory conditions remain unverified.

No retained route supplies the five ordinary flags and the pending
offset together at the required camera. This is an archived
inventory and transition audit. It used zero new controller
histories and zero emulator runs.

```sh
python3 -B experiments/E384-four-two-pending-buzzy-destination/audit.py \
  | diff -u experiments/E384-four-two-pending-buzzy-destination/evidence.json -
```
