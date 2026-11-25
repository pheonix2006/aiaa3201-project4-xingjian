"""Check the compiled, portable manuscript and render a contact sheet for every page."""
from pathlib import Path
import hashlib
import json
import re
import zipfile
import fitz
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
parts = ["paper.tex", "generation.tex", "discussion.tex", "references.tex"]
sources = "\n".join((root / name).read_text(encoding="utf-8-sig") for name in parts)
cited = {name for group in re.findall(r"\\cite\{([^}]+)\}", sources) for name in group.split(",")}
listed = set(re.findall(r"\\bibitem\{([\w-]+)\}", sources))
assert cited == listed and len(cited) >= 31, "Mismatch between bibliography and citations"
figure_files = re.findall(r"\\pic\{(figs/[^}]+)\}", sources)
figure_files += re.findall(r"\\includegraphics\[[^]]+\]\{(paper-assets/[^}]+)\}", sources)
assert all((root / name).is_file() for name in figure_files)
log = (root / "paper.log").read_text(encoding="utf-8", errors="replace")
assert not any(s in log for s in ["undefined references", "LaTeX Error", "Overfull \\hbox", "Overfull \\vbox"])
doc = fitz.open(root / "paper.pdf")
texts = [page.get_text() for page in doc]
body_pages = next(i for i, text in enumerate(texts) if text.startswith("References"))
assert 6 <= body_pages <= 8
assert not any(s in "".join(texts) for s in ("??", "Figure in preparation", "\ufffd"))
output = root / "paper-source.zip"
with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for name in [*parts, "cvpr.sty", "BUILD.md", *figure_files]:
        archive.write(root / name, arcname=name)
with zipfile.ZipFile(output) as archive:
    assert archive.testzip() is None
thumbs = []
for page in doc:
    pixmap = page.get_pixmap(matrix=fitz.Matrix(.70, .70), alpha=False)
    thumbs.append(Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples))
for first in range(0, len(thumbs), 4):
    width, height = thumbs[0].size
    sheet = Image.new("RGB", (2*(width+12), 2*(height+22)), "#d9dfe1")
    for j, image in enumerate(thumbs[first:first+4]):
        x, y = (j%2)*(width+12)+6, (j//2)*(height+22)
        sheet.paste(image, (x, y+16))
        ImageDraw.Draw(sheet).text((x,y), f"PAGE {first+j+1}", fill="black")
    sheet.save(root / "qa" / f"sheet-{first//4+1}.jpg", quality=92)
report = dict(body_pages=body_pages, reference_pages=len(doc)-body_pages, cited_works=len(cited),
              figures=figure_files, pdf_sha256=hashlib.sha256((root/"paper.pdf").read_bytes()).hexdigest(),
              source_archive_sha256=hashlib.sha256(output.read_bytes()).hexdigest())
(root / "qa" / "validation.json").write_text(json.dumps(report,indent=2)+"\n", encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))

