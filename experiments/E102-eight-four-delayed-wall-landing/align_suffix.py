#!/usr/bin/env python3
"""Start R000's fish-room inputs on the corresponding playable update."""

from pathlib import Path
import sys

from support import OUT, ROOT, digest


sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs import read_movie


BASELINE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
CANDIDATE = Path(__file__).with_name("candidates") / "delayed-airborne-landing.fm2"
BASELINE_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
CANDIDATE_SHA256 = "f7ec56b413be8ebdb020406496530daafd8e0fb93544845533d9ea5f9e524488"


def main():
    assert digest(BASELINE) == BASELINE_SHA256 and digest(CANDIDATE) == CANDIDATE_SHA256
    _, prefix_lines, prefix_indices, prefix = read_movie(CANDIDATE)
    _, reference_lines, reference_indices, reference = read_movie(BASELINE)
    baseline_ready, candidate_ready = 16354, 16355
    assert all(command == 0 for command, _, _ in reference[baseline_ready:])
    assert all(row[2] == 0 for row in prefix[candidate_ready:] + reference[baseline_ready:])
    output = OUT / "fish-inputs-aligned.fm2"
    with output.open("xb") as stream:
        stream.writelines(prefix_lines[:prefix_indices[candidate_ready]])
        stream.writelines(reference_lines[index] for index in reference_indices[baseline_ready:])
    _, _, _, result = read_movie(output)
    assert result[:candidate_ready] == prefix[:candidate_ready]
    assert result[candidate_ready:] == reference[baseline_ready:]
    print(f"{output}: {digest(output)}")


if __name__ == "__main__":
    main()
