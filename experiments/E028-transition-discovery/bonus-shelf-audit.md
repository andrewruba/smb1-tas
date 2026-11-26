# Bonus-room shelf and earlier-jump source audit

This is a read-only audit of existing R000 evidence and the verified game code.
The alternative inputs below were **not run in an emulator**. No candidate,
new experiment family, earlier room arrival, or timing gain is claimed.

## Evidence and source

- `local/experiments/E017/physics-baseline-001/trace.csv` supplies the measured
  movement states below (SHA-256
  `551204508b9b531f15a69e2222653daab85caa1a2b6a32d34d6af648e37aced1`).
- Visit 3 of `local/experiments/E025/fresh-r000-001/columns.csv` supplies the
  parsed bonus-room terrain (SHA-256
  `4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477`).
- `external/smb1-disassembly/src/prg.asm`, SHA-256
  `01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137`, is the
  byte-verified source described in `docs/GAME_CODE.md`. Relevant locations:
  ground facing at 4735, jump edge and cached-speed selection at 4910–4977,
  horizontal physics at 4998–5052, vertical movement at 6540 and 6664,
  descending feet/landing at 11202–11236, side-pipe conditions at 11287–11328,
  and small-player probe adders at 12295–12309.

These local traces are existing observations, not observations of the proposed
inputs. The arithmetic below was evaluated without advancing an emulator or
changing any RAM, movie, reset command, or controller history.

## Measured R000 states

Horizontal speed is in 1/16 pixel units; force is the acceleration remainder.

| Frame | X | Y | State | Raw speed | Force | Facing | Relevant event |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 700 | 50.9375 | 138 | 1 | 23 | 40 | 1 | Just left of the first ledge side |
| 707 | 61.375 | 128 | 0 | 24 | 240 | 1 | First ledge landing |
| 708 | 62.9375 | 128 | 0 | 25 | 212 | 1 | Grounded Right+B boost |
| 709 | 64.5 | 128 | 0 | 25 | 60 | 2 | Left facing preparation |
| 710 | 66.1875 | 123 | 1 | 27 | 4 | 2 | Fresh running jump |
| 718 | 83.375 | 97 | 1 | 40 | 68 | 2 | Running cap reached |
| 732 | 118.375 | 128 | 0 | 40 | 68 | 2 | Second ledge landing |
| 733 | 120.875 | 128 | 0 | 40 | 12 | 1 | Grounded Right+B restores facing |
| 734 | 123.375 | 123 | 1 | 40 | 12 | 1 | One-frame final A press |
| 754 | 173 | 129 | 1 | 37 | 96 | 1 | Left foot first clears the shelf |
| 765 | 194.9375 | 173 | 1 | 29 | 92 | 1 | Still airborne before the pipe |
| 766 | 196.75 | 176 | 0 | 29 | 92 | 1 | Sideways-entry engine 2 |

The raised shelf spans X64–175 with solid `$52` at Y160, Y176 and Y192.
Small Mario's feet use X+3 and X+12, Y+32. To descend through the Y160 top
without landing back on it, the **left** foot must already leave its final
column: integer Mario X must be at least 173. Coins above it do not remove
this solid row. At R000's frame 754, left-foot X176 just satisfies this gate.

The pipe starts at X208: its top row at Y176 is `$1c`, its entry row at Y192
is `$1f`, and the room floor is Y208. Small side probes use Y+24 and the
right probe X+13. For the ordinary approach from the left, integer X195 is
sufficient horizontally. `ChkPBtm` additionally requires grounded state and
facing **exactly 1**. Feet run before side checks, so a floor landing can enable
entry in that same update. At frame 765, however, R000 is at Y173: merely
adding 1/16 pixel does not supply the missing grounded state. A normal floor
landing requires descending pre-alignment Y176–180.

## Vertical arithmetic validation

