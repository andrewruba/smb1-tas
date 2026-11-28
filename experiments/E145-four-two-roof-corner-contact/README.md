# E145 · Carry a corner correction into the 4-2 roof fall

E122 enters the World 8 pipe on 7711 and starts playable 8-1
on 7933. A pipe latch on or before 7710 may reach the 7912
boundary. The actual split and the full displayed axe endpoint
are the timing scores.

E131 rejects side and invalid-foot contacts during the roof
fall. E118 verifies that a pair of invalid-foot responses can
move Mario west to X954.9375 while Y is still 47. Returning
to Left immediately hit the roof's side, ejecting him east
again. A no-jump run-off could permit the same westward
responses earlier. Holding a small rightward speed through
the Y48–55 side checks could preserve the westward position
until the left probe clears at Y56.

Use the 912 changed E132 controller prefixes at their first
roof departure. Keep their already observed force, speed and
direction. Test all four horizontal masks each update until
Y56, including paths that touch the roof while falling. Use
the original `DoFootCheck` and `ImpedePlayerMove` order, and
apply the preceding collision bits during friction. End an
arm that lands back on the roof. Below the roof use continuous
Left to the first Y128 support or the 7662 horizon. The model
does not cover jumping off a second roof landing or a lower
route that misses the right-pipe support.

Verify the source calculation against the pinned E122 clean
fall and the exact E118 correction sequence before ranking.
Allow at most one million states per update and 30 million
modeled advances. Keep the best 16 distinct contact paths
and eight clean comparisons for native replay. The relaxed
mouth deadline is X812.9375 on 7710, with at most two raw
units of extra leftward speed per update and cap 40.
Native confirmation of an eligible pose earns a separately
defined pipe return and original-start pinned FCEUX replay.

```sh
python3 experiments/E145-four-two-roof-corner-contact/corner.py screen
python3 experiments/E145-four-two-roof-corner-contact/corner.py replay
```

Keep bulk observations under ignored `local/experiments/E145/`.
