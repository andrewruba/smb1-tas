#!/usr/bin/env python3
"""Convert the pinned destroyer3886 donor's inputs; this does not verify playback."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "local/reference/destroyer3886-no-walk-10643S.bk2"
OUTPUT = ROOT / "local/reference/destroyer3886-no-walk-10643S.fm2"
SOURCE_SHA256 = "751f47bab6000d4978b587618c6e5b90df5e1ba27c8fd586df2fa98f7f05217c"
ROM_SHA1 = "ea343f4e445a9050d4b4fbac2c77d0693b1d0922"
ROM_PAYLOAD_MD5 = "8e3630186e35d477231bf8fd50e54cdd"
INPUT_ROWS = 29193
MEMBERS = {
    "BizState 1.0", "BizVersion.txt", "Header.txt", "Comments.txt",
    "Subtitles.txt", "SyncSettings.json", "Input Log.txt",
}
LOG_KEY = (
    "LogKey:#Power|Reset|#P1 Up|P1 Down|P1 Left|P1 Right|P1 Start|"
    "P1 Select|P1 B|P1 A|#P2 Up|P2 Down|P2 Left|P2 Right|P2 Start|"
    "P2 Select|P2 B|P2 A|"
)
BK_BUTTONS = "UDLRSsBA"
FM_BUTTONS = "RLDUTSBA"
# Each FM2 position points to its corresponding BK2 position. Start is T in FM2.
FM_FROM_BK = (3, 2, 1, 0, 4, 5, 6, 7)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def convert_pad(value):
    require(len(value) == 8, "Expected eight controller positions")
    require(all(char in (".", expected) for char, expected in zip(value, BK_BUTTONS)),
            "Unexpected BK2 controller character or position")
    return "".join(button if value[index] != "." else "."
                   for button, index in zip(FM_BUTTONS, FM_FROM_BK))


def reconstruct(source=SOURCE):
    raw = source.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SOURCE_SHA256,
            "BK2 checksum does not match the pinned source")
    with zipfile.ZipFile(source) as archive:
        names = archive.namelist()
        require(len(names) == len(MEMBERS) and set(names) == MEMBERS,
                "Unexpected archive members, duplicate entry, or starting state")
        require(archive.read("BizState 1.0") == b"2\r\n",
                "Unexpected BizState format marker")
        require(archive.read("BizVersion.txt") == b"Version 2.10\r\n",
                "Unexpected source emulator version")
        header = {}
        for line in archive.read("Header.txt").decode("utf-8").splitlines():
            if not line:
                continue
            key, separator, value = line.partition(" ")
            require(separator and key not in header, "Malformed or duplicate header")
            header[key] = value
        require(header.get("Platform") == "NES" and header.get("Core") == "NesHawk",
                "Expected NES/NesHawk source")
        require(header.get("SHA1", "").lower() == ROM_SHA1, "Source ROM SHA1 mismatch")
        require(header.get("emuVersion") == "Version 2.10", "Source version mismatch")
        require(not any("savestate" in key.lower() or "saveram" in key.lower()
                        for key in header), "Starting-state header is unsupported")
        sync = json.loads(archive.read("SyncSettings.json"))["o"]
        require(sync["RegionOverride"] == 0 and sync["InitialWRamStatePattern"] == [],
                "Unexpected region or initial WRAM settings")
        require(sync["Controls"] == {
            "Famicom": False, "NesLeftPort": "ControllerNES",
            "NesRightPort": "ControllerNES", "FamicomExpPort": "UnpluggedFam",
        }, "Expected two standard NES controllers")
        lines = archive.read("Input Log.txt").decode("ascii").splitlines()
    require(lines[:2] == ["[Input]", LOG_KEY] and lines[-1:] == ["[/Input]"],
            "Unexpected input-log envelope or controller schema")
    rows = lines[2:-1]
    require(len(rows) == INPUT_ROWS, "Unexpected input-row count")
    converted = []
    for frame, line in enumerate(rows, 1):
        parts = line.split("|")
        require(len(parts) == 5 and parts[0] == parts[4] == "",
                "Malformed input row " + str(frame))
        require(parts[1] == "..", "Power/reset command at row " + str(frame))
        converted.append("|0|" + convert_pad(parts[2]) + "|" + convert_pad(parts[3]) + "||\n")
    checksum = base64.b64encode(bytes.fromhex(ROM_PAYLOAD_MD5)).decode("ascii")
    # No savestate or reset is introduced: both formats start from power-on.
    fm_header = [
        "version 3", "emuVersion 0", "rerecordCount " + header["rerecordCount"],
        "palFlag 0", "romFilename Super Mario Bros. (Japan, USA)",
        "romChecksum base64:" + checksum, "fourscore 0", "port0 1", "port1 1", "port2 0",
        "comment author destroyer3886",
        "comment source https://tasvideos.org/10643S",
        "comment source_format BizHawk 2.10 NesHawk BK2; source header author: " + header["Author"],
        "comment source_sha256 " + SOURCE_SHA256,
        "comment conversion E060 input-only conversion; power-on; no reset inserted; playback unverified",
        "",
    ]
    return ("\n".join(fm_header) + "\n" + "".join(converted)).encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="Reconstruct and compare the existing FM2 without writing")
    args = parser.parse_args()
    try:
        converted = reconstruct()
        if args.check:
            require(OUTPUT.read_bytes() == converted, "Existing FM2 differs from exact conversion")
        else:
            # Preserve any existing donor rather than overwriting evidence.
            with OUTPUT.open("xb") as destination:
                destination.write(converted)
        print(json.dumps({
            "status": "checked" if args.check else "created",
            "source_sha256": SOURCE_SHA256,
            "output": OUTPUT.relative_to(ROOT).as_posix(),
            "output_sha256": hashlib.sha256(converted).hexdigest(),
            "input_rows": INPUT_ROWS,
            "start": "power-on; no savestate or reset command",
            "playback_verified": False,
        }, indent=2))
    except (ValueError, KeyError, TypeError, OSError, zipfile.BadZipFile) as exc:
        parser.exit(1, "Conversion error: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
