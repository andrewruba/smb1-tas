# E432 · Bound the late 4-2 pipes and the wrong-destination bonus return

Parent record R000. E311 reaches the World 8 pipe on 7711 and
playable 8-1 on 7933. The measured timing path needs a correct
World 8 latch by 7710 to test playable 8-1 on 7912. Any earlier
playable split needs a calibrated original-start displayed axe check.

## Hypothesis and starting evidence

Small Mario could bypass the early source camera hold by continuing
right through the main underground room or by taking E320's early
source-pipe entry and returning through the shared bonus room. Check
the real late pipe coordinates, destination writers and ordinary
horizontal timing before editing any controller input.

Use these original-start FCEUX 2.8.0 observations with NTSC timing
and the original PPU. Check the ROM and emulator identifiers against
`toolchain.json` and the archived validation receipts. Authenticate the
tracked movies rather than relying on the local replay command paths.

| Input | First relevant archived state | Movie SHA-256 | Trace SHA-256 |
| --- | --- | --- | --- |
| [E311 remake](../E311-four-two-native-remake-start/candidates/remake-from-r000.fm2) | 6584, playable underground 4-2 at X40/Y48 | `192f82846d338f925eaf93a8cb81086429cdc2ed407f4140b370aa3c35be9b79` | `a3a4e19b8283b40b31cd1c37924ce74de6762621f87ddf471ede68fa8b267afb` |
| [E320 early distinct entry](../E320-four-two-fast-release-source/candidates/earliest-distinct-entry.fm2) | 7158, vertical engine 3 with pointer 66/8. Initial bonus entrance X2072 on 7232 and its selected return on 7233 are archive observations to verify. | `80327f0940442e85fc92d04c6de7b4def1740c95ae21004a72e19e5dcb4ac693` | `76326edb260f5bc8a5581f21525e3d33e61271158c7d37b7f6092cd4a05197b1` |

The existing read-only traces and receipts are under
`local/experiments/E311/fceux-transfer-001` and
`local/experiments/E320/fceux-earliest-distinct-entry-001`. Use the
verified Japan/USA PRG0 ROM SHA-256
`f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de`.

## Bounded comparison

1. Decode `L_UndergroundArea2`, `L_UndergroundArea3`,
   `E_UndergroundArea2` and `E_UndergroundArea3` in the verified
   PRG0. Read `ProcessAreaData`, `DecodeAreaData`,
   `ProcessEnemyData` and `ParseRow0e`. Reproduce the page-bit
   increments and the separate row-$0D area and row-$0F enemy
   page-control rules before turning 16-pixel columns into world
   X. Decode enemy row-$0E as three bytes, including its world and
   entry-page bits. Inventory every vertical and side pipe in
   the main room and the world-4 destinations in both enemy
   streams. Check their encoded bytes against the verified game
   listing or assembled ROM. Cross-check early pipe coordinates
   and the 47/0 to 66/8 command order against the saved gameplay.
2. Read `VerticalPipe`, `ExitPipe`, `HandlePipeEntry`,
   `SideExitPipeEntry`, `ScrollLockObject_Warp`, `WarpZoneObject`
   and the stock warp table. Separate decorative pipe caps from
   the usable $10/$11 foot pair. For the far vertical pipe, find
   the first and last legal integer Small Mario X using both foot
   offsets. Check the low byte of every legal X against all
   defined selector groups. Distinguish a stock late warp from
   the more generous grant of the correct World 8 selector and
   destination. For the earlier side exit, grant contact at the
   object column minus the full right-side probe offset even if
   the actual rendered mouth is farther east. Give both direct
   branches immediate raw speed 40 from X40 on 6584, no terrain
   or actor delay and entry on the first X crossing. Report
   `start frame + ceil(distance / 2.5)` and its deficit versus
   7710 before any descent or loading charge. Do not require a
   successful late selector sequence when testing this favorable
   timing bound.