The source vertical recurrence was evaluated from the measured Y128 running
jump origin: initial vertical speed −5, fraction/dummy zero, held force 40,
released/falling force 144. For the original one-frame A press at 734, all
four values (Y, signed vertical speed, fraction and dummy) matched every
existing after-frame row 734–765: **32 frames × 4 fields = 128 exact values**.
This validates that local recurrence against the baseline; it is not a replay
or validation of a changed input history.

Without intervening terrain, the same source recurrence gives:

| A hold | First descending Y at least 128 | Offset from jump frame | First Y at least 176 | Offset from jump frame |
| --- | ---: | ---: | ---: | ---: |
| 1 | 129 | +20 | 177 | +32 |
| 2 | 130 | +22 | 178 | +34 |
| 3 | 129 | +23 | 177 | +35 |
| 4 | 130 | +25 | 178 | +37 |
| 5 | 128 | +26 | 176 | +38 |
| 6 | 130 | +28 | 178 | +40 |

Each audited profile needs twelve further updates from its first descending
shelf-height sample to the floor-height sample. Actual shelf contact would
instead align Y128 and terminate that descent.

## Exact untested alternatives and their earlier obstruction

The first proposal replaced Left709 with Right+B, kept facing 1 while
accelerating, retained the jump at 710, and moved the final fresh jump from
734 to 733. Keeping Right through the running cap gives these source-only
horizontal predictions: frame709 X64.5625/raw26/force184; frame718
X81.8125/raw34/force188; frame724 X95.875/raw40/force20; frame732 X115.875.
After the cap, granting uninterrupted speed40 gives X168.375 at 753,
X170.875 at 754 and X173.375 at 755.

A709 is also a legal fresh jump from the measured grounded 708 state: cached
speed25 already selects the running jump profile and previous A is released.
It has the same horizontal update as the proposed grounded Right+B709, and
its first arc can land at 731, allowing a final fresh jump at 732. That alone
does not bypass the shelf:

| Untested final jump | Hold | First descending shelf-height sample | Consequence under the granted full-speed horizontal path |
| --- | ---: | --- | --- |
| 732 | 1 | 752 / Y129 / X165.875 | Lands back on shelf |
| 732 | 2 | 754 / Y130 / X170.875 | Lands back on shelf |
| 732 | 3 | 755 / Y129 / X173.375 | Clears shelf, but earliest floor sample is 767 |
| 733 | 1 | 753 / Y129 / X168.375 | Lands back on shelf |
| 733 | 2 | 755 / Y130 / X173.375 | Clears shelf, but earliest floor sample is 767 |

The favorable horizontal calculation already removes all late braking. A
later pipe-contact calculation cannot rescue an earlier shelf landing.
For completeness, if the shelf were incorrectly ignored, the first proposal
would reach frame764 pre-X195.875/Y173 and suffer a side ejection to194.875.
That hypothetical pipe calculation is not an attainable prediction for this
history; the shelf has already interrupted its arc.

## Bounded conclusion and reopening gate

For these final-jump profiles, floor contact by 765 requires clearing the
shelf-height sample by 753 with integer X at least 173. Even granting the
**original, faster facing-2 horizontal prefix** and removing all late braking
gives only X170.875 at 753: a **2.125-pixel deficit** to the ordinary shelf-clear
gate. The proposed facing-1 prefix is another 2.5 pixels behind, at168.375.
The fixed earlier-jump/facing substitutions therefore do not justify an
emulator pilot, and the apparent 1/16-pixel side-pipe deficit is not the
decisive prerequisite.

E028's 73-entry family varied the entrance/first jump through706 and then
restored the original707+ tail. E012's side-pipe probes began752–764. Neither
is claimed to have emulated the substitutions audited here. This note closes
only these ordinary shelf-and-jump variants. A genuinely earlier/faster ledge
state or another verified shelf interaction could reopen the question; no
general optimality or exhaustive early-input result is asserted. An earlier
entry would still need comparable next-section timing and original-start
validation before being called a run-time improvement.
