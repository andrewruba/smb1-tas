# E472 · Carry the frame-6943 4-2 restart over the moving lift

R000 is the full-run reference. The earlier frame rule needs
the correct 47/0 source by 7160, World 8 by 7710 and playable
8-1 by 7912. Calibrate the displayed axe from the original
start before claiming a full-run improvement.

E470's two pinned restarts have X911.5625 and X912.0625 at
raw 40 and Y151 on 6982. The faster one passes the bridge
pace gate by 7/16 pixel but has 131 integer camera pixels.
E457 and E462 vary an earlier thin-strip ground origin,
with a different lift encounter date. E470's A1 on 6969
was scored at the bridge. A different release might clear
the overhead brick edge while moving the first lift overlap
into the shallow top band. Small controller changes can also
shift the contact date by one update at the integer X edge.

## Bounds

1. Authenticate the two pinned E470 histories on 6967–6982
   and the earlier E441 shore trace as a reference. Start each
   native batch after 6967. Keep the existing 6968 Left and
   6969 takeoff, testing continuous A holds of 1–12, 16, 20,
   24 and 28 updates. Shift the Left and A pair together one
   row later for the A1, A2, A3, A4, A5, A6, A8, A10, A12
   and A16 comparisons. Keep Right+B through 7056 except for
   the named prep and jump inputs. Drop the inherited later A
   interval. Include original and restoration controls and
   match the pinned E470 RAM where frames overlap.
   Also move the prep and takeoff together to 6971–6974 and
   try A holds of 1, 2, 3 and 6 updates. Test whether the
   later rise carries Mario beyond the overhead brick edge
   before it can end the ascent.
2. Inspect stock X, Y, contact boxes, signed horizontal
   speed, force, lift flags and camera. Compare actual
   forehead/side contact at the X896 brick, the 0–5 shallow
   top band in ProcLPlatCollisions and an ordinary side
   correction. Select at most two distinct candidates nearest
   a better lift overlap or live shore. On each try up to
   twelve single Left or B-only edits while airborne in
   6975–6983, retaining A. Compare side and top support,
   first live far shore, last held gap and X at raw 40 on
   7044. Allow up to 84 initial and 24 adaptive controller
   histories in at most 55,000 native advances through 7056.
3. Pin at most two novel helpful histories in original-start
   FCEUX. An actual raw-40 shore with source pace and at least
   132 integer camera pixels earns a source continuation.
   For candidates still at gap 131, compute how much position
   can be spent on the ordinary source approach. Compare the
   favorable case of a west correction costing one pixel
   with instant full-speed restart as an upper bound. Keep
   top support or phase gains separate from a saved camera
   pixel and actual timing. Preserve both ports, FM2 commands
   and simultaneous directions. Keep bulk runs under ignored
   local/experiments/E472.

If the X746 route lands from 6973 or 6974, keep those dates.
Compare A holds of 5–7 updates with the preceding row set
to Right+B, Left+B, Left+Right+B, or B alone. Also try
7–9 updates of A with the original Left-only preparation.
This allows 30 additional histories and 10,000 native
advances. Check whether any shorter or eliminated turn
keeps lift support while recovering a fraction of a pixel.

## Results

The first 76 histories, including 24 midair trims, reach no
lift-top or far-shore support. The best X746 early jump reaches
the lift's west edge at a vertical box depth of 22 on 6989.
The top-support band is 0–5. Longer early holds can abruptly
end the ascent under the overhead brick. Moving the jump to
6973 avoids that vertical reset and reaches the lift from above.

Hold A for six updates starting on 6973 after the one-update
Left preparation. Both roots land on the lift on 6991, stay
supported through 7012, and reach grounded shore on 7021.
The X746 history is 9/16 pixel farther east than the X745
history at the bridge and through the shore.

| Route | X on 6982 | Lift support | First shore | X on 7044 | Integer gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| E441 reference | 917.75 | 6987 | 7019 | 1072.75 | 131 |
| [X745 later jump](candidates/x745-lift-and-shore.fm2) | 910.1875 | 6991 | 7021 | 1065.1875 | 131 |
| [X746 later jump](candidates/x746-lift-and-shore.fm2) | 910.75 | 6991 | 7021 | 1065.75 | 131 |

The 30 extra X746 preparations and holds provide 24 more
live lift and shore histories. The earliest first support
is 6989, with a five-update hold. That route ties the best
shore X and lands there one frame later. The seven native
batches use 62,297 updates, with 138 changed histories
and restoration controls. Pinned original-start FCEUX
matches all 90 samples for each retained movie.

The fastest new live shore projects to X1335.75 on 7152,
14/16 pixel below the X1336.625 cap threshold. Its camera
gap is 131. The fastest earlier E470 bridge projects to
X1337.0625 with instant uninterrupted cap. An ordinary
one-pixel west correction lowers even that favorable
projection to X1336.0625 before charging for any speed
recovery. Neither test supplies the position and separation
required for the earlier source. The retained lift transfers
end at the shore checkpoint and carry no timing claim.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E472-four-two-6943-bridge-lift-carry
python3 -B "$experiment/bridge.py" --pin | diff -u "$experiment/evidence.json" -
```
