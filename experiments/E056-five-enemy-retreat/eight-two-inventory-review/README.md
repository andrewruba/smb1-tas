# 8-2 ending inventory: stop at the existing prerequisite

Offline source and retained-state check. **No new controller history, emulator run, gameplay state edit or external retrieval.** This is a bounded audit, not an experiment or timing candidate. The existing E051 review already covers the proposed ordinary formation; no input pilot follows.

## Formation and timing

Five ordinary flags must be occupied when `CastleObject` allocates the star. Cannon Bills can occupy only slots 0–2. E016's verified route puts the last paratroopa in slot 3, but the remaining slot 4 Buzzy clears at frame **12271**, camera **3105**, after its last live state X3030/Y184. At the earliest star camera 3200 it would need X≥3127. The cannon at X3056 blocks a grounded shell or the late grounded Goombas. The only subsequent ordinary enemy record is the final paratroopa at encoded X3248; the enemy stream then ends.

These are already the conclusions of `experiments/E051-castle-star-slot-overwrite/slot-pressure-review/README.md:23–31`, including the distinction between a reachable slot-3 allocation and a complete five-slot setup. The baseline star loads at frame12415/camera3201 with only three ordinary occupants (same file:13–21). Three Bills plus that paratroopa would still provide only four.

The four-frame allowance is an **optimistic bound**, not a measured setup budget: ideal middle-wrap contact12427/clock340 yields task4≥12824 against the required12828; latest clean contact12431. It grants favorable terrain and acceleration and omits real inventory/offset excess costs (`nofp-payoff-review/README.md:46–66`). E050's observed113.05-frame-equivalent Bill slowdown cannot simply be recovered: its retained direct route grabs101 frames earlier yet starts8-3 63 later (`experiments/E050-eight-two-screen-edge/README.md:10–14`).

## Checked for overlooked sources

| Possible fifth occupant | Exact retained/source constraint |
| --- | --- |
| Additional Bill in slot3/4 | `ProcessCannons` iterates2,1,0 (`prg.asm:5665–5722`). Decoding all8-2 area records finds **no Bill frenzy command**. Its only frenzy record is Stop_Frenzy at encodedX992, bytes `$ed,$4a`. |
| Last Buzzy, encodedX3024 | Existing E051 closure above; the reproduced trace transition is12270 live →12271 clear. Cannon column191 contains64/65/64 atY160/176/192, then floor54 at208. |
| Late Goombas, encodedX2944/2976 | Already covered by E051's same grounded cannon barrier. No new vertical transport was demonstrated. |
| Earlier jumping Koopas | E015 already created rightward shells from the first two nearby Koopas. The retained shell falls into the earlier cannon gap and is gone before the Goombas; the third Koopa either falls after demotion or retains wings moving left. `experiments/E015-bill-route-rebuild/shell/README.md:54–81` closes those selected low-launch families, not every possible launch. |
| Early Lakitu or new Spinies | A surviving ordinary Lakitu does not simply follow to the ending: Stop_Frenzy marks Lakitu state1 and clears the frenzy buffer (`prg.asm:3158–3174,7874–7890`); state1 moves left at raw16 rather than spawning/following (`9058–9103`). The retained R000 Lakitu is instead defeated at11191 and last active11265, so this trace does **not** demonstrate an unstomped end-frenzy continuation. Suppressing the stop command or transporting early Spinies would require a separate concrete controller-reachable mechanism. |

`ChkEnemyFrenzy` consumes a queued command before the normal restriction on loading slot5 (`prg.asm:6844–6877`). Filling the five ordinary slots alone therefore does not establish that Stop_Frenzy is suppressed while slot5 remains free. No such queue suppression is assumed here. Likewise, no new early enemy transport or changed initialization is claimed impossible.

Moving the overwrite until after the grab does not fix this inventory: the grab erases all ordinary cannon Bills (`slot-pressure-review/README.md:9`; `nofp-payoff-review/README.md:100–107`). That route needs five surviving non-Bill occupants plus an already pending castle column.

## Reopening condition

Supply a controller-only history with a second noncannon occupant alive at the actual star allocation, plus enough phase/timing detail to approach the conditional12431 contact deadline. A changed enemy-height or queue mechanism would be new evidence. Repeating the existing final-paratroopa/cannon allocation, grounded Buzzy kick, or selected E015 low-shell continuation does not supply that evidence. E055's final-paratroopa shell route and all blocked/parked arms were not reopened.

`audit.py` rereads the pinned local source and traces, decodes the enemy and area records, verifies the Buzzy transition and cannon tiles, and verifies compact `facts.json` (`--write` regenerates it). It checks source/trace hashes against the prior E051 pins. Run it offline with:

```sh
python3 experiments/E056-five-enemy-retreat/eight-two-inventory-review/audit.py
```
