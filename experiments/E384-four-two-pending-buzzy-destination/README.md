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
