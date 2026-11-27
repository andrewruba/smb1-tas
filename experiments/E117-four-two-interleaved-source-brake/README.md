# E117 — Interleave the brake before the 4-2 source pipe

Parent record R000 starts playable 8-1 on 7933. E017 reaches the
correct 4-2 warp room on 7238 and enters the World 8 pipe on
7714. Under the same phase, a final entry by 7710 can catch the
earlier 8-1 boundary. This experiment checks for an earlier
source-pipe entry. An earlier warp room is an intermediate result.

E042's k2 coast-0 history is at X1331.6875/Y128, raw speed 40,
force 184, facing left, moving right, camera 1199 and pointer
47/0 on 7152. Follow it with Right on 7153, Right+B on 7154,
Left+B on 7155, Right+B on 7156, Left+Right+B on 7157, B on
7158–7161 and Down+B on 7162. The source calculation predicts
X1348.0, camera 1216 on 7161, then X1348.9375 and zero integer
scroll on 7162. A brake with a Right pulse between Left and
Left+Right is outside E042's contiguous brake family.

`ScrollHandler` reuses the saved movement during the vertical
descent. The target needs the mouth at X1348–1356, Y128, and
pointer 47/0 through the descent. Camera 1217 can make 66/8
eligible. Observe the actual pipe latch, camera, saved scroll,
pointer and first control in the loaded room.

## Bounded controller search

Use the tracked E042 k2 ledge movie. Restore Right on 7110–7140,
preserving A and B, to reproduce the exact coast-0 history through
7152. Check the generated prefix against the pinned archived
coast-0 movie when available. Use Right, Left, or neutral on
7153, and independently Right, Right+B, Left+B or B on
7154–7156. Use Left+Right+B on 7157. After that use B and a
two-update Down+B pulse beginning on 7161, 7162 or 7163.
Preserve original reset commands, controller 2 and all other
rows. This gives 576 changed histories and a parent restoration
check, ending on 7241.

The first launch stopped at V2 validation because the camera
range omitted its lower endpoint. The corrected preflight
validates the actual harness configuration. The input histories
and horizons are identical.

The model-derived sequence is one of the fixed cases. Verify a
correct earlier warp-room load from the original start in pinned
FCEUX. A successful early prefix earns a distinct continuation
through the actual playable 8-1 split. A full-run saving requires
verification at the displayed axe and later ending.

```sh
python3 experiments/E117-four-two-interleaved-source-brake/scout.py --check
python3 experiments/E117-four-two-interleaved-source-brake/scout.py
```

Large trial dumps and unselected movies stay under `local/experiments/E117/`.

## Source result and verified continuation start

Two histories latch on 7162 with camera 1216 and zero scroll and
reach playable warp-room control on 7237. The selected
[original-start movie](candidates/earlier-source-pipe.fm2) matches
the source prediction. Pinned FCEUX confirms that all 48 descent
states through 7209 retain pointer 47/0, camera 1216 and zero
saved scroll. It agrees with all 2 KiB of internal RAM on the 48
overlapping native samples. The source result saves one local
frame relative to E017.

## Carry the gain to the World 8 pipe

Use the verified E117 source history through 7237. Copy controller 1
from either the E017 warp-room route one update earlier or the
E094 roof drop one update earlier through its measured pipe-top
landing. For the E094 drop, start E017's fast leftward recovery on
the next update, copying its remaining inputs two updates earlier.
Keep the E117 commands, controller 2 and later 8-1 inputs. These
are two fixed retimed controls.

From each composed movie after 7684, hold Left+B until a fresh A
on 7686–7691, then hold A for one to three updates with
either Left or neutral. Release to neutral, and pulse Down on
one of 7710–7714. Use neutral for the other updates through 7715.
Each batch contains 180 changed histories plus the composed
parent and a restored control. End on 7940. Compare the World 8
latch and playable 8-1, including the actual intermission phase.
Independently replay the fastest valid continuation through the
calibrated displayed axe and the ending in pinned FCEUX.

```sh
python3 experiments/E117-four-two-interleaved-source-brake/continuation.py standard --check
python3 experiments/E117-four-two-interleaved-source-brake/continuation.py drop --check
python3 experiments/E117-four-two-interleaved-source-brake/continuation.py standard
python3 experiments/E117-four-two-interleaved-source-brake/continuation.py drop
```

## World 8 pipe result and full-run continuation

The standard retiming enters the final pipe on 7713. The roof drop
enters on 7712 at X812.75/Y128 with raw leftward speed 40 and
destination 48/0. The earliest playable 8-1 observation in both
batches is 7933. Entries on 7712 leave two updates to the
conditional 7710 gate.

The first pinned replay of the roof-drop composition confirms 7712
and 7933. The inherited controller 1 rows diverge at the 8-1 start
and Mario dies on 8172. Test one full continuation using R000's
controller 1 rows from 7716 through the end of the movie, preserving
the roof-drop inputs, movie commands and controller 2 rows. Replay
from power-on through the displayed axe endpoint and ending.

```sh
python3 experiments/E117-four-two-interleaved-source-brake/continuation.py drop --export-full local/experiments/E117/repaired-drop.fm2
```

The restored drop replay matches R000's player position through 8026.
On 8027 it rises from Y169 to Y165 while R000 descends to Y173.
It survives longer than the inherited replay but dies on 9105.
The [E042 suffix review](../E042-top-clip-force-phase/finish2/README.md)
records the same first Y difference after a 7714 warp entry. One
possibility is that the alternate transition shifts the update phase of
the first 8-1 stomp. Test the same R000 continuation with the standard
7713 pipe entry, one frame earlier than E017, to see whether it restores
the original 8-1 trajectory. Make no other controller edits.

```sh
python3 experiments/E117-four-two-interleaved-source-brake/continuation.py standard --export-full local/experiments/E117/repaired-standard.fm2
```

## Verified results

| Movie | 4-2 source pipe | Warp room playable | World 8 pipe | 8-1 playable | Displayed axe |
| --- | ---: | ---: | ---: | ---: | ---: |
| R000 | 7172 | 7247 | 7723 | 7933 | 17,868 |
| E017 retimed | 7163 | 7238 | 7714 | 7933 | — |
| [E117 roof drop](candidates/earlier-world-eight-pipe.fm2) | 7162 | 7237 | 7712 | 7933 | — |
| [E117 standard return](candidates/verified-standard-return.fm2) | 7162 | 7237 | 7713 | 7933 | 17,868 |

Both E117 continuations were replayed from power-on in pinned FCEUX 2.8.0.
The verified standard return reaches the internal axe event on 17,867,
shows the calibrated single-frame sprite disappearance on 17,868 and
reaches the ending on 18,757. Its Y trajectory agrees with R000 at the
first divergent drop-route rebound on 8027. The native standard and drop
controls respectively report internal frame counters 170 and 171 at
8-1 control. The evidence is consistent with a shifted enemy update phase.

The source scout tested 576 changed histories. The standard-return batch
tested 180, with 22 changed valid latches on 7713 and 24 on 7714. The
roof-drop batch tested 180, with 14 changed valid latches on 7712, 28 on
7713 and 30 on 7714. All of these correct final-pipe latches led to
playable 8-1 on 7933. The route needs two more pipe-entry updates to
test the earlier intermission boundary.

[`catalog.py`](catalog.py) verifies the [compact evidence](evidence.json)
against the local native logs, pinned timing measurements and selected
movies. Full traces, timing images and the first unsuccessful continuation
remain under `local/experiments/E117/`.
