# E214 · Jump from the lower floor before the 4-2 camera hold ends

E122 enters the correct source pipe on 7161 and the World 8 pipe
on 7711. A correct source latch on 7160 can test the conditional
7710 World 8 pipe cutoff and playable 8-1 on 7912. The actual
playable split and calibrated displayed axe decide any time gain.

## Starting state and hypothesis

E195 follows the T-shaped brick strip at X864. Its best saved
input reaches X876.75 at camera 745 on 6963, the last held
update. It needs one quarter pixel to set 132 integer camera
pixels. E151 has a later last correction and E154 and E178
retain different positions, camera or horizontal remainders.
E195 independently varied five side-contact inputs or five
lower-floor inputs while holding B. It did not try a fresh
jump from the lower ground while the camera was still held.

In `CheckForJumping` a fresh A edge can keep Mario facing
left or both directions during `LRAir` after the jump.
`X_Physics` can then use doubled friction with Right for
several consecutive updates. On the floor `OnGroundStateSub`
instead writes a new facing. There is a trade-off because
the lower cached speed can give the jump a walking cap.
Independently changing post-correction air steering also
changes the force byte inherited by the floor. The typical
hold is still too low to contact the brick above Mario
during the first four jump updates. The floor and clear
height bands come from the measured columns and pinned
traces.

## Finite comparison

From the saved E195 native side phases retain distinct
forward contacts on 6948 at Y134, along with the E151 contact
on 6949 and the E154 and E178 contacts on 6948. Use only exact
original-start movie prefixes. Validate the horizontal and
camera hold recurrence on the pinned unmodified continuations
from the last side correction through the last held update.
The first floor contact comes 11 updates after each selected
Y134 sample. First-air steering keeps A released. Once on
the floor compare all effective Left, Right, Up, Down and B
classes. A single fresh A can begin on any held ground
update. Release A afterward. The remaining window is too
short for a second floor landing.

Carry the highest X for each exact horizontal state, camera
and remaining timer at the same update, retaining the source
history. Keep jump and no-jump branches separate. Allow at
most 12 million transitions and 120,000 states per layer.
Score the position and integer separation on the last update
with timer 1. Also require the generous ordinary running
projection to reach X911.625 by 6982. A passing class earns
real playback and a separately defined carry to the correct
source pipe. Verify one distinct useful movement result in
pinned FCEUX from power-on. Observed routes are controller-only.

```sh
python3 experiments/E214-four-two-held-camera-hop/hold.py check
python3 experiments/E214-four-two-held-camera-hop/hold.py screen
python3 experiments/E214-four-two-held-camera-hop/hold.py export
```

Keep complete arithmetic logs and unselected movies under
ignored `local/experiments/E214/`.
