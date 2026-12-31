"""Render the one-page decision from the release tables. Usage python -B onepage.py output.pdf"""
import csv,sys,gzip
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
base=Path(__file__).resolve().parent
navy='#102B48';teal='#007966';orange='#AE4A1D';slate='#415B71';line='#D6E0E7'
c=Canvas(sys.argv[1],pagesize=(612,792),invariant=True,pageCompression=1)
c.setTitle('24P | What charging voltage reveals about grain orientation')
c.setAuthor('Cathode transport project')
def text(x,y,s,size=10,weight=False,col=navy,align='left'):
    font='Helvetica-Bold' if weight else 'Helvetica'
    assert stringWidth(s,font,size)<=(x-28 if align=='right'else 589-x),s
    c.setFillColor(HexColor(col));c.setFont(font,size)
    (c.drawRightString if align=='right'else c.drawString)(x,792-y,s)
def rule(y,col=line):
    c.setStrokeColor(HexColor(col));c.setLineWidth(.8);c.line(39,792-y,573,792-y)
def section(y,i,s):
    rule(y-21)
    text(39,y,i,11,True,teal);text(66,y,s,12.8,True)
def rows(s):
    f=base/s
    with (gzip.open(f,'rt',encoding='utf8')if s.endswith('.gz')else f.open(encoding='utf8'))as h:return list(csv.DictReader(h))
q=rows('physics/screen.csv.gz')
sel={(r['parent'],r['effect']):r for r in q if r['unit']=='uV'and r['history']=='A'and r['outcome']=='load'}
out=rows('source_removals.csv')[0]
obs={(r['case'],r['scenario']):r for r in rows('detection/tables/coordinates.csv')}
text(39,40,'ILLINOIS    /    MATERIALS SCIENCE AND ENGINEERING',9,True,slate)
text(573,40,'SENIOR DESIGN     /     24P',9,True,slate,'right')
text(39,78,'Can charging voltage identify grain orientation?',22,True)
text(39,103,'The simulated response depends on the grain network. Neither experiment isolates that response.',11,True,teal)
text(39,122,'Decision     Keep the current poster. Withhold a claim of predictive benefit from measured microstructure.',10.4)
section(164,'01','The orientation contrast changes sign across simulated networks')
text(39,184,'Each row changes only the slow-axis assignment from R to F within a given surface condition. Values are',10)
text(39,198,'end-of-load F minus R in µV for history A at 64³, placement zero. The ± values are numerical allowances.',10)
for x,s in zip([39,269,409,573],['Grain network','Blocked slot','Wetted slot','Change on wetting']):
    text(x,223,s,9.4,True,slate,'left'if x==39 else 'right')
rule(231)
for i,p in enumerate(['48','240415','240416','240417']):
    y=248+19*i
    text(39,y,'D'+p,10.4,True,orange if p=='240416'else navy)
    for x,e in zip([269,409,573],['F-R_B','F-R_O','interaction']):
        r=sel[p,e]
        text(x,y,'%+.1f ± %.1f'%(float(r['p0']),float(r['allowance'])),10.4,False,orange if p=='240416' else navy,'right')
rule(314)
text(39,332,'Both placements resolve all blocked signs. D240416 remains unresolved after wetting. Its grain contributions',10)
text(39,346,'oppose each other. A fixed assignment rule would miss this network dependence.',10)
section(387,'02','Voltage resolution can hide a simulated orientation effect')
for i,p in enumerate(('48','240415')):
    v=[float(obs['D'+p+'_64_p0_h50',s]['nominal_hit'])*100 for s in ('read5','q191','combined')]
    for x,s in zip([39,100,229,349],['D'+p,'±5 µV readings   %.0f%%'%v[0],'191 µV steps   %.1f%%'%v[1],'Combined disturbances   %.1f%%'%v[2]]):
        text(x,408+16*i,s,10.2,True,slate)
text(39,446,'These are correct-direction detections in 4,096 synthetic trials per condition. A hidden reference step',10)
text(39,460,'triggered false calls in every null trial. Actual electrode-to-electrode variability is unknown.',10)
section(500,'03','The measured gains follow calibration choices')
text(39,522,'Kuhn 2327    /    One electrode',10.4,True,teal)
text(39,538,'Using prior rest anchors cut loaded error from %.3f to %.3f mV. The advantage over the area sphere'%(float(out['coupled_fixed_Q_mV']),float(out['coupled_secant_Q_mV'])),10)
text(39,552,'was %.1f µV under a 105.7 µV allowance. The correction helped pulse 25 but worsened pulse 26.'%float(out['secant_area_gain_uV']),10)
text(39,576,'Kim MJ1    /    Four held cells from one run',10.4,True,teal)
text(39,592,'Fitting all rates, a quadratic resistance cut 3C charge error from 63.375 to %.3f mAh. It worsened 2.5C error.'%float(out['MJ1_all_3C_quad37_mAh']),10)
text(39,606,'With 3C excluded from training, the 37-mode model still beat two controls after omitting 13 flagged voltages.',10)
text(39,620,'Omitting both 2.5C steps reversed the lead, as did three other pairs. A sensor fault remains unproven.',10)
section(660,'04','The next test needs independently indexed electrodes')
text(39,682,'Match loading, accessible area and starting lithium. Cross pulse amplitude and duration, randomize channels,',10)
text(39,696,'and measure reference drift. Estimate replication from pilot variance before the held-specimen comparison.',10)
rule(724,navy)
text(39,743,'Kuhn et al.    10.5281/zenodo.15537295        Kim et al.    10.17632/75dyz5mt6d.1        CC BY 4.0',8.7,False,slate)
text(39,759,'Source removals and uncertainty definitions are in the accompanying review.     /     Simulations and records are unpaired.',8.3,False,slate)
c.showPage();c.save()
