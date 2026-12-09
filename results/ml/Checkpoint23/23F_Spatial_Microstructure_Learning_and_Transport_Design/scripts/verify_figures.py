"""Inspect PDF structure, editable SVG text, and raster dimensions; render both contact sheets."""
from pathlib import Path
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from PIL import Image

try:
    import pymupdf as pdf
except ImportError:
    local_tools=Path("D:/Research/BatteryCathode/envs/cp22p-report-tools")
    if not local_tools.is_dir():
        raise
    sys.path.append(str(local_tools))
    import pymupdf as pdf

from figures import TITLES

root=Path(__file__).resolve().parents[1]
fig=root/"figures"
report={}
sheet=pdf.open()
for mode in ("Journal","Presentation"):
    page=sheet.new_page(width=1360,height=960)
    page.insert_text((36,43),f"Checkpoint 23F   |   {mode}",fontname="hebo",fontsize=29,color=(.09,.1,.11))
    for i,stem in enumerate(TITLES):
        base=fig/mode/stem
        with pdf.open(base.with_suffix(".pdf")) as doc:
            assert len(doc)==1 and len(doc[0].get_text().strip())>35 and len(doc[0].get_drawings())>5
            rect=doc[0].rect
            target=pdf.Rect(32+i%2*657,66+i//2*286,670+i%2*657,329+i//2*286)
            page.show_pdf_page(target,doc,0)
            thumbnail=doc[0].get_pixmap(matrix=pdf.Matrix(.92,.92),alpha=False)
            thumbnail.save(root/"runs"/f"PDFQC_{mode}_{stem}.png")
        with Image.open(base.with_suffix(".png")) as png:
            dpi=png.info["dpi"]
            assert min(dpi)>=599.9 and max(abs(png.size[i]-[rect.width,rect.height][i]/72*600) for i in (0,1))<2
            if mode=="Presentation":
                assert abs(png.width/png.height-16/9)<1e-9
            dimensions=list(png.size)
        svg=ET.parse(base.with_suffix(".svg")).getroot()
        assert sum(node.tag.endswith("}text") for node in svg.iter())>10
        report[f"{mode}/{stem}"]=dict(
            pdf_points=[rect.width,rect.height],png_pixels=dimensions,png_dpi=list(dpi),
            svg_text_nodes=sum(node.tag.endswith("}text") for node in svg.iter()),
            sha256={ext:hashlib.sha256(base.with_suffix("."+ext).read_bytes()).hexdigest()
                    for ext in ("pdf","svg","png")})
    page.insert_text((36,940),"Original Checkpoint 23F figures | Steady solid-state diffusion simulations", fontsize=11)
    page.get_pixmap(alpha=False).save(fig/f"Contact_Sheet_{mode}.png")
sheet.save(fig/"Contact_Sheets.pdf",garbage=4,deflate=True)
(fig/"Export_Manifest.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(f"Verified {len(report)} layouts and {len(report)*3} exports")
