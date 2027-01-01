"""Build a compact figure index by rendering pages of the original PDFs."""
from pathlib import Path
import sys,io
import pypdfium2 as pdf
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
def overview():
    names=[('figures/'+n+'.pdf',0)for n in ('01_structure','02_surface','03_section','04_location','05_detection')]
    names+=[('ebsd/Site5.pdf',j)for j in range(4)]+[('experiment/experiments.pdf',0)]
    sheet=Image.new('RGB',(1512,2992),'#ecf1f5')
    for j,(f,n)in enumerate(names):
        with pdf.PdfDocument(ROOT/f)as doc:
            page=doc[n];w,h=page.get_size()
            tile=page.render(scale=min(728/w,576/h)).to_pil()
            x=12+(j%2)*750;y=12+(j//2)*596
            ImageDraw.Draw(sheet).rectangle([x,y,x+737,y+583],fill='white')
            sheet.paste(tile,(x+(738-tile.width)//2,y+(584-tile.height)//2))
    b=io.BytesIO();sheet.save(b,format='PNG',optimize=True)
    return b.getvalue()
if __name__=='__main__':
    with open(sys.argv[1],'xb')as f:f.write(overview())
