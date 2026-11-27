# Coin above a bumped block: payload suppression only

Offline audit, 2026-11-26. No emulator launch, controller trial, ROM edit or game-memory write. Source facts are conditional on entering the described collision path; the retained terrain inventory does not establish a matching item-block fixture.

## Result

The scratch-byte clobber is real in the verified source. An ordinary coin (`$c2`) directly above the bumped block makes `CheckTopOfBlock` replace the saved original metatile in `$05` with a nametable address high byte (`$20`–`$27`). The subsequent payload lookup cannot match any of those values. It suppresses item/coin/vine dispatch; it cannot select a different dispatch entry.

The 2,044 retained R000 column observations include 74 unique dispatch-block locations, of which 21 are mushroom, vine, star or 1-up locations. **None has an ordinary coin directly above it.** There is therefore no concrete R000 item/vine fixture or useful new slot-5/timer/route writer established here. No gameplay follow-up is justified by this check alone.

## Call chain and restoration

References are one-based lines in `external/smb1-disassembly/src/prg.asm`, SHA-256 `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`.

| Source | Decisive behavior |
| --- | --- |
| `PlayerHeadCollision`, 6151–6227 | Saves the initial metatile on the stack, determines the block state/replacement, then restores the original metatile into `$05` at 6204. This restoration follows its earlier graphics call. There is no second restoration after `BumpBlock`. |
| `BumpBlock`, 6249–6271 | Calls `CheckTopOfBlock` first, sets normal bump velocities, then loads `$05` and repeats `BlockBumpedChk`. Carry clear exits before the jump table. |
| `CheckTopOfBlock`, 6340–6359 | Checks one row above in the same block-buffer column. Only `$c2` qualifies; `$c3` underwater coins do not. Removes the coin, calls `RemoveCoin_Axe`, reloads the block index, then calls `SetupJumpCoin`. It does not preserve `$05`. |
| `RemoveCoin_Axe`, 1460–1470 | Calls `PutBlockMetatile` to blank the graphics and selects VRAM buffer control 6. It does not restore `$05`. |
| `PutBlockMetatile`, 1508–1564 | Initializes `$05` to zero, constructs the nametable high byte from the row and `$20`/`$24` base, and stores it in `$05`. It restores X from `$00`, not `$05`. For valid block rows and columns the resulting high byte is `$20`–`$27`. |
| `SetupJumpCoin`/`FindEmptyMiscSlot`, 5892–5930 | Allocates misc slot 6–8, creates the coin animation, saves `ObjectOffset`, calls `GiveOneCoin`, then increments `CoinTallyFor1Ups`. No `$05` writer. |
| `GiveOneCoin` through `UpdateNumber`, 6008–6046 | Updates coin tally, possibly lives, score and status graphics. Its callees `DigitsMathRoutine` (2048–2090) and `PrintStatusBarNumbers`/`OutputNumbers` (1992–2044) do not write `$05`. The value left by `PutBlockMetatile` therefore survives the complete return to `BumpBlock`. |
| `BrickQBlockMetatiles`/`BlockBumpedChk`, 6304–6320 | The 14 recognized values are `$c1,$c0,$5f,$60,$55,$56,$57,$58,$59,$5a,$5b,$5c,$5d,$5e`; none overlaps `$20`–`$27`. |

The original block replacement is already selected before this second lookup. Thus a hypothetical item/vine block with a coin above would still become a used block while its payload creation is skipped. Coin-brick lifetime state (`BrickCoinTimer`/flag) is likewise decided earlier, so the clobber does not create a new timer-setting branch. For a plain brick the lookup was already supposed to fail; collecting the overhead coin does not turn it into an item block. Big-Mario `BrickShatter` also calls `CheckTopOfBlock`, but has no subsequent payload lookup to redirect.

## Retained terrain evidence and scope

Input: `local/experiments/E025/fresh-r000-001/columns.csv`, SHA-256 `4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477`. Inventory uses `world_column * 16` for world X and row Y = `32 + 16*i`, compares adjacent rows in each observed column, and deduplicates by visit/X/Y/metatile. It scans all 14 dispatch values, including coin and hidden-coin blocks, not just visible item bricks.

There are 36 unique nonblank cells with `$c2` above. Fourteen are plain underground brick `$52` examples:

- 1-1 underground bonus, visit 3: X 64, 80, 96, 112, 128, 144 and 160; brick Y160, coin Y144.
- Normal 1-2, visit 6: X640, 720, 928, 944, 960, 976 and 1088; brick Y144, coin Y128.

These support the ordinary coin-above-brick layout, not payload suppression or a new useful item. The inventory does not prove those specific bumps were performed, does not establish all alternate entrance/terrain states, and does not declare a qualifying arrangement impossible elsewhere. No parked route family was reopened.

## Reproduction and disposition

`python3 experiments/E057-retention-prerequisites/block-dispatch/audit.py` checks source pins and verifies `facts.json` (`--write` regenerates it), including the 21 item/vine locations and complete plain-brick fixture list. This is offline evidence inspection, not emulator confirmation of a new gameplay behavior.

The coin path writes misc animation/score/coin/life state and usual bump state. Suppression skips `SetupPowerUp` or `Setup_Vine`; it supplies no new slot-5 allocation, no direct frenzy-timer writer, and no completion/arrival writer. A future proposal would first need an actual controller-reachable item-plus-overhead-coin arrangement and a reason suppressing that item improves the route. Nothing in this audit is a measured time gain.
