"""Portable paths for the published plotting code."""
from pathlib import Path
import os,json
import numpy as np
P=Path(__file__).resolve().parents[1]
R=P/'results'
V=P/'witness'
T=P/'redrawn'/'previews'
T.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('MPLCONFIGDIR',str(T.parent/'mpl'))
def load(p):return json.loads(Path(p).read_text('utf-8-sig'))
