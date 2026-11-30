# E419 · Check the earliest projected second-strip foot recoveries

This experiment uses original single-player NES Super Mario Bros.,
ordinary FM2 controller inputs and read-only emulator observations.
R000 finishes on displayed axe frame 17,868. E311 reaches the
correct source pipe on 7161, the World 8 pipe on 7711 and playable
8-1 on 7933. A full candidate requires source destination 47/0 by
7160, World 8 by 7710, playable 8-1 by 7912 and a faster calibrated
displayed axe from the original start.

## Starting state and hypothesis

Use the pinned [E130 fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
through 6921 at X810.5625/Y176, raw and cached speed 40, camera X698
and side timer zero. The [thin-strip control](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2)
starts its hold at X856.9375/Y118, camera X745, raw zero and timer
16 on 6940. Eight eastward corrections reach X864.875/Y134 on 6948.
The measured final held state is X876.75 at camera X745 and raw
24 on 6963, one quarter pixel short of the next integer. It still
reaches X916.8125 at raw 40 on 6982.

E416's geometry projects nine possible groups. The six exact
6941 and 6942 groups finish at most 131.75 camera pixels. The
three 6940 groups use the same relative vertical sequence with
one or two more updates of bridge runway. The known archive
overlap does not establish their full horizontal reachability.
At camera X744 it has four distinct measured states with no
E224 or selected E340 overlap. At camera X745 it has 152 states,
eight also in E224 and one selected by E340. Camera X746 has
50 states with one selected E340 state. E307 separately checked
44 right-facing camera-X745 observations. Compare every reachable
state in these three groups from the fixed E130 controller prefix.

## Bounded comparison

1. Verify the original-start FCEUX 2.8.0 receipts for both E130
   movies, verified PRG0, the loaded E416 terrain, and the control's
   19 precontact and 23 held movement updates. Reuse the E416
   exact opening and carry. Use the pinned floor prefix only.
   Take exactly one fresh running jump on 6924 with A held for
   11 updates. Allow each effective horizontal and B input,
   including Left+Right. Keep the grounded direction filter and
   both simultaneous direction pairs in any recovered movie.
   End a prefix on another first correction, head hit, support
   change or other out-of-scope interaction. The opening must
   first reset west on the descending X864-strip foot at Y118 on
   6940. Retain camera X744, X745 or X746 and the full movement
   state. Compare archival overlap using exact modeled motion and
   the vertical signature before carrying each camera separately.
2. Use E416's ordered dry probes and the ordinary Y176 ground
   reach on 6959. Permit one fresh jump during the remaining four
   held updates on the lower floor, under the verified clear
   head and side geometry. Apply the same 131-pixel necessary
   position floor when discarding states. Allow the inherited
   X dominance only after the last possible upper contact and
   at equal motion, camera, timer and hop state. Record the last
   held position, raw speed and favorable runway projection on
   6982 for every camera. A potential bridge needs 132 integer
   camera pixels, X911.625 and raw +40 on 6982. Use at most three
   million opening, bound and carry checks, 160,000 states per
   layer and 60 seconds of model work. Report an unfinished
   camera or opening explicitly if a limit is reached.
3. A joint modeled pass or stronger held position than the
   pinned 131.75 control earns a changed ordinary controller
   movie. Recover and check at most two model inputs from the
   original start in pinned FCEUX through 6982, with at most
   14,000 updates across both replays. Inherit controller 2 and
   all FM2 commands. Retain the strongest measured witness and
   report its actual last held position and live bridge state.
   A live joint pass alone earns the separately scoped source
   pipe, World 8 and full timing verification.

Work outside the one E130 jump timing or the three 6940 camera
groups remains separate. Keep compact findings here and put bulk
observations under ignored `local/experiments/E419/`.

## Results

The [exact comparison](evidence.json) matches all 19 precontact and
23 held updates in the pinned control. It completes all three camera
groups in 276,454 movement and bound checks. Peak width is 9,350.
All 206 archived modeled states occur in the reachable opening.

| Camera X | Exact first contacts | Archived overlap | Best held separation |
| --- | ---: | ---: | ---: |
| 744 | 6,498 | 4 | Below 131 |
| 745 | 4,501 | 152 | 131.75 |
| 746 | 102 | 50 | Below 131 |

The camera-X745 leader ends its hold on 6963 at X876.75 and raw
speed 24, tying the pinned thin-strip control. Its favorable 6982
position bound is X920.5. The route still needs one quarter pixel
to hold 132 integer camera pixels. No stronger hold or joint
projection earns a new original-start replay. The best verified
World 8 pipe entry remains 7711. [Result row](results.csv)

Together with E416, this completes the exact carry for all nine
geometric projections in the scoped first descending deep-foot
family.

```sh
python3 -B experiments/E419-four-two-first-deep-strip-earlier-carry/earlier.py \
  | diff -u experiments/E419-four-two-first-deep-strip-earlier-carry/evidence.json -
```
