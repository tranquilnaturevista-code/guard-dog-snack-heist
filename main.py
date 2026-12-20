"""Deliver the snack-heist picture to the bounty runner.

The finished cartoon lives next to this script as ``entry.png``. All
this program does is place an exact, byte-for-byte copy of it in the
output folder the runner reads from, then sanity-check the copy
against the competition caps (a whole PNG, at most 1024x1024 pixels
and at most 1 MiB). No redrawing, no re-encoding, no network: the
picture the judges see is precisely the one stored in this repo, and
every run produces identical output.
"""

import os
import shutil
import sys
from pathlib import Path

PICTURE_NAME = "entry.png"
DEFAULT_OUTPUT = "/output"
MAX_SIDE = 1024
MAX_BYTES = 1_048_576  # 1 MiB


def output_folder() -> Path:
    """Where the copy goes: $MAKEFUN_OUTPUT_DIR, else /output."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT)


def check_png(path: Path) -> tuple[int, int]:
    """Return (width, height), or exit loudly if the file breaks a cap."""
    blob = path.read_bytes()
    if len(blob) > MAX_BYTES:
        sys.exit(f"ERROR: {path} is {len(blob)} bytes, over the 1 MiB cap")
    if blob[:8] != b"\x89PNG\r\n\x1a\n" or blob[12:16] != b"IHDR":
        sys.exit(f"ERROR: {path} is not a PNG with an IHDR header")
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    if width > MAX_SIDE or height > MAX_SIDE:
        sys.exit(f"ERROR: {path} is {width}x{height}, over the 1024 cap")
    if (width, height) != (MAX_SIDE, MAX_SIDE):
        # The gate wants exactly 1024x1024, not merely at most that.
        sys.exit(f"ERROR: {path} is {width}x{height}, not exactly 1024x1024")
    return width, height


def main() -> None:
    source = Path(__file__).resolve().parent / PICTURE_NAME
    if not source.is_file():
        sys.exit(f"ERROR: {PICTURE_NAME} not found next to main.py")

    folder = output_folder()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / PICTURE_NAME
    shutil.copyfile(source, target)

    if target.stat().st_size != source.stat().st_size:
        sys.exit("ERROR: copied file size differs from the original")

    width, height = check_png(target)
    print(f"Wrote {target}: {width}x{height}, {target.stat().st_size} bytes")


if __name__ == "__main__":
    main()