3. From E320's pinned latch, identify the area actually loaded,
   first entrance coordinates, screen lock, warp selector,
   enemy offset and both destination bytes when the return
   becomes selected. Independently enumerate all matching world-4
   bonus return commands. Check `InitializeArea`,
   `Entrance_GameTimerSetup`, the stock entrance X table and the
   screen clamp. If the documented 65/8 route returns to the main
   underground room on page 8, give it an immediate return on its
   archived selector update and the farthest stock entrance X on
   that page, with full speed and no further vertical, exit or
   load cost. Compare its earliest far-pipe mouth crossing to
   7710. Also report why the returned camera can or cannot reach
   the old X1348 mouth and whether the other bonus destination
   opens a direct World 8 transition.
4. Allow up to 256 records per source stream, 2,000 archived trace
   rows and 5,000 scalar or terrain checks. The planned comparison
   uses no new game inputs or emulator runs. Only a route with a
   stock World 8 destination and a favorable latch by 7710 earns
   a conditional pilot, after defining the actual original-start
   root and controller edits in a separate committed plan. Such a
   pilot may compare at most four changed ordinary FM2 histories
   plus unchanged/restored controls, through playable 8-1, with
   at most 55,000 native advances. It must preserve all movie
   commands and controller 2, retain both simultaneous direction
   pairs, and pin any qualifying split and full finish in
   original-start FCEUX. No favorable hypothetical position alone
   earns controller trials.

The direct comparison covers uninterrupted ordinary travel from the
recorded start. The bonus comparison is anchored to the actual E320
early latch and gives the documented return free travel time into its
next room. Other position writers, the real vine, lift, plant and
occupied enemy-slot branches are outside this experiment. Keep compact
evidence here and larger local receipts under `local/experiments/E432/`.

## Results

The comparison reproduced the World 8 latch on 7711 and playable 8-1
on 7933 in the pinned E311 gameplay. The PRG0 decode agreed with the
three sampled early pipe caps. The source mouth at X1344 uses tiles
`$10/$11`. The pipes at X1152 and X1248 use `$12/$13`.

| Route | Favorable start | Earliest crossing | Margin at 7710 |
| --- | --- | ---: | ---: |
| Direct late side exit, allowing contact as early as X2979 | 6584 at X40 | 7760 | 50 frames late |
| Direct far vertical, X3428 | 6584 at X40 | 7940 | 230 frames late |
| Bonus return to far vertical, X3428 | 7233 at X2104 | 7763 | 53 frames late |
| Bonus return to late side exit, X2979 | 7233 at X2104 | 7583 | 127 frames early |

These are lower bounds on arrival from the stated starts. They grant
instant 2.5 pixels per frame, full forward travel on each advance and
zero descent, loading or terrain cost. The late side exit at level-object
X2992 uses the ordinary side-exit engine. The main stream's late world-4
destination at X3040 is pointer 37/page 11, with no World 8 update.

The far vertical pipe starts at X3424. Both Small Mario foot probes can
match its `$10/$11` tiles from integer X3428–3436. Their low X bytes
`$64–$6c` select the middle slot for every defined warp group, giving
World 3, 5 or 7. The main room's warp actor is encoded at X2944, with a
normal scroll lock at X3136 and a warp selector writer at X3680.

| Area-pointer write in the bonus stream | Decoded destination |
| --- | --- |
| X1808 | 34/10, World 4-1 |
| X2320 | 65/8, main underground 4-2 |

E320 overwrote 47/0 with 66/8 on 7157 and latched the vertical pipe on
7158. It entered the bonus room on 7232 at X2072, camera X2048, with
scroll lock 1 and warp selector 0. On 7233 it selected 65/8 at enemy
offset 41. A return to main page 8 establishes a left camera boundary
of X2048, past the old source mouth. The return bounds grant the
largest stock entrance offset, 56 pixels, on the selector-update
frame itself. The bonus room has no warp actor or warp selector writer.

The three late bounds and the destinations leave zero qualifying
routes in scope. No controller input changed and no native pilot ran.
The result checks 185 decoded records and 1,455 archived FCEUX
observations.

Reproduce the tracked [evidence](evidence.json) from the repo root
with the verified local PRG0 and both archived replays.

```sh
experiment=experiments/E432-four-two-late-pipe-and-bonus-return
python3 -B "$experiment/late_pipes.py" | diff -u "$experiment/evidence.json" -
```
