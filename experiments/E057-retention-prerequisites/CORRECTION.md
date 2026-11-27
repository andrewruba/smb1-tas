# Combined report format correction

The initial `check.py` failed after the turns and cadence artifact checks passed.
It assumed every arm prints a JSON summary, but cadence's documented successful
output is a plain `PASS` line. `json.loads` raised before the final-room check.
The empty redirected output is not evidence of a completed combined check.

`check_v2.py` preserves each arm's exact stdout as text. It still requires exit0,
empty stderr, every source/package hash and each arm's byte-exact facts check.
`definition-v2.json` pins the original definition and all its unchanged files
alongside the new collector. No game inputs, source facts or bounds changed.

The initial failure is retained in `check-attempts.json`; use the corrected
command after committing its definition:

```sh
python3 experiments/E057-retention-prerequisites/check_v2.py
```
