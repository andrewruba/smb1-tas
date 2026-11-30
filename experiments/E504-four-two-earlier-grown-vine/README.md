# E504 · Check the early-grown 4-2 vine against the warp deadline

R000 is the 17,868-frame reference. E122 enters the World 8
pipe on 7711 and starts playable 8-1 on 7933. A comparable
World 8 latch by 7710 can catch playable 8-1 on 7912.
E495 grows the real X1024 vine on 7019, twenty updates before
the pinned E019 direct-vine route. E019 and E020 establish a
correct alternate entrance and durable X202.75 in the warp room.
E352 bounds the ordinary east-shaft continuation even after
granting free source auto-climb. Use E495's exact growth phase
and the first writable high tile to see whether the measured
source could ever support a direct climb and earlier arrival.

## Bounds

1. Authenticate the already pinned E495 6969–7163, E352
   ordinary vine entrance and E020 warp-room continuation.
   Inspect `VineObjectHandler`, `BlockBufferCollision`,
   `DoPlayerSideCheck`, `VineCollision`, `Vine_AutoClimb`,
   `Entrance_GameTimerSetup` and `VineEntr` in the original
   cartridge's byte-verified disassembly. Verify the visible
   source vine's X, base Y, frame phase and growth through its
   departure. Check the original-start Y and X milestones
   for the established entrance.
2. Hold the source vine on screen in the calculation, grant
   every writable vine row and instant side alignment, and
   compute the earliest upper contact and area change. Move
   Mario one full upward pixel per update in the forced climb,
   ignoring rounding and any additional attachment delay.
   After the fixed alternate entrance, grant X203 and instant
   cap. Compute both an unobstructed run straight to the
   westmost legal World 8 mouth and the ordinary east-shaft
   route with free turning and height. Keep these favorable
   estimates separate from measured position and timing.
3. If either timing allowance reaches 7710, test at most
   twelve ordinary A, directional and Up approaches to the
   E495 vine, retaining the original two ports and command
   bytes outside the named edits. Use at most 12,000 native
   advances through the first warp-room control, then check a
   qualifying World 8 latch and calibrated full-run timing in
   pinned FCEUX. A closed lower bound needs no changed movie.
   Keep any full trial output under ignored
   `local/experiments/E504/`.

## Results

Pinned E495 records the actual vine at **X1024/Y80 on 7019**,
with height zero and the game frame counter at 220. The position
and height recurrence matches all 51 later visible samples.
The unchanged movie scrolls past the vine on 7071 at camera
X1026. Its last height is 26, below the first climbable write.

`VineObjectHandler` grows on the two updates per four with
counter bit 1 set. It first writes a climbable metatile at
height 32 or higher. The written row is the vine's current Y
plus 16, rounded down to a tile row. `VineCollision` requires
player Y below 32 to start automatic climbing. There the
player's lower side probe adds 24 and rejects Y0–7. The first useful tile is therefore at Y48,
when the vine reaches height 33. The later Y32 tile allows a
higher attachment but takes 32 more updates to grow.

The game processes Mario before the vine, so the tile can
first be used on the next update. The area-change condition
requires reaching Y227 or higher on the preceding vertical
page, equivalent to signed Y−29. The calculation gives the
fastest contact Y for each row and one full upward pixel per
update, ignoring the normal fractional loss and the final
update needed to take the branch.

| Vine tile row | Required growth | First usable | Granted player Y | Earliest area change |
| ---: | ---: | ---: | ---: | ---: |
| 48 | 33 | 7086 | 24 | 7139 |
| 32 | 49 | 7118 | 8 | 7155 |

Existing original-start FCEUX confirms the stock source
beginning its automatic climb at Y10 and requesting the room
46 updates later. It loads a fresh entrance vine at **X56/Y240**.
Its ordinary climb exit is **X75**. The measured entrance takes
342 updates from the area-change request. Giving it the best
possible growth phase lowers the allowance to 340 updates.
The E020 placement at X202.75 survives its next update. The
comparison gives **X203 at raw 40 immediately** on room control.

| Favorable comparison | Earliest event | Difference from deadline |
| --- | ---: | ---: |
| Warp-room control | 7479 | 243 updates after the ordinary 7236 entry |
| Direct trip to X804, with terrain and warp activation granted | 7720 | 10 updates after 7710 |
| Ordinary east shaft, with free reversal and vertical alignment | 7839 | 129 updates after 7710 |

Even the direct trip would require X226.5 or farther east at
room control. The east-shaft route would require X524.5 at that
same date. The measured entry and subsequent placement provide
neither state. Zero changed-input trials qualified under this
bound and no earlier split was verified.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E504-four-two-earlier-grown-vine
python3 -B "$experiment/vine_bound.py" | diff -u "$experiment/evidence.json" -
```
