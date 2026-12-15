"""Typeset the Markdown report, preserving vector equations and linked references."""
from pathlib import Path
import sys,io,re,os,subprocess,tempfile,json
from xml.sax.saxutils import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from pypdf import PdfReader,PdfWriter,Transformation
R=Path(__file__).resolve().parents[1]
font=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
for label,file in [('T','times'),('TB','timesbd'),('TI','timesi'),('TBI','timesbi'),('A','arial'),('AB','arialbd')]:
    pdfmetrics.registerFont(TTFont(label,str(font/(file+'.ttf'))))
pdfmetrics.registerFontFamily('T',normal='T',bold='TB',italic='TI',boldItalic='TBI')
N='#152a39';B='#172329';G='#076c70';S='#495f6b';L='#bbc9cc'
doc=(R/'Physics_informed_transport.md').read_text(encoding='utf8')
title=doc.splitlines()[0][2:]
pages=re.split(r'^## ',doc,flags=re.M)[1:]
expressions=re.findall(r'\$\$\s*(.*?)\s*\$\$',doc,re.S)
assert len(pages)==9 and len(expressions)==31
tmp=tempfile.TemporaryDirectory()
path=Path(tmp.name)
(path/'eq.json').write_text(json.dumps(expressions))
subprocess.run([sys.argv[1] if len(sys.argv)>1 else sys.executable,'-c',r"""
import sys,json,matplotlib as mpl
from pathlib import Path
from matplotlib import mathtext,font_manager
mpl.rcParams.update({'mathtext.fontset':'stix','pdf.fonttype':42})
d=Path(sys.argv[1])
for i,x in enumerate(json.loads((d/'eq.json').read_text())):
    if i+1 in [1,4,5,8,11,12,14,15,20,21,22,25,26,27,29,31]:x=x.replace(r'\frac',r'\dfrac')
    mathtext.math_to_image('$'+x+'$',d/f'{i}.pdf',prop=font_manager.FontProperties(size=13.8),format='pdf',color='#112534')
""",str(path)],check=True)
w=PdfWriter();w.add_metadata({'/Title':title,'/Subject':'MSE 404 MAC | Equations and numerical verification','/Author':'Computational materials project'})
def line(y,color=L,width=.55):
    c.setStrokeColor(HexColor(color));c.setLineWidth(width);c.line(72,y,540,y)
def text(x,y,t,font='A',size=9,color=N,where='left'):
    c.setFillColor(HexColor(color));c.setFont(font,size)
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[where](x,y,t)
def par(t,font='T',size=12,lead=14.8,col=B,after=7):
    global y
    t=escape(t)
    for a,b in [('LiCoO₂','LiCoO<sub>2</sub>'),('10⁻¹⁴','10<super>−14</super>'),('10⁻¹²','10<super>−12</super>'),
                ('10⁻¹¹','10<super>−11</super>'),('10⁻¹⁰','10<super>−10</super>'),('10⁻⁹','10<super>−9</super>'),
                ('10⁻⁸','10<super>−8</super>'),('log₁₀','log<sub>10</sub>'),('ᵀ','<super>T</super>'),('c⁻','c<super>−</super>'),('c⁺','c<super>+</super>')]:
        t=t.replace(a,b)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    t=re.sub(r'\*(.+?)\*',r'<i>\1</i>',t)
    t=re.sub(r'\[([^\]]+)\]\((https://.*?)\)',r'<a href="\2" color="#006d75">\1</a>',t)
    p=Paragraph(t,ParagraphStyle('body',fontName=font,fontSize=size,leading=lead,textColor=HexColor(col),splitLongWords=False))
    h=p.wrap(468,800)[1];y-=h;p.drawOn(c,72,y);y-=after
sections=['Anisotropic diffusion','Grain boundaries','Finite elements','Physical prior','Multi-fidelity model','Uncertainty','Evaluation','EBSD processing','Sources']
offsets=[]
for j,s in enumerate(pages):
    buf=io.BytesIO();c=Canvas(buf,pagesize=(612,792))
    text(72,744,'MSE 404 MAC','AB',9,G)
    text(150,744,'COMPUTATIONAL MATERIALS SCIENCE','A',8.6,S)
    text(540,744,sections[j].upper(),'AB',8.7,N,'right')
    line(734);line(56)
    text(72,39,title,'A',8.8,S)
    text(540,39,f'{j+1}   /   {len(pages)}','AB',8.7,N,'right')
    y=720;objs=[]
    blocks=s.strip().split('\n\n')
    if j==0:
        par(title,'TB',21.5,24,N,11)
        par(blocks[0],'AB',12.6,15.2,G,8)
    else:par(blocks[0],'TB',18.5,21,N,10)
    for t in blocks[1:]:
        if t.startswith('### '):
            y-=2;par(t[4:],'TB',13.7,16,G,5)
        elif t.startswith('$$'):
            i=expressions.index(t.strip().strip('$').strip())
            o=PdfReader(str(path/f'{i}.pdf')).pages[0]
            a,b=float(o.mediabox.width),float(o.mediabox.height)
            scale=min(1,409/a);a*=scale;b*=scale
            if scale<.9:print('Equation reduced:',i+1,round(scale,3))
            y-=b+3
            objs.append((o,(612-a)/2,y,scale))
            text(537,y+b/2-4,'('+str(i+1)+')','T',11,S,'right')
            y-=10
        elif t.startswith('['):par(t,'T',10.6,12.1,B,4.5)
        else:par(t,lead=14.1 if j>=7 else 14.8)
    print('Page',j+1,'ends at',round(y,1))
    offsets.append(y)
    c.showPage();c.save();page=PdfReader(buf).pages[0]
    for obj,x0,y0,scale in objs:page.merge_transformed_page(obj,Transformation().scale(scale).translate(x0,y0))
    w.add_page(page)
for j,s in enumerate(sections):w.add_outline_item(s,j)
assert min(offsets)>63
w.write(str(R/'Physics_informed_transport.pdf'))
tmp.cleanup()
