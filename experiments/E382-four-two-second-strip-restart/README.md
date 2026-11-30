# E382 · Check the restart margin at the second 4-2 brick strip

E311 takes the intended 47/0 source pipe on 7161, the World 8 pipe
on 7711, and starts playable 8-1 on 7933. An earlier source route needs
the intended latch by 7160 to test World 8 entry by 7710 and playable
8-1 by 7912. The immediate gate for this route is X911.625 at running
speed with at least 132 integer camera pixels on 6982.

## Starting state and hypothesis

Start from the original-start [E130 fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2)
on 6921 at X810.5625/Y176, raw speed 40 and camera X698. The pinned
[E346 west stop](../E346-four-two-second-strip-ascending-stop/candidates/west-stop.fm2)
reaches X851.9375/Y121, camera X740, raw speed zero and side timer 16
on 6938. E346's relaxed model gives that launch family a final
correction at X858.0625 on 6949 and enough projected forward pace.
Its two-raw-units-per-update restart grants 15 pixels in 15 held
updates. The stock upper bound with a full fractional remainder and
friction at most 456/256 is 13.8125 pixels. That candidate ends at
most at X871.875 with camera X740, **1/8 pixel short**. All five of
E346's saved qualifying projections miss under the same tighter
restart. The archived native comparison reaches only two of the
projected contact groups and the general screen stops at the running
6926 launch with A held for 26 updates.

A different dry profile could reach a slightly later or deeper
correction, then recover in time. With raw speed zero and timer 16,
that means at least X858.1875 at camera X740 or X859.1875 at camera
X741. A final correction at X858.1875 must occur by 6950 to meet
the pace bound. Check other camera columns, final positions, speeds
and remaining timer values against both bounds directly.

## Bounded comparison

1. Verify the original-start E130 and E154 receipts referenced by
   E346 and the pinned E346 west-stop receipt and movie. Recover the
   probe order, camera motion, and vertical samples from the archived
   full RAM and verified loaded terrain. Check PRG0 `JumpSwimSub`,
   `PlayerPhysicsSub`, `ImposeFriction`, `DoFootCheck`,
   `DoPlayerSideCheck`, `ImpedePlayerMove` and `ScrollHandler`.
   Recompute the five projected restart bounds from the saved E346
   rows and record the first measured side stop and subsequent contacts.
2. Screen fresh A on 6922–6928 from the 6921 root. Use the three dry
   vertical classes and continuous holds of 1–35 updates or until
   a checked recurrence has exhausted that class's held rise. Count
   up to 735 dated profiles before deduplication. Use a scalar or
   bitset frontier for the possible unimpeded approaches, with up to
   raw 40 of rightward movement per setup update and the class cap
   after launch. Check walking classes and the unfinished running
   profiles explicitly. End the dry path at a head bump, a shallow
   brick landing or any other vertical change. Require the ascending
   west-face stop at X864 and a later inward deep foot. After the
   first stop, grant changes of up to two raw units per update, real
   foot-before-side order, real correction signs and timer refreshes.
   Keep the strongest live timer only at equal position, raw speed,
   moving direction, camera and inward-contact status.
3. After the last possible contact, calculate the maximum displacement
   over `n` updates as the sum of the permitted raw speeds in sixteenths.
   On update `k`, grant `min(40, max(0, raw) + (255 + 456*k)//256)`.
   Check separation with `n = timer - 1`, then forward X with the
   full horizon to 6982. Report the last possible contact, whether
   it refreshed the timer and which probe did so. Cap the screen at
   80 million relaxed transitions and 150,000 states per layer.
   Report the last completed profile, the interrupted profile and
   remaining partitions if a cap is hit. No bound extends to the
   unprocessed profiles, a changed vertical arc or an earlier setup.
