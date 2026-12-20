from style import *
import base64
def encode(x):return base64.b64encode(np.ascontiguousarray(x).tobytes()).decode('ascii')
def post(p,n,ev):
 path=tab/f'view_{p}_{n}_{ev}.npz'
 with np.load(path) as s:
  q=s['fields'].astype(float)
  v=(q[2:]-q[:2])*[63104,63.104,63.104,63.104]
  u=v/np.array([1/32,1/8000,1/8000,1/8000])
  assert abs(u).max()<32767
  geom=np.column_stack([s['faces'][:,:3],s['faces'][:,3]+3])
  ix=s['ix']
  return dict(n=n,p=p,clock=dict(deadline=900,join=800,tail=850)[ev],grid=encode(geom.astype('u1')),map=encode(ix.astype('<u4')),values=encode(u.round().astype('<i2')),source=sha(path))
frames=[]
a=get('Levels') if (R/'Levels.csv').exists() else pd.read_csv(F/'tmp/sample33/Levels.csv')
n=int(a.query("parent=='D33' and group=='core' and t==900").n.iloc[0])
for e in ['deadline','tail','join']:frames.append(post('D33R',n,e))
if (R/'Counterexample.csv').exists():
 b=get('Counterexample').iloc[0]
 frames.append(post(b['p'],int(b['n']),'deadline'))
for x in frames[1:3]:
 for k in ['grid','map']:assert x.pop(k)==frames[0][k]
lut=(np.array(div(np.linspace(0.,1.,257)))[:,:3]*255).round().astype('u1')
html=(S/'viewer_template.html').read_text(encoding='utf8').replace('__PAYLOAD__',json.dumps(frames,separators=(',',':'))).replace('__COLORS__',json.dumps(lut.tolist()))
(F/'Explore_24I.html').write_text(html,encoding='utf8')
print(len(frames),len(html))
