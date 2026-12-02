"""Measure actual CPU inference memory for this pilot's largest line graph."""
from pathlib import Path
import json,time,resource,platform
from encoder import encode_structure,HERE

def main():
    output=HERE/'memory_profile.json'
    if output.exists():raise FileExistsError('Preserve measured profile')
    manifest=json.loads((HERE/'frozen_structure_embeddings_v1_manifest.json').read_text());largest=max(manifest['structures'],key=lambda x:x['line_edges'])
    request=json.loads((HERE/'structure_requests.json').read_text());row=next(r for r in request['structures'] if r['key']==largest['key']);started=time.monotonic()
    result=encode_structure(row['structure'],int(row['mover_index']));rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report=dict(status='passed',structure_key=row['key'],nodes=result['nodes'],edges=result['edges'],line_edges=result['line_edges'],seconds=time.monotonic()-started,
      peak_process_RSS_MiB=rss/(1024**2 if platform.system()=='Darwin' else 1024),platform=platform.platform(),device='CPU',batch_size=1,autograd=False,
      scope='Peak RSS of a fresh Python process encoding the largest pilot line graph; not a universal memory bound or training-memory estimate')
    output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
