"""Build index.html from the portrait manifest and the game template."""

import json
from base64 import b64encode
from html import escape
from pathlib import Path


TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
PHOTO_DIR = ROOT / "portraits"


def build():
    portraits = json.loads((PHOTO_DIR / "credits.json").read_text(encoding="utf-8"))
    faces = {}
    seen_ids = set()
    credits = []
    for portrait in portraits:
        name = portrait["name"]
        path = PHOTO_DIR / f"{portrait['id']}.webp"
        if name in faces or portrait["id"] in seen_ids or not path.is_file():
            raise ValueError(f"Duplicate label or missing portrait for {name}")
        seen_ids.add(portrait["id"])
        faces[name] = "data:image/webp;base64," + b64encode(path.read_bytes()).decode("ascii")

        source = escape(portrait["source"], quote=True)
        license_url = escape(portrait["license_url"], quote=True)
        license_name = escape(portrait["license"])
        artist = escape(portrait["artist"])
        credits.append(
            f'<li><a href="{source}">{escape(name)} photo</a> by {artist} · '
            f'<a href="{license_url}">{license_name}</a></li>'
        )

    if len(faces) < 30:
        raise ValueError("The board requires at least 30 unique portraits")

    template = (TOOLS / "template.html").read_text(encoding="utf-8")
    for marker in ("/*FACES*/", "<!--PHOTO_CREDITS-->"):
        if template.count(marker) != 1:
            raise ValueError(f"Expected one {marker} marker")
    face_json = json.dumps(faces, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    page = template.replace("/*FACES*/", face_json)
    page = page.replace("<!--PHOTO_CREDITS-->", "\n      ".join(credits))
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"Built index.html with {len(faces)} portraits")


if __name__ == "__main__":
    build()
