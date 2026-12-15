"""Create checked PDF downloads with caption text and attribution."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import hashlib
R=Path(__file__).resolve().parents[1]
def pack(name,files,count):
    assert len([p for p in files if p.suffix=='.pdf'])==count
    def put(z,k,b):
        entry=ZipInfo(k);entry.compress_type=ZIP_DEFLATED
        z.writestr(entry,b)
    with ZipFile(R/name,'w') as z:
        lines=[]
        for f in files:
            k=f.relative_to(R).as_posix()
            b=f.read_bytes()
            if f.suffix=='.md':
                import re
                s=re.sub(r'\[([^\]]+)\]\(((?!https?://)[^)]+)\)',r'\1',b.decode('utf8'))
                if f.name=='README.md':s=s[s.index('## Captions'):]
                s=s.split('## Reproduction')[0].split('[Archive verification]')[0].split('Archive verification checks')[0]
                b=s.encode('utf8')
            put(z,k,b)
            lines.append(hashlib.sha256(b).hexdigest()+'  '+k)
        put(z,'SHA256.txt',('\n'.join(lines)+'\n').encode())
    with ZipFile(R/name) as z:
        assert z.testzip() is None
        for p in files:
            if p.suffix=='.pdf':assert z.read(p.relative_to(R).as_posix())==p.read_bytes()
        print(name,len(z.namelist()),count,'verified PDFs')
pack('W01_individual_PDFs.zip',sorted((R/'EBSD/W01').glob('*.pdf'))+[R/'EBSD/README.md'],4)
pack('MSE404_MAC_PDFs.zip',[R/'Physics_informed_transport.pdf',R/'Physics_informed_transport.md',R/'Figure_captions.md',R/'EBSD/README.md',
    R/'Preview.png',R/'EBSD/Preview.png']+sorted((R/'figures').glob('*.pdf'))+sorted((R/'EBSD').glob('*/*.pdf')),22)
