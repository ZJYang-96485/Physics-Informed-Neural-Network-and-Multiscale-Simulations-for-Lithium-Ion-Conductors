"""Proof sheet from the four single-page, final PDF exports. Needs pypdfium2, pillow."""
from pathlib import Path
import sys,pypdfium2 as pdf
from PIL import Image, ImageDraw, ImageFont
P=Path(__file__).resolve().parent
labels=['Surface exchange at interruption','Voltage during extraction','Recovery and loading history','MJ1 under voltage control']
W,H=1160,1130
canvas=Image.new('RGB',(2*W,2*H),'#eff3f6')
draw=ImageDraw.Draw(canvas)
ft=ImageFont.truetype('arialbd.ttf',35)
for i,p in enumerate(sorted(P.glob('0?_*.pdf'))):
 doc=pdf.PdfDocument(str(p));assert len(doc)==1
 src=doc[0].render(scale=2.4).to_pil().convert('RGB')
 x=i%2*W;y=i//2*H
 draw.rectangle((x+12,y+12,x+W-12,y+H-12),fill='white')
 draw.text((x+49,y+36),str(i+1).zfill(2)+'    '+labels[i],font=ft,fill='#193650')
 src.thumbnail((W-75,H-135),Image.Resampling.LANCZOS)
 canvas.paste(src,(x+(W-src.width)//2,y+86+(H-90-src.height)//2))
canvas.save(P/'Contact.png',dpi=(300,300))
canvas.thumbnail((1350,1350))
if len(sys.argv)>1:canvas.save(sys.argv[1])
