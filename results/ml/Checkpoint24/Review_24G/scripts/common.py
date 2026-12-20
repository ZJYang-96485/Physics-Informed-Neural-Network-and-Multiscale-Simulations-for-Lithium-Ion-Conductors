"""Relative paths and helpers for this review's plots and interface tests."""
from pathlib import Path
import os,sys,csv,time,shutil,json,hashlib
F=Path(__file__).resolve().parents[1]
R=F/'results'
B=F/'protocol'
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def table(p,a):
 with p.open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in a for k in row)))
  w.writeheader();w.writerows(a)
