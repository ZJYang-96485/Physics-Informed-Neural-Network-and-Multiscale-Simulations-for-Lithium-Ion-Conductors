"""Prove completed-study resume changes no saved attempts, results or budget."""
import sys,json,contextlib,io
sys.dont_write_bytecode=True
from datetime import datetime,timezone
from preflight import OUT,sha,log
from run_study import main

def snapshot():
    files=[OUT/name for name in ['per_ROI_transport_results.csv','resource_memory_log.csv','solver_acceptance_log.csv','run_state.json','execution_log.jsonl']]
    files+=list((OUT/'attempts').glob('*'))
    return {str(p.relative_to(OUT)):sha(p) for p in sorted(files) if p.is_file()}

if __name__=='__main__':
    before=snapshot();state=json.loads((OUT/'run_state.json').read_text());text=io.StringIO()
    with contextlib.redirect_stdout(text):main()
    after=snapshot();assert before==after
    result=dict(successful=True,UTC=datetime.now(timezone.utc).isoformat(),files_checked=len(before),files_changed=0,additional_attempts=0,additional_charged_worker_seconds=0,charged_worker_wall_seconds=state['charged_wall_seconds'],segmentation_gate_preserved=state['segmentation_gate'],controller_stdout=text.getvalue().strip(),note='Completed-study resume guard hardened after physical execution;FVM,case masks and calculated results unchanged.')
    (OUT/'resume_verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
