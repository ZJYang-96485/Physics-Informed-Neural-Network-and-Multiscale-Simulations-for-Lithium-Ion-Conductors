"""Read acquisition and XML field definitions without copying a workbook."""
import re,sys,zipfile
from common import *

def xmlrows(z,sheet):
    with z.open(f'xl/worksheets/sheet{sheet}.xml') as f:
        tail=b''
        while chunk:=f.read(262144):
            items=(tail+chunk).split(b'</row>')
            tail=items.pop()
            for r in items:
                require(b'<row ' in r,'Unexpected XLSX row')
                yield r

def strings(z):
    return [s.decode() for s in re.findall(rb'<t[^>]*>([^<]*)</t>',z.read('xl/sharedStrings.xml'))]

def labels(row,ss):
    return [ss[int(v)] if b't="s"' in m else v.decode()
            for m,v in re.findall(rb'<c([^>]*)><v>([^<]*)</v>',row)]

def manifest(legacy):
    ledger=rows(checked_legacy(legacy,'forecast/inputs.csv'))
    pins={r['source_file']:r['source_sha256'] for r in ledger}
    require(len(pins)==8,'Wrong MJ1 file count')
    return pins

def book(folder,cell,pins):
    path=folder/f'Cell{cell}_Initial.xlsx'
    require(sha(path)==pins[path.name],'Wrong MJ1 input')
    return zipfile.ZipFile(path)

if __name__=='__main__':
    with book(Path(sys.argv[1]),5,manifest(Path(sys.argv[2]))) as z:
        print([(m.filename,m.file_size) for m in z.infolist() if 'worksheet' in m.filename])
        ss=strings(z)
        print(re.findall(b'<sheet [^>]+>',z.read('xl/workbook.xml')))
        for i in [6]:
            for j,r in enumerate(xmlrows(z,i)):
                if j>=16:
                    break
                print(i,j,labels(r,ss)[:24])
                if i in (5,9) and j>0:
                    print(r[:500])
