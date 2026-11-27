# E081 · Change the raised-pipe foothold from an elevated approach

R000 is the parent record. Its raised pipe accepts Down on frame 16184,
and the fish room becomes playable at 16354. The primary target is correct
fish-room control by 16353 after entry by 16183. An earlier section is a
candidate for a separately defined full-run repair and pinned FCEUX replay.
MrWint reported a one-subpixel miss at the post-clip pipe. HappyLee confirmed
the grounded Right+Down constraint from his own earlier testing.
[March 2018 discussion](https://tasvideos.org/Forum/Topics/19992?CurrentPage=4&Highlight=467171#467456)

## Starting state and hypothesis

Replay E044's [jump-16090-h6.fm2](../E044-upstream-paratroopa/recovery/candidates/jump-16090-h6.fm2)
from power-on in the native core and ROM pinned by the repository. Branch
after 16113 at X2296.0625/Y128 with raw and cached X speed 40, force 16,
facing/moving right, camera 2184, pointer 101, entrance 1, interval 15 and
collision mask 255. The saved 2 KiB branch RAM from E044's
`recovery-observed-001/geometry-ram.csv` hashes to
`830a9a23a65a4e9fd0c0b402455c9ae16a4f03271b654fafc3348fa02eb96f86`.
The unchanged parent ties R000's fish room at 16354. The generator pins
the exact parent movie and the independent E038 room reference.

The [E044 source audit](../E044-upstream-paratroopa/coast-audit.md) predicts
that a running jump on 16115 from this lower pipe at Y128 can leave Mario
grounded at Y96 on 16163 with X2420.0625 after the standard ejection.
A Left preparation predicts X2420 exactly. Both predictions require an
emulator observation. E038's 32 archived 16163 wall-ground states reach
at most X2419.3125. The raised pipe begins at X2432. Small Mario's right
foot adds 12, so integer X2420 still overlaps solid pipe on the next
update. The foot handler runs before the side handler. A second qualifying
foot sample could supply another grounded frame even if the side check
ejects Mario afterward. A grounded wait can reset cached speed and select
a lower jump profile. On the predicted stopped contact, one grounded
update can rebuild at most two raw speed units, selecting the −4 launch
with held and falling forces 32 and 112. With fresh jump fractions and no
intervening vertical contact, the source arithmetic for an A press at
16165 puts hold 5 at Y67 with vertical speed +2 on 16182, hold 6 at Y65
with speed +2 on 16183, and hold 7 at Y62 with speed +2 on 16183. Hold 7
first reaches Y64 on 16184. The fixed family includes holds 5 and 6 and
checks the actual contacts.

On an airborne input frame, Right+Down survives controller filtering and
can enter the pipe on the first landing update. [E018](../E018-transition-gains/wall/README.md)
verified this on 16184 with the usual first wall-support height and a fixed
16164 takeoff. A different support interval or launch origin could put that
landing on 16183. At that deadline the feet need integer X2436–2444 and
Mario must reach the Y64–68 landing band. An optimistic position gate for
16182 is X2433.5 at the usual 2.5 px/update cap. Check the actual motion
and vertical carry from the retained full RAM. [E038](../E038-raised-pipe-input-beam/README.md)
began on the original 16070 history and found X2435.9375 with effective
Down at 16183. The elevated E044 parent changes the support and jump arc
that lead to this gate.

Source anchors in the pinned `prg.asm` are input filtering 4357–4398,
fresh jump and cache selection 4910–4973, friction 4991–5135, horizontal
and vertical movement 6487–6540 and 6664–6706, foot and side processing
11180–11271, pipe entry 11497–11545, ejection 11547–11589 and the small
player probe adders 12295–12308. The Y72 side-probe threshold is measured
in E018. A Y71 sample on 16168 avoids that row if X would otherwise reach
the pipe. Confirm a decisive side check by independent instruction evidence.

## Fixed inputs and scoring

Four batches cover takeoff on 16114 with Right+B, 16115 after Right+B,
16115 after Left+B, and 16116 after Left+B and a neutral wait. Each first
jump holds A for 27, 30 or 32 updates. Right+B continues through 16163
except where the selected preparation replaces it. The walljump options
are an immediate fresh A on 16164 with A-only, Left+Right+B+A or Right+B+A,
or a delayed fresh A on 16165. The delayed options pair neutral or Left+B
with A-only, and Right+B with Right+B+A. Restart Right+B one, two or three
updates after the attempt. Use LR on 16175–16179 and then Right+B up to the
pipe pulse. All masks preserve simultaneous directions when specified.

Each batch tests three approach holds, six walljump modes, four walljump
holds (2/3/5/6), three restart delays and two 16183 pulses (Down or
Right+Down+B), totaling 432 histories. Another 36 histories per batch put
the first pulse on 16182 with walljump hold 5 and restart delay 2. Every
pulse is followed by Down alone through 16185 to retain a later entry
comparison. All inputs from 16186, both controller-2 and original command
histories come from the selected parent. The fixed family has **1,872 changed
histories**, four automatic baseline episodes and four restoration controls.
The four batches are limited to 641,612 combined emulated updates.

Use actual pipe routine 3 in the expected castle with pointer 101 and
entrance 12 and X2436–2444/Y64 to score the raised-pipe entry. Verify fish
room readiness at world 7, level 3, mode 1, task 3, engine 8, area type 3,
pointer 101, entrance 12 and player page 12. Observe through 16420. Preserve
the first genuine second-update wall support, accepted different takeoff,
earlier Y64 support, and any trajectory in entry range while still airborne
on 16182. The airborne 16182 predicate admits integer X2433 and broad Y
and speed bands for analysis. Compute exact projected landing height and
X reach from those snapshots. Only actual earlier playable fish-room
control establishes the section gain. No gameplay results have been recorded.

## Reproduction

```sh
python3 experiments/E081-eight-four-elevated-foothold/elevated.py
for setup in early forward reverse lip; do
  python3 scripts/try_inputs_v2.py \
    --movie experiments/E044-upstream-paratroopa/recovery/candidates/jump-16090-h6.fm2 \
    --config "local/experiments/E081/generated/elevated-$setup.json" \
    --out "local/experiments/E081/elevated-$setup-001" --timeout 240
done
```

Generated configurations, exhaustive snapshots and unselected movies stay
in ignored `local/experiments/E081/`. Keep selected exact input exports and
compact evidence with the experiment.
