"""Compose the review packet with live text and embedded vector figure pages.

Run with reportlab and pypdf installed. An optional first argument names the Python interpreter
with matplotlib for equation typesetting. Times New Roman and Arial are used on Windows.
"""
from pathlib import Path
import sys,io,re,os,subprocess,tempfile,json,csv
from xml.sax.saxutils import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from pypdf import PdfReader,PdfWriter,Transformation
R=Path(__file__).resolve().parents[1];P=R/'figures'
font=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
for label,file in [('T','times'),('TB','timesbd'),('TI','timesi'),('TBI','timesbi'),('A','arial'),('AB','arialbd')]:
    pdfmetrics.registerFont(TTFont(label,str(font/(file+'.ttf'))))
pdfmetrics.registerFontFamily('T',normal='T',bold='TB',italic='TI',boldItalic='TBI')
N='#152a39';B='#172329';G='#007268';S='#495f6b';L='#bbc9cc'
m=(R/'Methodology.md').read_text(encoding='utf8')
intro,refs=m.split('## References')
s=re.split(r'^### ',intro,flags=re.M)[1:]
fig=re.split(r'^## Figure ',(R/'Figure_descriptions.md').read_text(encoding='utf8'),flags=re.M)[1:]
assert len(s)==5 and len(fig)==4
temp=tempfile.TemporaryDirectory()
scratch=Path(temp.name)
expressions=re.findall(r'\$\$\s*(.*?)\s*\$\$',m,re.S)
subprocess.run([sys.argv[1] if len(sys.argv)>1 else sys.executable,'-c',r"""
import sys,json,matplotlib as mpl
from pathlib import Path
from matplotlib import mathtext,font_manager
mpl.rcParams.update({'mathtext.fontset':'stix','pdf.fonttype':42})
for i,x in enumerate(json.loads(sys.argv[2])):
    mathtext.math_to_image('$'+x+'$',Path(sys.argv[1])/('eq%d.pdf'%i),prop=font_manager.FontProperties(size=13.3),format='pdf',color='#142733')
""",str(scratch),json.dumps(expressions)],check=True)
w=PdfWriter();w.add_metadata({'/Title':'Learning directional lithium transport from polycrystalline microstructures | MSE 404 MAC','/Subject':'Machine learning methods and scientific figures'})
def line(y,color=L,width=.55):
    c.setStrokeColor(HexColor(color));c.setLineWidth(width);c.line(72,y,540,y)
def text(x,y,t,font='A',size=9,color=N,where='left'):
    c.setFillColor(HexColor(color));c.setFont(font,size)
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[where](x,y,t)
def start(i,k):
    global c,buf,y,assets,pg
    pg=i;buf=io.BytesIO();c=Canvas(buf,pagesize=(612,792));assets=[]
    text(72,744,'MSE 404 MAC', 'AB',9,G)
    text(149,744,'COMPUTATIONAL MATERIALS SCIENCE','A',8.6,S)
    text(540,744,k,'AB',8.7,N,'right')
    line(734)
    line(56)
    text(72,39,'Machine learning for directional lithium transport','A',8.8,S)
    text(540,39,f'{i}   /   7','AB',8.7,N,'right')
    y=720
def end():
    print('Page',pg,'content ends at y',round(y,2))
    assert y>=63, (pg,y)
    c.showPage();c.save();page=PdfReader(buf).pages[0]
    for obj,x0,y0,scale in assets:page.merge_transformed_page(obj,Transformation().scale(scale).translate(x0,y0))
    w.add_page(page)
def par(t,font='T',size=12,lead=14.05,col=B,after=7.5,dx=0):
    global y
    t=escape(t).replace('LiCoO₂','LiCoO<sub>2</sub>').replace('10⁻⁹','10<super>−9</super>').replace('10⁻⁸','10<super>−8</super>').replace('log₁₀','log<sub>10</sub>')
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    t=re.sub(r'\*(.+?)\*',r'<i>\1</i>',t)
    t=re.sub(r'\[(doi.org/.*?)\]\((https://.*?)\)',r'<a href="\2" color="#006d75">\1</a>',t)
    p=Paragraph(t,ParagraphStyle('body',fontName=font,fontSize=size,leading=lead,textColor=HexColor(col),splitLongWords=False,
        allowWidows=0,allowOrphans=0))
    h=p.wrap(468-dx,800)[1];y-=h;p.drawOn(c,72+dx,y);y-=after
