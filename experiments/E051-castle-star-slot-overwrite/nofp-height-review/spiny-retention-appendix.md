# Spiny retention before the 4-1 castle

This is a source-only follow-up using retained R000 and unchanged donor observations. It executes zero new controller histories and zero emulator frames. The original three review files remain byte-identical; their hashes and all evidence sources are recorded in `spiny-retention-evidence.json`.

The final staircase is a one-sided reflector for each adjacent floor, not a demonstrated corral. A bounded slot-inventory diagnostic can measure the missing prerequisite, but simply waiting for four births does not establish that five occupied ordinary slots survive until `CastleObject` runs.

## Collision and landing facts

- `prg.asm:7260–7360`: an eligible empty ordinary slot starts a 128-update frenzy timer. A new egg copies Lakitu's X, starts eight pixels above it with vertical speed −3, and has horizontal speed zero. Player height below 44 or a nonzero Lakitu state prevents creation; the timer has already been set. Therefore the nominal 128-update birth sequence requires the creation conditions to remain valid.
- `prg.asm:11740–11825`: landing changes egg state 5 to normal state 0, gives speed +8 (0.5 pixels/update), and normally turns it toward Mario. An internal-counter residue of zero modulo eight retains the default right direction. `EnemyLanding` at 11904 rounds Y to a low nibble of eight and clears vertical motion. Landing height is determined by terrain, not another enemy.
- `prg.asm:10740–10898`: Spiny pairs are eligible for odd-counter enemy collision checks, provided their bounding boxes are onscreen. Both state 0 and egg state 5 take the ordinary branch, reversing both horizontal speeds and directions. An edge latch prevents continuous repeated turns while overlapping. This code adds no vertical support, separation correction, or stacking. A falling zero-speed egg can turn a moving Spiny without itself acquiring horizontal speed; this is a possible transient retention event, not a stable trap established by source alone.
- `prg.asm:11845–11891`: side checks use the facing probe at X+0 or X+16 and Y+20. Solid terrain reverses the enemy. The retained terrain has floor at Y208, and the first stair at X3328 starts at Y192. A floor Spiny at Y184 therefore turns near integer X3312. There is no opposing wall between X3184 and X3311. Above-floor stair tops rise every 16 pixels through X3440; the plateau ends after X3471, followed by open floor at X3472.
- `prg.asm:10168–10217`: the left erase boundary for Spiny ID 18 and Lakitu ID 17 is **camera − 72**, because the preceding comparison with Piranha ID 13 leaves carry set. At camera 3338, each must have integer X at least 3266 when this check runs. A generic camera−73 bound does not apply to these two IDs.

## R000 ground stop: the missing transfer prerequisite

The retained first egg is born at frame 5265, X3268/Y32, and lands at 5363, X3269/Y184. R000 reaches the proposed earlier stop frame 5285 at X3258.0625/Y176, raw speed 40, force 156, camera 3146. On the unchanged run, EndFrenzy has put Lakitu in state 1 by 5309; the castle star first appears at 5362, camera 3338. The first Spiny is erased at 5364 and Lakitu at 5381.

For an illustrative stopped approach near Mario X3278/camera 3166, the nominal births after the existing egg are 5393, 5521, and 5649. If the first Spiny receives no new enemy collision, it walks from about X3269 to the X3312 stair face, turns around about 5449, and reaches roughly X3212 by the fourth birth. This is arithmetic for the isolated path, not a replay of a waiting policy. Mario also needs to avoid the falling egg near the stop.

Advancing the camera from about 3166 to 3338 costs at least about 69 updates at the ordinary 2.5-pixel maximum. A Spiny starting that advance near X3212 cannot reach the required X3266 even if it could walk right for the whole interval. As rough census thresholds, a continuously right-moving Spiny needs resume X around 3231.5 or later; a continuously left-moving one needs around 3300.5 or later. Fractional alignment, startup acceleration, collisions and the exact parser phase still require observation. The useful check is therefore all five slots **at castle creation**, not only at the waiting point.

## Donor upper-stair stop: a safer diagnostic parent

The authoritative FCEUX donor trace at frame 7469 has Mario X3416.5/Y64, grounded, camera 3177, raw speed 24, with FrenzyEnemyTimer 27. Slot1 is Lakitu at X3480.0625/Y40 in state 0. Two floor Spinies are already present: slot 0 at X3298.5 and slot 3 at X3160, both Y184 and moving right at raw speed 8. At 7473 Mario is X3422.5/Y64 and camera 3183; the timer is 23.

Stopping here can keep Mario above the floor enemies and begins with two Spinies already present. It does not supply a proved pack: the leading floor Spiny reaches the left stair face, turns toward the trailing one, and their ordinary collision reverses both directions rather than retaining both. New eggs whose X lies on the staircase can land higher. Eggs beyond X3471 land on the right floor; a left-moving grounded Spiny there turns at the staircase's right face, and can subsequently escape to the right. Actual birth X, landing height, directions, onscreen eligibility and slot survival are the informative missing observations.

`AreaFrenzy` (3160–3173) queues the stop object, and `ChkEnemyFrenzy` (6843–6853) handles that queue before the ordinary slot 5 restriction. Five occupied ordinary slots do not by themselves prevent EndFrenzy from being processed in an available special slot. `EndFrenzy` (7874–7891) marks Lakitu state 1; `MoveLakitu` (9062–9099) then sends it left at one pixel/update and stops Spiny generation. Its X when the camera passes the stop trigger is another required retention gate.

The donor upper-stair state is more credible for a small diagnostic than a ground wait, because Mario has a safer standing height and two occupied Spiny slots already exist. No particular mask sequence, four-Spiny formation, castle overwrite, or timing improvement is established here. A long delayed diagnostic would test reachability only; it cannot inherit the conditional 32-frame ending budget as a timing claim.

Evidence: `spiny-retention-evidence.json` contains ten exact R000 rows, 21 terrain columns and two complete donor RAM snapshots with source SHA256 hashes. Its SHA256 is `b16a324ce23b4b58145acd8ee8e046c45ef25cd449ce3109f23e1028565b0a46`.
