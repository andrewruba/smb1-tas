# E342 · Bound the full no-jump 4-2 warp-roof release envelope

E122 reaches the correct World 8 pipe on 7711 and playable 8-1 on
7933. A correct latch on 7710 could start playable 8-1 on 7912.
Any timing claim needs the original-start timing and calibrated
axe compared with R000. Use E122's original-start archive, whose
locked roof route is X942.0625/Y32 at raw speed 40 on 7620.

E271 checks all measured 7620 force and running-timer states at
that fixed X through the first roof departure on 7626–7632. It
allows independent airborne masks to Y56 and then uses Left.
E278 changes the X by sixteenths of a pixel but uses only thirteen
fixed turns. A slower departure at a different X may trade eastward
speed for an earlier reversal. Compare an envelope of ordinary
no-jump departures which admits different X preparations and
late releases on 7633–7635.

The verified game gives two dry collision profiles from grounded
Y32 with zero vertical speed and force and falling force 144.
E206 and E310 checked the complete remainder-byte classification.
Use representatives 248 and zero. The first release needs
pre-update X below 957 and post-update X at least 957. At cap 40,
X at release is at most 959.4375. Reuse E145 collision order and
the E025 map, including the open shaft and east wall. Low jumps,
relands that change gravity, and releases later than 7635 remain
outside this comparison.

## Envelope and conditional controller test

1. Check the archived E122 individual movement updates, E118
   corrective contacts, E312/E206 vertical data where applicable,
   and the E146 room opening's running-cap position bound. Check
   the exact dry vertical updates against the E206 helper.
2. At 7620 allow every nonnegative raw speed up to 40 at any X up
   to X942.0625. Keep the largest X allowed at each next raw speed
   under at most two raw acceleration units per update, instant
   positive cap to 24, and a possible skid from raw below 11.
   Allow every lesser X at the same speed, which retains histories
   with older slower preparation. For every date 7626–7635, admit
   each first-release pair X and raw speed with positive speed, a
   previous X below 957, and an available previous-state position
   under that relaxed ground comparison. The initial departure
   must preserve the pinned entrance cap and both room identities.
3. Advance every relaxed falling root independently by date and
   vertical profile. On each falling update grant any raw-speed
   change of up to two units, positive cap 40 and negative cap
   24 after reversal. Use the actual foot and side samples,
   correction signs and integer offsets. When raw speed is zero
   allow either remembered moving direction for a deep foot
   contact. A roof reland stops that arm. Continue through the first
   Y128 pipe-height check, including a possible bypass. Then
   grant immediate reset of residual eastward speed, possible
   one-pixel corrections, and two raw units of acceleration per
   update up to 40 through 7710. Retain every release pair with an
   optimistic X at or west of X812.9375, and include the E122
   comparator in the admitted roots. Prune only with a documented
   admissible estimate. Cap at 12 million total movement advances
   and 50,000 states in any layer.
4. For survivors, first identify novel late releases or X-shifted
   exact preparations from the E278 archived 7620 states. If any
   fit, compare up to eight million exact grounded updates from
   their actual preparation, allowing all E131 ground masks. At
   each match to an admitted release, try exact independent masks
   through Y56 and fixed Left thereafter, with up to four million
   updates over 128 selected release states. Prioritize later
   releases, then relaxed margin. Keep at most 12 changed native
   trials through 7711 with one unchanged and restored control.
   Each gets the modeled fall or actual route with Left+B after
   support and a Down pulse on 7710. Verify any correct earlier
   latch and playable 8-1 in FCEUX from power-on. Retain only small
   evidence and selected verified movies, and write all bulk
   output under `local/experiments/E342/`.

An optimistic trajectory supplies a search gate. It does not
establish a controller sequence or an earlier playable split.
