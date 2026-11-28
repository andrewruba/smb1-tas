# E250 — Prepare the 8-4 water-pipe turn from two archived approaches

R000 enters the water pipe on 16549 and starts playable water on 16719.
The target is a correct entry by 16548 and playable water by 16718,
followed by an original-start displayed axe before 17,868.

## Starting state and hypothesis

E247 varied inputs from the E241 published turn. It reached loaded ground
on 16530 at X3450.25 and raw speed −22. For the shifted R000 return, Mario
needs an earlier running jump far enough west to clear the pipe's east
face while still reaching the mouth on 16548. The camera must first
reach X3345 and select destination 2/0.

The E066 `late-water-repair.fm2` and E185 `c5-b16492-s3x1` approaches
first reach Y128 ground on 16506 at X3454.3125 and X3454.25, respectively.
Both have raw and cached speed 16 to the right with left facing. Their
acceleration force differs (128 and 208). Both reach X3456 on 16508,
5/8 pixel east of the E241 route at that update. Their higher rightward
speed may cost the same time on the turn. Test whether grounded
friction or the launch direction preserves enough of the lead while
meeting the camera and return geometry.

Use the tracked [E066 movie](../E066-pipe-top-turn/candidates/late-water-repair.fm2).
Recreate the E185 movie from E066's tracked `early-floor-turn.fm2` by
assigning B on 16481–16485 and 16495 and Left+B on 16492–16494.
Check both movie hashes, replay from power-on in pinned NTSC/original-PPU
FCEUX, and confirm the ground poses, the released A state and side mask.
The ROM and emulator are pinned by [toolchain.json](../../toolchain.json).

## Bounded movement and gameplay comparison

Branch after 16506. Enumerate every grounded Left/Right/B mask and
the four airborne horizontal masks for the following jumps. The
E246 checked vertical step gives the indicated landing delays.

| Launch | A updates | Cached speed | Updates to landing after takeoff |
| --- | ---: | ---: | ---: |
| 16508–16510 | 1 | 0–15 | 20 |
| 16508 | 2 | 0–15 | 22 |
| 16507 | 1 | 16–24 | 23 |

In the verified disassembly,
`PlayerPhysicsSub` chooses the jump class using cached horizontal speed,
`ImposeFriction` uses facing and fractional force, and `ScrollHandler`
uses rightward displacement and screen position. Reuse E247's checks
against exact FCEUX movement and camera observations. Omit routes
outside the flat part of the room. The initial one-update slow-jump
screen uses X3452 on 16530 as a deliberately favorable westward cut.
The expanded screen uses X3460 to retain informative late landings
for replay as well as potentially useful ones.

Test all retained loaded floors on 16530 against the original R000
return shifted one update earlier. Cap each root and launch group at
20 million advances and 400,000 poses per update. Replay up to eight
leaders per group, including the best shifted returns and distinct
western or faster floors, in the bounded native harness. If a leading
floor can enter the mouth under E246's relaxed travel bound, also vary
ground steering, the timing and duration of the return A press, air
steering and Down independently with the E246 checked pipe model. Cap
that comparison at six million advances and 260,000 poses. Replay its
leaders in the same harness. Keep all added inputs after 16506 and
preserve the original command and controller 2 rows.

Read the actual latch, destination and playable-water event through
16725. Verify the best live paths for each archived prefix from
power-on in pinned FCEUX. For an earlier water arrival, retime the
suffix and check the displayed axe and later ending against E001.
Keep full trial artifacts in ignored `local/experiments/E250/`.

```sh
export QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy
python3 -B experiments/E250-eight-four-archived-turn-roots/archived_turn.py anchors
python3 -B experiments/E250-eight-four-archived-turn-roots/archived_turn.py screen
python3 -B experiments/E250-eight-four-archived-turn-roots/archived_turn.py replay
python3 -B experiments/E250-eight-four-archived-turn-roots/archived_turn.py pin
python3 -B experiments/E250-eight-four-archived-turn-roots/archived_turn.py report \
  | diff -u experiments/E250-eight-four-archived-turn-roots/evidence.json -
```

## Verified results

Pinned FCEUX reproduced both archived ground states from power-on. The
initial six groups stop at 19,140 modeled advances with no loaded floor
at or west of X3452 on 16530. The ten expanded groups complete 1,394,774
advances and compare 41,821 loaded-floor states across the groups. None
qualifies for the shifted return, and none of the 22 selected distinct
floor states passes the relaxed travel bound for independent return steering.

All 31 changed native histories match the predicted position at the
landing and return checkpoints. The earliest tested water selection is
16509. None reaches the pipe-entry event by 16561 or starts playable
water by 16725. Pinned FCEUX matches all 2,048 RAM bytes on all 24 sampled
updates for each selected movie.

| Archived root | Best floor on 16530 | Raw speed on 16530 | Position with Down on 16548 |
| --- | ---: | ---: | --- |
| [E066](candidates/e066-closest.fm2) | 3452.375 | −20 | X3425.875/Y89 |
| [E185](candidates/e185-closest.fm2) | 3452.75 | −19 | X3426.3125/Y89 |

E247 reached X3450.25 with raw speed −22 on the same frame and also
selected water on 16509. The archived approaches select water six
frames before R000, while their strongest returning floors are farther
east and slower to the left than E247's.
The result covers these two exact grounded starts and the listed jump
classes. No earlier water arrival, full-run replay, or promotion followed.
[Compact evidence](evidence.json) · [Result rows](results.csv)
