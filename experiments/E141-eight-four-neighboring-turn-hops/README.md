# E141 · Test the neighboring 8-4 turnaround hops

R000 enters the water pipe on 16549, starts water control on
16719 and finishes on the displayed axe frame 17868. A real
latch by 16548 with the correct destination is the local gate.

E140's four-update A hold came within 1.375 pixels under the
relaxed return. A three-update hold can give one more ground
update to build leftward speed. A five-update hold keeps the
original larger arc while allowing a different camera crossing
or less rightward travel. E133 already varies direction on a
three-update hold from a single approach. This test includes
the wider outbound and grounded preparation states from E139.

Use E139's 128 observed prefixes through 16501 and its same six
ground preparations. Test fresh A holds of three and five
updates. For caches below 16, 16–24 and 25 or above, the
source vertical movement gives floor ages of 23/26/23 for
hold three and 26/28/26 for hold five. The launch update is
age zero. Independently try all four horizontal controller
masks during the jump and all eight Left, Right and B masks
after landing through 16532. Keep the best camera per exact
position and movement tuple, capped at the selection gate 3345.

Use the previously checked horizontal, camera and return
screen with its eight-pixel margin, at most one million
active states and 30 million transitions per landing group.
Replay the best eight distinct projected poses per group.
Compare actual destination 2/0, grounding, speed and force.
A real projected pass earns a separate return-jump comparison.
Any purported saving must survive the actual water transition
and full pinned FCEUX replay from power-on through the ending.

```sh
for hold in 3 5; do
  python3 experiments/E141-eight-four-neighboring-turn-hops/turn.py "$hold" screen
  python3 experiments/E141-eight-four-neighboring-turn-hops/turn.py "$hold" replay
done
```

Keep full trial output under ignored `local/experiments/E141/`.

## Observations and replay

The three- and five-update screens evaluate 22,437,468 and
17,049,048 transitions respectively. Neither group has a
projected pass. All 32 selected histories match their modeled
floor frame and terminal motion in native playback and load
actual destination 2/0.

The [best three-update hop](candidates/three-update.fm2) lands
on 16529 at X3447.8125 with raw −21. It recovers to X3443.3125
at raw −25 on 16532. Its projected X3406.375 on 16548 is
1.4375 pixels beyond the last legal entry position.

The strongest five-update setups match the original horizontal
pose on 16532 at X3443.25 and raw −26. The [selected changed
movie](candidates/five-update.fm2) leaves force 104 compared
with R000's 88. The projection reaches only X3405.875, a
shortfall of 0.9375 pixel even for the unchanged parent.
Neither arc earns an earlier-entry continuation.

Pinned FCEUX 2.8.0 matches all 32 full game RAM samples per
selected movie over 16501–16532 from power-on. No earlier
water arrival or displayed time was measured. [Hashes and
counts](evidence.json) identify the two selected replays.

```sh
for name in three-update five-update; do
  cp "experiments/E141-eight-four-neighboring-turn-hops/candidates/$name.fm2" "local/experiments/E141/$name.fm2"
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "local/experiments/E141/$name.fm2" \
    --out "local/experiments/E141/verify-$name-repeat" --start 16501 --end 16532
done
```
