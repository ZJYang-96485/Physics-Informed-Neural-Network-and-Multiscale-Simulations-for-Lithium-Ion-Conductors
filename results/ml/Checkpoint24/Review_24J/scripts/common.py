from pathlib import Path
import sys,json,hashlib
F=Path(__file__).resolve().parents[1]
S=F/'scripts'
R=F/'results'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf8'))

B=F/'protocol'
K=F/'kit'
