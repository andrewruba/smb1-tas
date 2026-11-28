# E204 · Carry an earlier acceleration phase into the 4-2 clip

R000 finishes in 17,868 displayed frames. E122 latches the correct
source pipe on 7161 and the World 8 pipe on 7711. Moving the correct
source latch to 7160 can test the estimated 7710 World 8 pipe cutoff.
Playable 8-1 timing and the original-start displayed axe and ending
determine any verified saving.

## Starting state and hypothesis

E200's verified exit reaches X496/Y112 on 6814 with 132 integer
camera pixels, raw speed 24, and acceleration remainder 112.
The relaxed pace bound from it is X563.25 on 6843, 7/8 pixel
short of the later ordinary approach requirement.

E137 allowed all initial remainder values in its arithmetic for
the fixed-height 6773 approach. Its upper contact bound ties the
wider E122 route. Several forces reach that position. E200 stepped
through a range of exit inputs on two measured contact forces.
Combine that exit test with new controller-reachable phases before
the first contact. The documented dry-air neutral branch skips
horizontal friction, and the running cap discards extra integer
speed while preserving the updated remainder.

In E121's pinned opening observation, updates 6648–6678 use
rightward speed 40 in air with Mario facing left and moving
right. Right advances the remainder by 456 modulo 256. On
6720, Mario is airborne and faces right while moving right at
40, so Right advances the remainder by 228. Those phase changes
combine to predict 64 remainders before the final grounded
preparation on 6772. That preparation may lower speed for
some phases. The wider E122 movie follows the same controller
path over these windows, and the exact position, phase, and
collision results will be observed on its own playback.

## Bounded NES controller comparison

Start after 6647 of the original-start wider E122 movie.
Remove only Right from zero to 31 consecutive updates ending
on 6678, and independently remove Right on 6720 or keep it.
Preserve A, B, all other controller inputs, and original
commands. Keep the original approach and contact inputs.
There are 63 changed histories plus a direct and restored
control through 6796, at most 16,332 native advances. Record
running pose on 6771–6772, first contact on 6789, and the
deep support on 6796.

Retain at most 12 distinct grounded Y128 states on 6796 with
X at least 479.375, camera at or west of 362, zero raw speed
and the left collision bit clear. Deduplicate exact X, camera,
side mask and timer, vertical state, and horizontal movement
fields. Rank by X and keep different forces. For each
retained input history, reuse the E200 pad choices for fresh
A on 6797 or 6798, with A held one or two updates and every
horizontal direction independently on each preparation and
each of the first two jump updates. Then use Right+B through
6820. This is at most 160 changes per seed and 128,208 native
advances across all 12 starts, including direct/restored
controls. Compare actual Y112 support and camera separation.

Use E200's verified horizontal model from each distinct live
support with enough remaining held-camera progress for
separation 132 and optimistic pace for X564.125 on 6843.
Limit it to 100,000 states per layer and two million total
transitions. Ground or air can be selected without requiring
the corresponding geometry. Confirm the best distinct
support in pinned FCEUX from power-on. Only a passing pace
bound earns separately specified playable 4-2 continuation
and an actual early Down test.

```sh
python3 experiments/E204-four-two-preclip-force/phase.py check
python3 experiments/E204-four-two-preclip-force/phase.py phase
python3 experiments/E204-four-two-preclip-force/phase.py exit
python3 experiments/E204-four-two-preclip-force/phase.py bound
```

Keep generated configs, bulk traces, and unselected movies
under ignored `local/experiments/E204/`.

## Verified result

All 63 changed preparation histories complete. The field
before the 6772 grounded preparation takes all 64 expected
remainder values. Eight histories, including the parent,
reach the deep floor on 6796 at the same X479.5625, camera
361 and zero speed, with remainders from 112 through 140
in steps of four. All eight exit batches finish, testing
1,280 changed controller histories.

Ten distinct upper supports meet the coarse camera and
pace screen. E200's relaxed model agrees with all 29
checked control updates and evaluates 503,972 transitions.
The best new [prepared clip exit](candidates/prepared-clip-exit.fm2)
reaches the same X496/Y112 on 6814 as E200, with force 112,
raw speed 24, and separation 132. Its projected X563.25 on
6843 still misses the necessary approach by **7/8 pixel**.
Lower initial phases change the recovery remainder without
improving the position bound. This closes the tested phase
combination on the fixed E122 contact geometry.

Pinned FCEUX confirms the changed preparation and exit from
power-on, matching 28 full game RAM observations. No tested
support earns a new pipe or playable split comparison.
See the [compact evidence](evidence.json).

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E204-four-two-preclip-force/candidates/prepared-clip-exit.fm2 \
  --out local/experiments/E204/fceux-prepared-clip-exit-001 --start 6771 --end 6820
python3 experiments/E204-four-two-preclip-force/catalog.py \
  | diff -u experiments/E204-four-two-preclip-force/evidence.json -
```
