# E077 · Rebound from the 4-2 source pipe's lower edge

Parent R000 finishes at 17,868 displayed frames and starts playable 8-1
on 7933. E017's fastest complete local route enters the underground
source pipe on 7163 and starts the warp room on 7238. With that route's
warp room and loading phase, a source entry by 7159 could put the final
pipe at or before 7710 and move the playable 8-1 boundary to 7912.
Section entry and a calibrated original-start finish decide the result.

## Evidence and hypothesis

E071's alternative route is 44 pixels ahead of R000 at 7045. At the
last pipe the ordinary top approach reaches X1338.4375/Y128 with
camera1216 on 7147. The next integer scroll moves camera past the
wrong-destination threshold. The correct pointer, 47/0, is still visible
on 7148 due to parser phase, but changes to 66/8 on 7149. A Piranha Plant
at X1352 is also in the way. A quick Down pulse needs both pipe-mouth
tiles, implying integer X1348–1356, and the destination can still change
during the animation.

Three alternative E071 approaches reach the lower west lip on 7145 at
X1332.4375 with no raw horizontal speed, camera1211, `SideCollisionTimer=16`,
and pointer47/0. One already stands at Y144. The other two are descending
at Y136 and Y142. These were observed under sustained Right+B. A leftward
input can instead make an invalid-height foot collision eject to the
right, and a fresh A can use a temporary grounded flag on the lower edge.
Rising small Mario skips the foot landing branch, so a short rebound and
horizontal motion may reach the top while the camera stays behind. The
lower lip is a different route from walking straight across the mouth
or changing the preceding jump over the tall pipe. Exact inward
corrections, start height, plant clearance and timing require replay.

Read `LandPlyr`, `DoPlayerSideCheck`, `ImpedePlayerMove`,
`CheckForJumping`, `ScrollHandler`, `HandlePipeEntry` and `ParseRow0e` in the
pinned `prg.asm`. E042 separately measured body footholds and sustained
rightward corrections on the *upstream* pipe at X1152. No progress from
that upstream trial is assigned to the source pipe.

## Frozen geometry search

Each seed replays its complete original-start movie through 7145.

| Seed | E071 trial in the ignored tall-pipe batch | Y / pose after 7145 |
| --- | --- | --- |
| `body` | `j7096-h16-prep0` | 144 / grounded |
| `lower` | `j7095-h14-prep0` | 136 / falling |
| `descending` | `j7097-h16-prep0` | 142 / jumping, moving down |

- Fresh rebound on 7146–7153. Before the jump use B-only, one Left+B
  followed by B-only, one Left+Right+B followed by B-only, or continuous
  Left+B. A 7146 jump has only one empty preparation.
- On the jump, use Right+B+A, Left+Right+B+A, or Left+B+A. Hold A for 1, 4
  or 7 updates with that direction mask. After releasing A, continue with
  Right+B or B-only through 7175. Preserve all original controller rows
  outside these windows and retain opposite directions exactly.
- Each seed has 522 changed entries covering 504 distinct histories. A
  one-update Left preparation repeats the same 18 entries as held Left.
  With two controls, the cap is 22,865 frame advances per seed and 68,595
  across three jobs.

Record accepted rebound, any interior Y144 support at integer X≥1340,
and grounded mouth alignment at X1348–1356/Y128 while pointer47/0 and camera
≤1216. Record position, per-update displacement and actual state before
selecting a separate Down schedule. The geometry screen ends before the
warp room and makes no timing claim on its own. A competitive alignment
earns a separate sampled Down-entry and warp-room continuation.

```sh
python3 experiments/E077-four-two-source-pipe-foothold/rebound.py
python3 scripts/try_inputs_v3.py --config local/experiments/E077/generated/rebound.json \
  --movie local/experiments/E071/tall-pipe-001/candidates/j7096-h16-prep0.fm2 \
  --out local/experiments/E077/body-001
```

Run the same config for `lower-001` and `descending-001` with their
respective parent paths. [Definition pins](definition.json) identify the
exact inputs and source. All generated configs and exhaustive traces stay
in ignored `local/experiments/E077/`.

## Results

All three native batches completed with 1,566 changed entries (1,512 distinct
movies), three restoration controls, and 68,595 emulator updates. The traces
logged 414 accepted rebounds in 378 distinct movies. No change produced the
interior Y144 support at X≥1340 or the grounded X1348–1356/Y128 mouth alignment
with destination 47/0 and camera ≤1216.

| Seed | Accepted rebounds | Furthest live 47/0 pose at 7159 | Furthest grounded Y128 pose with 47/0 and camera ≤1216 through 7175 |
| --- | ---: | --- | --- |
| `body` | 162 | X1338.1875/Y122 | X1342.75 at 7166 |
| `lower` | 126 | X1334.5/Y108, 113, or 120 | X1342.9375 at 7170 |
| `descending` | 126 | X1335.3125/Y122 | X1341.75 at 7167 |

The leading deadline pose (`body-001`, `j7147-both-both-h1-right`) still
needed 9.8125 pixels to reach X1348 and was descending with raw Y speed +1.
It held camera X1211, side-collision timer 2 and interval timer 17.
The longest airborne approach (`body-001`, `j7147-both-right-h7-right`)
retained 47/0 at X1346.8125/Y114 on 7167 with camera X1217. On the next
frame it crossed X1348.3125/Y117 with camera X1219 and destination 66/8.
The closest correct-destination grounded approach (`lower-001`,
`j7148-left-both-h1-right`) landed at X1337.1875/Y128 on 7164 with
camera X1211. It reached X1342.9375 on 7170, 5.0625 pixels short of the
mouth and already eleven frames beyond the conditional gate.

The tested rebounds produced a top landing west of the qualifying alignment.
No candidate qualified for a Down-entry continuation, so the batches did
not measure a new warp-room entry, playable 8-1 arrival or full-run timing.
The conclusion is limited to the three E071 seeds and the fixed input
families above. The named trial movies and observer data are local-only
under `local/experiments/E077/{body,lower,descending}-001/`.
