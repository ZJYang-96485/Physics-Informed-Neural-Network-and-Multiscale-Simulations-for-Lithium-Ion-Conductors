"""Lightweight format/link audit of CP18 review artifacts, without execution.

CSV field limits are raised because preserved reference-location fields are
long. A long valid field is not malformed data and must not be truncated.
Original source Python is parsed only, especially the pinned VASP job driver.
"""
import ast,csv,json,re,sys
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import unquote,urlparse
import nbformat

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();csv.field_size_limit(16*1024*1024);files=set()
    for folder,pattern in [(R,'checkpoint18*'),(ROOT/'src/transport','checkpoint18*.py'),
                           (ROOT/'tests/transport','test_checkpoint18*.py')]:
        for p in folder.glob(pattern):
            if p.is_file():files.add(p)
            elif p.is_dir():files.update(q for q in p.rglob('*') if q.is_file() and '__pycache__' not in q.parts)
    files.update(p for p in (ROOT/'references/checkpoint18').rglob('*') if p.is_file())
    files.add(R/'Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md')
    counts=dict(JSON=0,CSV=0,Python=0,Markdown=0,Notebook=0);issues=[];max_field=0
    def reject_constant(value):raise ValueError('Nonstandard JSON constant '+value)
    for p in sorted(files):
        try:
            if p.suffix=='.json':json.loads(p.read_text(),parse_constant=reject_constant);counts['JSON']+=1
            elif p.suffix=='.csv':
                with p.open(newline='') as stream:
                    reader=csv.reader(stream);header=next(reader);N=len(header)
                    if len(set(header))!=N:raise ValueError('Duplicate CSV column names')
                    for line,row in enumerate(reader,2):
                        if len(row)!=N:raise ValueError(f'CSV row{line} width differs from header')
                        max_field=max(max_field,max((len(x) for x in row),default=0))
                counts['CSV']+=1
            elif p.suffix=='.py':ast.parse(p.read_text());counts['Python']+=1
            elif p.suffix=='.md':
                for label,target in re.findall(r'\[([^\]]+)\]\(([^)]+)\)',p.read_text()):
                    target=target.strip('<>').split('#',1)[0]
                    if not target or urlparse(target).scheme:continue
                    if not (p.parent/unquote(target)).exists():raise FileNotFoundError('Missing local link '+target)
                counts['Markdown']+=1
        except Exception as error:issues.append(dict(path=str(p.relative_to(ROOT)),issue=str(error)))
    notebook=ROOT/'Checkpoint18_Complete_Network_Preparation.ipynb'
    try:
        nb=nbformat.read(notebook,as_version=4);nbformat.validate(nb);counts['Notebook']+=1
    except Exception as error:issues.append(dict(path=notebook.name,issue=str(error)))
    record=dict(status='passed' if not issues else 'failed',checked_UTC=datetime.now(timezone.utc).isoformat(),
        checked_formats=counts,issues=issues,largest_CSV_field_characters=max_field,
        preserved_long_reference_fields=True,source_Python_executed=False,
        raw_scientific_content_verified_by_this_format_audit=False,
        script_sha256=sha(Path(__file__)),
        scope='serialization, tabular row widths, Python syntax, local Markdown paths and notebook schema only; full scientific/historical checks remain separate')
    (R/'checkpoint18_format_integrity.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')
    verify();print(json.dumps(record,indent=2))
    if issues:raise SystemExit(1)


if __name__=='__main__':main()
