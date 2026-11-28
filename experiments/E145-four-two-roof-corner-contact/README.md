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

## Observations and replay

The source calculation matches 28 clean updates and six
correction updates in the pinned controls. The new search
evaluates 7,630,762 advances from the 912 observed departures.
It reaches 91,034 distinct supports, including 352 with an
intervening contact. None passes the optimistic mouth gate.
All 24 native replays match modeled landing frame, exact X,
raw speed and force.

The [best contact branch](candidates/contact-drop.fm2) hits the
roof's side on 7640 at Y48, gets pushed east to X958.875 and
loses horizontal speed. It lands on 7660 at X940.625/Y128
with raw −24. Its projected X819.125 on 7710 misses the mouth
by 6.1875 pixels. The [best clear branch](candidates/clear-drop.fm2)
lands on 7659 at X937.75/Y128 with raw −24, matching E131's
position and speed. Even the relaxed return reaches only
X813.75, **13/16 pixel east** of the latest eligible X.

Pinned FCEUX 2.8.0 matches all 34 full game RAM observations
in each selected replay from power-on. No branch qualified
for a pipe-return trial or a run timing check. The [evidence
file](evidence.json) records the model and replay hashes.

```sh
for name in contact-drop clear-drop; do
  cp "experiments/E145-four-two-roof-corner-contact/candidates/$name.fm2" "local/experiments/E145/$name.fm2"
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "local/experiments/E145/$name.fm2" \
    --out "local/experiments/E145/verify-$name-repeat" --start 7629 --end 7662
done
```