def heading(t,after=10):
    lines=t.split('<br/>')
    for i,part in enumerate(lines):par(part.strip(),'TB',18.5,20.6,N,after if i==len(lines)-1 else 0)
def section(i):
    global y
    head,body=s[i].strip().split('\n\n',1)
    par(head,'TB',13.4,15.8,G,6)
    for t in body.strip().split('\n\n'):
        if t.startswith('$$'):
            n=expressions.index(t.strip('$').strip())
            obj=PdfReader(str(scratch/f'eq{n}.pdf')).pages[0]
            a,b=float(obj.mediabox.width),float(obj.mediabox.height)
            y-=b+3
            assets.append((obj,(612-a)/2,y,1))
            text(532,y+b/2-4,'('+str(n+1)+')','T',11,S,'right')
            y-=9
        else:par(t)
    y-=4
def table(title,headers,rows,ends,highlight=-1):
    global y
    par(title,'AB',10,12,N,5)
    line(y,G,.95);y-=14
    for j,t in enumerate(headers):text(ends[j],y,t,'AB',9.3,S,'left' if j==0 else 'right')
    y-=5;line(y)
    for data in rows:
        y-=14.7
        for j,t in enumerate(data):text(ends[j],y,t,'AB' if j==highlight else 'A',9.6,G if j==highlight else N,'left' if j==0 else 'right')
        y-=5;line(y)
    y-=10
def asset(p):
    global y
    obj=PdfReader(str(p)).pages[0]
    scale=468/float(obj.mediabox.width);y-=float(obj.mediabox.height)*scale
    assets.append((obj,72,y,scale));y-=9
start(1,'METHODS    /    01')
heading(m.splitlines()[0].lstrip('# ').replace('from polycrystalline','from<br/>polycrystalline'),13)
section(0);section(1);end()
start(2,'METHODS    /    02')
heading('Model development and prediction')
section(2);section(3);end()
start(3,'METHODS    /    03')
heading('Testing, uncertainty and design selection')
section(4)
par('References','TB',13.4,16,G,6)
for r in refs.strip().split('\n'):par(r,'T',10.7,12.2,B,5.3)
end()
for i,t in enumerate(fig):
    title,caption,body,brief,src=t.strip().split('\n\n')
    start(i+4,f'FIGURE    /    0{i+1}')
    heading(title.split('. ',1)[1].replace('predictions on unseen','predictions<br/>on unseen').replace('and interface conditions','and<br/>interface conditions').replace('better design choices','<br/>better design choices'))
    asset(next(P.glob(f'0{i+1}_*.pdf')))
    par(caption.replace('**Report caption.**',f'**Figure {i+1}.**'),size=11,lead=13.05,after=12)
    par(body.replace('**Interpretation.** ',''))
    if i==1:
        z=list(csv.DictReader((R/'data/scores.csv').open()))
        vals=[['Familiar','New shape','High anisotropy','Combined'][j] for j in range(4)]
        table('Mean absolute error in log transport factor (dex)', ['Test group','Cases','Input GP','XGBoost','Coarse FEM','Assisted GP'],
            [[k,z[4*j]['responses']]+[format(float(z[4*j+m0]['parent_MAE']),'.4f') for m0 in (0,3,1,2)] for j,k in enumerate(vals)],
            [73,209,282,359,444,538],5)
        par('Each group contains eight geometries. Each geometry contributes equally to the group mean, regardless of its number of accepted responses.',size=10.6,lead=12.1,col=S)
    elif i==2:
        par('How reliable were the intervals?','TB',13,15,G,5)
        par('The nominal 90% simultaneous intervals covered every accepted response for 8 of 8 familiar geometries and 7 of 8 geometries in each of the other groups. With only eight geometries per group, a single miss changes the observed coverage by 12.5 percentage points. These intervals describe prediction error relative to the numerical reference. They do not include uncertainty in a real cathode’s morphology or diffusivity.')
    end()
assert len(w.pages)==7
for i,title in enumerate(['Microstructure and FEM','Model fitting','Evaluation and references','Grain arrangement','Prediction error','Generalization','Design decisions']):w.add_outline_item(title,i)
w.write(str(R/'MSE404MAC_ML_Methods_and_Figures.pdf'))
temp.cleanup()
