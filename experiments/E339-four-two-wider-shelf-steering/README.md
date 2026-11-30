# E339 · Extend independent steering at the first 4-2 shelf

E311 reaches X563.5 with raw speed 40 and 132 camera pixels on 6843,
takes the correct source pipe on 7161 and the World 8 pipe on 7711,
and ties playable 8-1 on 7933. E332 bounds the earlier pipe approach
at 5/8 pixel short, giving the first shelf a screen of X564.125 with
the same speed and camera gap. The timed goal is source pipe 47/0 by
7160 with the destination preserved through descent, World 8 pipe by
7710 and earlier playable 8-1, followed by the calibrated run finish.

## Starting states and hypothesis

Start from the three E333 original-start pinned movies after frame 6796
and the eleven verified native original-start E316 corner variants at
that frame. Check the recorded ROM, emulator, movie and trace hashes,
and replay any selected changed inputs from their original starts.
E316 separates X479.5625 at raw zero from X478.625 at raw +1, with
several running force phases on each side of the extra correction.
E333 searched four independent steering updates from three of the
possible floors. With a different incoming remainder or a later
steering choice, a zero-speed update could gain a camera correction
without costing a whole acceleration update. The relevant order is
ground input filtering, `PlayerPhysicsSub`, `LRAir` or ground skid,
`ScrollHandler`, and then `ImpedePlayerMove` in the verified PRG0 code.

## Bounds

Reuse E333's terrain and camera model and require its inherited pinned
controls to agree at each update. Compare the recorded E316 launch
samples to the same model before relying on that extra root family.
Check each distinct floor separately. Vary directions and B through
6802, including the effective grounded Up/Down filter classes and
simultaneous directions. Allow one fresh jump on 6797–6802 with a
continuous one-to-four-update A hold. After 6802 use Right+B or B
alone through the first clear Y112 shelf or 6820, with at most two
coasts. Stop a history if it leaves the checked model terrain. Retain
distinct movement, contact, vertical, camera and timer states. Allow
up to 400,000 distinct states per layer and 60 million modeled advances.
Report any arm that hits the limit separately.

For open Y112 shelf states, test both the 6843 pace envelope and the
possible camera separation before the current hold expires. Give the
strongest joint poses an exact ordinary horizontal bound using E200.
Check up to 32 distinct qualifying shelf poses and two million bound
advances. A late-state movement increase from a new terrain collision
is outside the ordinary envelope. Replay up to six new promising
support histories with original-date E311 inputs, support-relative
release, or sustained Right+B through 6843. Preserve both controller
ports and all movie commands. Independently pin up to two selected
outcomes. A measured qualifying carry earns a dedicated source and
split check. Keep trial dumps and unused exports in
`local/experiments/E339/`.

### Complete the capped positive-speed comparisons

The initial model reached its per-root advance limit for seven
raw +1 starts on 6816 or 6817. Repeat only those roots with a pace
prune after the independent steering window. From any current raw
speed, grant two raw units of acceleration per subsequent update
up to 40. Where that allowance is below a pixel, grant a full
eastward pixel instead. `ImpedePlayerMove` only adds that pixel at
nonpositive raw speed and resets it, so this grants at least the
progress of a modeled terrain correction as well as dry movement.
The bound gives the extra position through 6843 independently of
the camera and shelf. Discard a prefix only when even this grant
cannot reach X564.125. Keep a separate count for pruned states, with
up to five million advances and 400,000 states per repeated root.
