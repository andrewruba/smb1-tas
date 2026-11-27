# E118 · Turn inward during the 4-2 warp roof drop

R000 remains the parent record at 17,868 displayed frames. The
[E117 roof drop](../E117-four-two-interleaved-source-brake/candidates/earlier-world-eight-pipe.fm2)
enters the World 8 pipe on 7712 and starts 8-1 on 7933. A pipe
entry by 7710 may reach playable 8-1 on 7912. Score the actual
playable split and verify any timing gain from power-on in pinned
FCEUX through the displayed axe and ending.

## Corner contact and bounded route search

Replay E117 through 7597 at X882.0625/Y32, raw speed 40, force
72 and camera on the normal warp-room route. E117 is at
X958.4375/Y56, raw speed −5 on 7642 and lands on pipe support
on 7660 at X937.75/Y128, raw speed −24. Its actual position on
7710 is X817.75/Y121. Pipe entry needs both feet at the
mouth and grounded Y128 on the Down input.

`ChkMoveDir` updates moving direction from raw X speed before
`PlayerBGCollision`. `DoFootCheck` uses that direction for the
one-pixel correction when a descending foot meets the roof with
the Y low nibble at least five. In this range the left foot at
X+3 overlaps the roof at integer X≤956 and Y37–47. An incoming
Left correction can move Mario east and clear his speed. A
Right pulse on the next update may reverse the correction while
he is still descending. Test the net position and subsequent
leftward speed. A correction in isolation has no timing score.

Use a fixed witness to test the contact hypothesis. On the E117
prefix, add Right to the B-only rows 7602, 7605, 7607, 7610,
7613, 7615, 7618 and 7621. The modeled force is then 112 on
7623. Hold Left+Right on 7624, neutral on 7625, then A, Right+A
and Left+A on 7626–7628. Hold Left through 7653. Compare Left,
neutral, Right for one update, and Right for two updates on
7654, then resume Left. The model predicts X956.875/Y39,
raw speed 0 on 7653 after the first contact. Right on 7654
may produce X955.9375/Y43 and reverse the direction of the
correction. Even that predicted contact is too late for 7710.

Find whether this contact or a quicker clear drop occurs earlier.
After 7597 keep raw speed 40 using Right+B and B-only. At each
possible first brake on 7621–7628, take one representative
per calculated fractional acceleration byte, using `ImposeFriction`
with add 228 for Right+B and subtract 208 with B-only when the
old byte is at least 208. Test Left+Right on that brake frame,
then neutral until a jump two to five updates later. Hold A for
one, two or three updates. After the first A update, use A only
or Right+A followed by Left+A on the third update if held. Use
Left after releasing A, through 7666. This tests short jumps
after multiple grounded braking updates. E094's late-hop sweep
only prepared the update immediately before launch.

As a separate control, neutral on 7658–7660 should preserve the
parent's landing X/Y and raw speed while changing force from 32 to
0. The modeled early acceleration gain is only 1/16 pixel.

Keep one history per complete sequence, plus the automatic
parent and a restore comparison in each batch. Brake windows
7621–7624 and 7625–7628 run separately, with 744 and 840 changed
histories and 124,766 total allowed frame advances. Read the position, direction,
Y speed and side collision timer for the first shallow roof
contact, first leftward drop and first support. A grounded
state with `X − 2.5 × (7710 − frame) > 812.9375` cannot
reach the mouth by ordinary horizontal movement. A shallow
contact that occurs early enough to change the continuation,
or a support that passes that necessary bound, earns a small
separate continuation. Preserve other movie rows, controller 2
and original commands. All observations use stock NES game
state read from controller-driven replays.

```sh
python3 experiments/E118-four-two-roof-foot-return/scout.py early --check
python3 experiments/E118-four-two-roof-foot-return/scout.py late --check
python3 experiments/E118-four-two-roof-foot-return/scout.py early
python3 experiments/E118-four-two-roof-foot-return/scout.py late
```

Full trial logs and unselected movies stay in `local/experiments/E118/`.
