"""Compact editable SVG export, gzip only for pipe transport."""
import plates as p
import sys,base64,gzip
if __name__=='__main__':
 i=int(sys.argv[1])
 raw=p.render(i,'svg')
 if len(raw)>=2**20:
  native=p.lines
  def boundary(ax,*args):
   native(ax,*args)
   for x in ax.collections:x.set_rasterized(True)
  p.lines=boundary
  raw=p.render(i,'svg')
 assert len(raw)<2**20
 print(base64.b64encode(gzip.compress(raw,mtime=0)).decode())