from pathlib import Path
import hashlib
import re
import xml.etree.ElementTree as ET

readme = Path("README.md")
text = readme.read_text(encoding="utf-8")
for name in ("arctic-card.svg", "arctic-languages.svg"):
    data = Path(name).read_bytes()
    ET.fromstring(data)
    digest = hashlib.sha256(data).hexdigest()[:16]
    pattern = r'src="(?:\./|https://raw\.githubusercontent\.com/ChimeraGaming/ChimeraGaming/main/)' + re.escape(name) + r'(?:\?[^" ]*)?"'
    url = f'https://raw.githubusercontent.com/ChimeraGaming/ChimeraGaming/main/{name}?v={digest}'
    text, count = re.subn(pattern, lambda _: f'src="{url}"', text)
    if count != 1:
        raise RuntimeError(f"Expected one README reference to {name}, found {count}")
readme.write_text(text, encoding="utf-8")
