#!/usr/bin/env python3
"""Replace inherited raster media in the public PPTX with project-owned assets."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
PRESENTATION = ROOT / "presentation" / "Schlag-das-Vorlage.pptx"
REPLACEMENTS = {
    "ppt/media/image1.png": ROOT / "assets" / "images" / "emblem.png",
    "ppt/media/image2.png": ROOT / "assets" / "images" / "speaker.png",
    "ppt/media/image3.PNG": ROOT / "assets" / "images" / "Layout.PNG",
}
def main() -> None:
    temporary = PRESENTATION.with_suffix(".pptx.tmp")
    replacement_data = {
        name: path.read_bytes() for name, path in REPLACEMENTS.items()
    }

    with ZipFile(PRESENTATION, "r") as source, ZipFile(
        temporary, "w", ZIP_DEFLATED
    ) as target:
        existing = set(source.namelist())
        missing = set(REPLACEMENTS) - existing
        if missing:
            raise RuntimeError(f"PPTX media entries missing: {sorted(missing)}")

        for item in source.infolist():
            data = replacement_data.get(item.filename, source.read(item.filename))
            target.writestr(
                item,
                data,
            )

    with ZipFile(temporary, "r") as check:
        broken = check.testzip()
        if broken:
            temporary.unlink(missing_ok=True)
            raise RuntimeError(f"Broken PPTX ZIP entry: {broken}")

    temporary.replace(PRESENTATION)
    print(f"Updated {PRESENTATION.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
