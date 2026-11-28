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
