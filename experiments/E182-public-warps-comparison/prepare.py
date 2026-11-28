#!/usr/bin/env python3
"""Adapt public, original-start NES movies to the timing verifier's pad layout."""

from hashlib import sha256
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E182"
REFERENCE = ROOT / "local/reference"
CHECKSUM = b"romChecksum base64:jjYwGG411HcjG/j9UOVM3Q=="
DONORS = {
    "dj-incendration": ("72467714410344781", 17868, "f7d87450c33ed42f940224cfec65349827318b50dfb1dc5a489aa8b9c2ab364e"),
    "flamexx": ("638803295557458382", 18392, "ebd558f126a63b5f09cd1e751a58726c4227300e7da8c8b47c02f79e8126b437"),
    "cpt32": ("638793576281100478", 17885, "1b0c4c5a0b54f4f7794d17e432234a7c65b59c65345d29c253570be8da03a7d5"),
}


def adapt(data, expected_rows):
    lines = data.splitlines(keepends=True)
    headers = [line.rstrip() for line in lines if not line.startswith(b"|")]
    assert {b"version 3", b"palFlag 0", b"port0 1", b"port1 0", b"port2 0", CHECKSUM} <= set(headers)
    assert not any(line.startswith(b"savestate ") for line in headers)
    assert sum(line.startswith(b"|") for line in lines) == expected_rows

    result = []
    for line in lines:
        if line.startswith(b"|"):
            parts = line.split(b"|")
            assert len(parts) == 6 and not parts[3]
            parts[3] = b"........"
            result.append(b"|".join(parts))
        elif line.startswith(b"port1 "):
            assert line.rstrip() == b"port1 0"
            result.append(b"port1 1" + line[7:])
        else:
            result.append(line)
    return b"".join(result)


def main():
    sys.path.insert(0, str(ROOT / "scripts"))
    from try_inputs import read_movie

    OUT.mkdir(parents=True, exist_ok=True)
    for name, (entry, rows, expected_sha) in DONORS.items():
        source = (REFERENCE / f"{name}-warps-{entry}.fm2").read_bytes()
        assert sha256(source).hexdigest() == expected_sha
        target = OUT / f"{name}.fm2"
        data = adapt(source, rows)
        if target.exists():
            assert target.read_bytes() == data
        else:
            with target.open("xb") as stream:
                stream.write(data)
        _, _, _, inputs = read_movie(target)
        assert len(inputs) == rows and all(second == 0 for _, _, second in inputs)
        print(name, rows, sha256(data).hexdigest())


if __name__ == "__main__":
    main()
