import base64
import io
import json
import os
import re

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(ROOT, "images")
HTML_PATH = os.path.join(ROOT, "index.html")

icons = {}
for name in sorted(os.listdir(IMAGE_DIR)):
    if not name.endswith(".png"):
        continue
    uuid = name[:-4]
    image = Image.open(os.path.join(IMAGE_DIR, name)).convert("RGBA")
    buffer = io.BytesIO()
    image.save(buffer, format="WEBP", quality=80, method=6)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    icons[uuid] = "data:image/webp;base64," + encoded

block = "    const ICONS = " + json.dumps(icons, ensure_ascii=True) + ";\n"
html = open(HTML_PATH, encoding="utf-8").read()
if "const ICONS = " in html:
    html = re.sub(r"    const ICONS = \{.*?\};\n", block, html, count=1, flags=re.S)
else:
    html = html.replace("    function iconUrl(item) {", block + "\n    function iconUrl(item) {", 1)

html = html.replace(
    '      return `images/${item.uuid}.png`;',
    "      return ICONS[item.uuid];",
)
open(HTML_PATH, "w", encoding="utf-8", newline="\n").write(html)
print("embedded", len(icons), "icons", "html", os.path.getsize(HTML_PATH))
