# E093 — Advance the 8-4 fish-room pivot by one update

R000 enters the water pipe on 16549, begins playable water on 16719
and finishes in 17868 displayed frames. E092 gives Mario a better
leftward position and a running floor launch on 16534. The ordinary
arc from that frame still reaches Y88 on 16542, one update too late
to clear the pipe side at running speed for an entry by 16548.

The E092 movie first loads the required destination 2/0 on 16510.
On 16509 Mario is at X3456.6875/Y128 with cached right speed 11.
The same Left+Right preparation one update earlier keeps too much
right speed because `GetPlayerAnimSpeed` only resets the skid below
11. The E063 re-cross verifies another path to the same destination.
It lands on the lower floor three frames earlier, skids left across
X3456 on 16510, and advances the camera to 3345 when it crosses back
on 16512. It need not reach X3457. The measured two routes make this
a question of both the camera step and the acceleration state.

`ImposeFriction` carries the fractional remainder even at the speed
cap. `X_Physics` uses the previous facing and direction for its
acceleration multiplier. `ScrollHandler` can increment the camera
when Mario re-crosses an integer pixel after retreating. Test the
ordering with different force, brake, and preparation inputs on the
two outbound arcs. A first hop on 16511 or earlier could put Mario on
the floor on 16531, leaving a grounded running boost on 16532 and a
high return jump on 16533. Both floor contact and the required
leftward alignment must be measured.

## Fixed search

Replay the exact E092 `pivot.fm2` and E063 `early-skid-recross.fm2`
through 16474 in the original NES game. Both movies and the ROM are
pinned. Use Right+B until braking on 16491–16494. Omit Right from
the first 0–16 of the updates starting at 16475, preserving A from
the parent. From the brake onward use Left+B, preserving A up to the
turn preparation. Test fresh one-update jumps on 16509–16512 with
these preparation and jump pairs:

- Left+Right then Left+B+A.
- Right+B then Left+B+A.
- Left+Right+B then Right+B+A to try the E063 positive re-cross.

The original A hold before the new jump is preserved where it exists.
Hold Left+B after that jump through frame 16534. Preserve the second
controller, the original commands, and all rows outside the window.
The generator retains 815 changed E092 histories and 816 changed
E063 histories. The batches allow at most 131,048 native updates
including the parent controls and restoration checks.

Record the water destination load, grounded leftward turn and first
loaded ground at raw left speed at least 25. Compare every pose from
16508–16512 and 16529–16534. Screen for a viable new return with
loaded ground at Y128 by 16532 with speed at least 25 and enough left
position to clear the east wall. A qualifying root earns a separate
return trial through playable water. Use pinned FCEUX from the
original start for any measured timing gain and verify the displayed
axe endpoint and ending before promotion.

```sh
python3 experiments/E093-eight-four-earlier-pivot/phase.py --check
python3 experiments/E093-eight-four-earlier-pivot/phase.py e092
python3 experiments/E093-eight-four-earlier-pivot/phase.py e063
```

Generated configurations and full emulator observations are local-only
under `local/experiments/E093/`.