4. Only a profile that passes both tightened bounds earns controller
   work. Check matching archived full movement states first. Use
   E340's validated exact recovery on up to 24 distinct measured
   starts, with four million transitions and 160,000 states per layer.
   If a qualifying geometry needs a new start, scout up to four
   profile groups and 640 changed histories through 6982, with a
   60,000-native-advance cap. Vary bounded ground preparation and
   airborne direction, and preserve B, both direction bits when
   selected, movie commands and controller 2. Keep exact geometry,
   force phase and first inward contact with each retained root.
   Pin up to two qualifying 6982 poses from the original start in
   FCEUX. A pinned bridge pass earns a separately bounded source
   continuation through the intended room, World 8 entry and the
   calibrated finish.

Keep exhaustive output under ignored `local/experiments/E382/`.
Retain compact partition counts and leading poses here. A modeled
projection or earlier arrival at the wrong pipe earns no time saving.

## First screen

The pinned controls reproduce 59 airborne samples, 14 deep resets
and five side resets. The E346 west-stop trace agrees on the first
side stop and records no later timer refresh in its selected
continuation. All 91 terrain cells at X800–896 agree across its
47 observed updates.

The [first receipt](evidence-first.json) records 689 of 693 distinct
dated profiles, all running and medium walking profiles, and 80
million transitions. The screen stops during the slow walking 6928
A29 profile. A30, A31 and A32–35 remain unprocessed. Of the 50 scored
groups, the strongest two use running A11 on 6925 or 6926. They end
with a right-side probe against the west face on 6949 or 6950, at
X858.0625 and camera X740. The 15 held updates can reach X871.875,
giving 131 integer camera pixels. Their projected 6982 positions
are X914.4375 and X911.9375. Neither passes the joint gate.

The screen covers one continuous held-camera contact chain. It
ends a chain at timer 1 or when the descending player passes Y135.
A later hold after expiry is outside this comparison. The approach
grants cap 40 to the running class and 24 to both walking classes
before first contact. After contact all classes receive the cap-40
and two-raw-unit relaxation. At equal movement state and camera, a
larger timer preserves every dry contact that can occur within a
shorter continuous hold. The timer is read by `ScrollHandler`,
while the probes and dry movement use the same state regardless
of the timer value.

```sh
python3 -B experiments/E382-four-two-second-strip-restart/restart.py \
  | diff -u experiments/E382-four-two-second-strip-restart/evidence-first.json -
```

## Four-profile continuation plan

Reconstruct only the four remaining slow walking profiles from the
first receipt and the pinned vertical recurrence. Check the seven
loaded columns at X800–896 and in particular the sampled terrain for
the held corridor X832–897 against both replay controls. Give every
profile the latest possible first ascending side refresh at any
horizontal pose in the held corridor. For each vertical update
through the first possible deep foot, record whether any ground or
side probe can refresh the timer without changing the dry arc. If
each profile needs more than 15 updates between possible contacts,
the continuous hold ends before that deep foot. For these four
profiles also check whether the first possible later reset leaves
enough updates to regain raw 40 by 6982. Allow at most 240 vertical
samples and 20,000 terrain-probe checks. If a continuous hold
survives the scalar check, record that profile as incomplete before
defining any further search. This continuation runs no controller
movies and does not repeat the first screen.

## Final result

The [four-profile receipt](evidence-final-four.json) checks 209
vertical samples and 1,335 terrain probes. All 91 cells also match
the E130 root. The last ascending side probe can occur on 6946.
The four earliest later refreshes are on 6963, 6964, 6965 and 6966.
Even with independent horizontal positions at each probe, the
17–20 update gaps outlast the 15 held updates. A new reset on the
earliest of those frames would have 19 updates to recover and can
reach at most raw 34 at the 6982 running gate.

All 693 distinct profiles in the planned continuous-hold family
are accounted for. The strongest projected hold remains 1/8 pixel
short. No controller histories qualified for replay. Changed
vertical arcs, earlier setups and later separate holds in the first
689 profiles remain outside the result. [Result row](results.csv)

```sh
python3 -B experiments/E382-four-two-second-strip-restart/final_four.py \
  | diff -u experiments/E382-four-two-second-strip-restart/evidence-final-four.json -
```
