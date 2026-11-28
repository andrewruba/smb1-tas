# E231 · Clear the 1-2 middle pipe from the earlier roof

R000 enters the intended World 4 pipe on 3766 and starts playable
4-1 on 3981. The conditional earlier entry is 3758, with playable
4-1 on 3960. The displayed axe remains the full-run timing endpoint.

## Exact roots and hypothesis

The pinned [E227 lower-roof movie](../E227-one-two-lower-seam/candidates/faster-lower-roof.fm2)
is grounded at X2824.1875/Y64, raw 40 and camera X2694 on 3658.
It is still grounded on 3659 and runs off on 3660. The original
no-jump line reaches X2834.1875/camera X2704 on 3662, 3.8125 player
pixels and four camera pixels ahead of the E188 comparison.

In all four saved E227 timing batches, the two-update-shifted E188
takeoff lands on the middle pipe on 3698. Each enters the injury
engine on 3699. The exact long witness `activation-shift2-down3758`
lands at X2924.1875/Y128/raw 40 with camera X2794 and A released.
On 3699 it is X2926.6875/Y128 in engine 11, beside the middle
Piranha at X2920/Y146. The [pinned E188 control](../E188-one-two-roof-launch/candidates/activation-leader.fm2)
is still airborne at X2922.875/Y126 on the same update. It lands on
3700 and activates the correct warp mapping at camera X2817 on 3709.

The verified ordinary jump code can choose a different landing height
by holding A longer, and accepts fresh A on the first update after a
real landing with prior A released. That permits two concrete plant
clearances from the faster line. One delays descent while clearing the
middle pipe. The other uses the exact 3698 contact to jump immediately
over the Piranha. A Left+B preparation on the roof can face Mario left
before an airborne takeoff and alter the later leftward brake. Both
clearance and camera activation require measurement.

E227 compared shifts of the fixed E188 and E087 suffixes. E188 varied
first jump and recovery on its slower roof, including a different
3695 pipe support. This comparison changes A duration and steering
on the newer roof and tests the actual 3698 rebound state.

## Fixed native comparison

- **Roof.** Begin after 3658. Launch with Right+B+A on 3659 or 3660
  and hold A for three, four, or five updates. Also use 3660 with a
  preparatory Left+B on grounded 3659. Independently test no in-air
  brake or a one- or two-update Left+B brake starting on 3679 or 3694.
- **Rebound.** Begin after 3698 from the exact saved E227 timing
  export. Press fresh A on 3699 and hold it one through five updates.
  Compare Right+A throughout the hold, Right+B+A throughout the hold,
  or replace the first update of Right+B+A with Left+A or A alone.

For both families, use Right+B on other updates before the return.
Compare a sustained Left+B turn starting on 3704, 3707, or 3710,
each without a hop or with Left+B+A on 3735–3738. One additional
return uses Left+Right on 3704, Left+B from 3705, and the same
3735 hop. Use Down alone on 3758 and 3766. Preserve original
controller commands, controller 2, and all other rows outside
the replaced input windows ending on 3778.

The 315 roof schedules and 140 rebound schedules stop on 4010.
With both direct and restored controls the combined ceiling is
163,244 native advances. Record middle-pipe support and live movement
past the plant, actual warp mapping 4, the correct World 4 pipe,
and playable 4-1. Use E188's pinned 3709 warp activation as the local
comparison. A correct earlier playable split earns an independent
original-start replay before any timing gain is reported. If the
playable split qualifies, the calibrated displayed finish requires
its own original-start timing check.

The preflight verifies the full movie, trace and source pins, checks
all four saved E227 injuries, and validates both exact controller
configurations without running gameplay. Keep generated files and
bulk traces under ignored `local/experiments/E231/`.

```sh
for route in roof rebound; do
  python3 -B experiments/E231-one-two-middle-pipe-plant/clear.py check "$route"
done
```

Run the two bounded configurations after review of the fixed scope.

```sh
for route in roof rebound; do
  python3 -B experiments/E231-one-two-middle-pipe-plant/clear.py play "$route"
done
```

## Verified result

The roof batch completed all 315 changed histories. Thirty-five
reach middle-pipe support and all 315 enter the injury engine.
The rebound batch completed all 140 changed histories. Every
rebound survives past the middle Piranha on 3703 and activates
the correct warp mapping on **3707**, two updates ahead of E188.
Neither batch reaches the World 4 pipe or playable 4-1 within
the measured window.

The [selected rebound](candidates/middle-pipe-rebound.fm2) presses
A alone on 3699. It rises to Y123 at X2926.6875 and stays live.
Left+B starts on 3704. On 3707 the camera reaches X2816 and the
warp activates with Mario at X2946.0625/Y100 and raw speed 36.
On 3733 Mario is on the farther pipe at X2978.5/Y128 with speed −5.
Its Down attempt on 3758 is the farthest west of the rebound batch
at X2953.5625/Y139, 92.625 pixels east of the World 4 mouth. Pinned
FCEUX from power-on matches 59 trace samples and the 4010 terminal
RAM state. The two-frame warp activation gain is local.

### Ordinary return bound from the immediate jump

The exact 3698 branch starts at raw and cached speed +40. The
saved block-buffer columns X2912–2976 contain air in the tile
rows Y48–144. The one-update A release gives the fastest ordinary
descent and reaches Y109 on 3714. This agrees with the greatest
Y across all 140 variants on that update. Granting five more
pixels per update gives Y124 on 3717. That still leaves both the
feet and side probes above the pipe tops during the first 19
jump updates.

Grant two units of raw braking on every update until speed −40.
From 3718 onward also grant one full pixel west whenever the
ordinary movement is smaller, without taking away speed. The
result can cover 57 pixels west from the branch by 3758. Its
X2867.1875 is still 6.25 pixels east of the mouth. This upper
bound grants an ideal landing and covers ordinary movement with
single terrain corrections from the exact immediate-jump root.

The first rebound process stopped before changed inputs because
the middle-support predicate was already true at the branch.
The successful attempt records that diagnostic only after a prior
airborne update. Both configs contain the same controller histories,
starting movie, and horizon. The [compact evidence](evidence.json)
checks the correction and the saved comparison.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E231-one-two-middle-pipe-plant/candidates/middle-pipe-rebound.fm2 \
  --out local/experiments/E231/fceux-rebound-001 --start 3698 --end 4010
python3 -B experiments/E231-one-two-middle-pipe-plant/catalog.py \
  | diff -u experiments/E231-one-two-middle-pipe-plant/evidence.json -
```
