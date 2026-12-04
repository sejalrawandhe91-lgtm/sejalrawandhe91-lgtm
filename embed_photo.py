"""Embed a local portrait image directly into assets/header-system.svg as a base64 data URI.

GitHub strips external image fetches inside README SVGs, so embedding the photo
as a base64 data URI guarantees your portrait renders inside PROFILE.IMG.

Usage:
    python embed_photo.py path/to/your-photo.jpg
"""

import base64
import mimetypes
import re
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python embed_photo.py <path-to-photo>")
        sys.exit(1)

    photo_path = Path(sys.argv[1]).expanduser().resolve()
    if not photo_path.is_file():
        print(f"Error: file not found: {photo_path}")
        sys.exit(1)

    mime, _ = mimetypes.guess_type(photo_path.name)
    if mime not in {"image/jpeg", "image/png", "image/webp"}:
        mime = "image/jpeg"

    encoded = base64.b64encode(photo_path.read_bytes()).decode("ascii")
    data_uri = f"data:{mime};base64,{encoded}"

    svg_path = Path(__file__).parent / "assets" / "header-system.svg"
    svg_text = svg_path.read_text(encoding="utf-8")

    replacement = (
        "<!-- PHOTO_SLOT_START -->\n"
        f'    <image x="38" y="78" width="316" height="300" '
        f'preserveAspectRatio="xMidYMid slice" href="{data_uri}" />\n'
        "    <!-- PHOTO_SLOT_END -->"
    )

    updated, count = re.subn(
        r"<!-- PHOTO_SLOT_START -->.*?<!-- PHOTO_SLOT_END -->",
        replacement,
        svg_text,
        flags=re.DOTALL,
    )

    if count != 1:
        print("Error: could not find PHOTO_SLOT markers in assets/header-system.svg")
        sys.exit(1)

    svg_path.write_text(updated, encoding="utf-8")
    print(f"Embedded {photo_path.name} into {svg_path}")


if __name__ == "__main__":
    main()
