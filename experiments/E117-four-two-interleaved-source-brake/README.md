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
