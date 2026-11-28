# E195 · Gain the last held camera pixel at the 4-2 brick strip

R000 finishes in 17,868 displayed frames. E122 enters the correct
source pipe on 7161 and the World 8 pipe on 7711. A correct source
entry by 7160 can test the conditional 7710 World 8 pipe cutoff and
7912 playable 8-1. The actual next playable level and original-start
displayed axe determine the payoff.

## Starting state and hypothesis

E130's pinned [low route](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2)
holds camera X745 and moves from X859.875/Y120 on 6943 to
X864.875/Y134 on 6948. These are five consecutive inward pixel
corrections. Raw speed is zero on both updates. The fifth contact
holds the camera through 6963, when Mario reaches X876.75/Y176
at raw 24. A quarter pixel would reach integer separation 132.
The same route reaches X916.8125 at raw 40 on 6982, enough position
for the ordinary source-pipe approach if the offset can be kept.

The verified `DoFootCheck`, `DoPlayerSideCheck` and
`ImpedePlayerMove` can refresh the side collision timer while
clearing raw speed on an inward step. They leave the friction
remainder available for the restart. A different sequence of input
at the late side contacts may retain the established camera hold
and leave a better remainder, or extend the hold. Later,
`X_Physics` and `OnGroundStateSub` select the running timer,
facing, and friction cap before the camera moves. Independent
steering during the first floor updates can change the earliest
post-contact acceleration by fractional pixels.

E130 tested one optional Right pulse during the contact and a
small set of named floor schedules. E178 independently varied
three updates just after the first contact on selected crest
variants. This test independently varies directions over the
last five observed inward steps or the five first floor updates
from the exact E130 best route.

## Bounded controller comparison

Use the original-start E130 `earlier-thin-strip.fm2` and validate
its byte hash. Independently try B only, Left+B, Right+B, and
Left+Right+B on each update in just one of two windows per
history. The `side` window is 6944–6948. The `floor` window is
6959–6963. Retain every inherited input outside the window,
including the original commands and controller 2. Each window
has 1,023 changed histories, partitioned into groups of at most
512, with direct and restored controls per group. End at 6982,
with at most 92,503 native advances across four groups.

Record each late contact, the 6963–6964 camera movement, and the
live X and integer camera separation on 6982. The ordinary
continuation screen requires at least X911.625 and 132 camera
pixels of separation on 6982. A newly qualified input earns an
original-start FCEUX check and a separately defined carry across
the gap and into the source pipe. Keep exhaustive observations
and generated configs under ignored `local/experiments/E195/`.

```sh
python3 experiments/E195-four-two-last-held-pixel/scout.py
for name in side-0 side-1 floor-0 floor-1; do
  python3 scripts/try_inputs_v2.py \
    --movie experiments/E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2 \
    --config "local/experiments/E195/$name.json" \
    --out "local/experiments/E195/$name-001"
done
```

## Steering results

All 2,046 changed histories complete with four restored controls.
Of these, 632 reach the position cutoff on 6982. None also keeps
132 camera pixels. The [longer hold](candidates/longer-hold.fm2)
ties the E130 hold at X876.75 and camera 745 on 6963, still one
quarter pixel from setting the extra integer pixel before scroll
resumes. A different [earlier release](candidates/earlier-release.fm2)
reaches X918.0625 at running speed on 6982, 1.25 pixels ahead of
E130 on that update. It keeps 129 integer camera pixels.

To check whether these two steering windows could help in combination,
use the recorded side-arm states after 6958. Until their timers expire,
grant them the maximum two additional raw speed units per update, up
to 40, on the observed open floor. At most 159 changed side inputs
can even reach the necessary position under their remaining camera
hold. All 159 share the exact 2,048-byte RAM of the original E130
state after 6958. The floor screen already tested the specified input
choices from that state. An earlier first correction, later final
side correction, or a different obstacle remains outside this bound.

Pinned FCEUX in Qt offscreen mode replays both witnesses from
power-on. The first Qt minimal-mode attempt timed out before
collecting observations. See the [compact evidence](evidence.json)
for the movie hashes and matched native observations. No
gap-to-source continuation qualifies, so no new World 8 transition
or displayed finish is measured.

```sh
for name in earlier-release longer-hold; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E195-four-two-last-held-pixel/candidates/$name.fm2" \
    --out "local/experiments/E195/fceux-$name-002" --start 6943 --end 6982
done
python3 experiments/E195-four-two-last-held-pixel/catalog.py \
  | diff -u experiments/E195-four-two-last-held-pixel/evidence.json -
```
