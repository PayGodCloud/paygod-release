"""Run from a separate checkout; no network access required after dependency installation.
Synthetic research only. Do not supply production data or credentials.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys

SAC_REV='ae18fa255071c94ecea4528ef7847e261486245f'
AMEP_REV='9547a58a984d64720cf098dbfbfb5cc6e39fe3bd'
EXPECTED={
    'evidence.json':'6978ea82ed2b5b787308984ba49e55b2214524177ac93c1ac0848dde7c1a06a1',
    'anchors.json':'75301fc629730565784d75fe6b8507f7b9d7cd8e3d438503ed352c316bb4a9e0',
    'oracle.json':'90eac90f710e3dc48edf49261eacf806ab208b1d6456300202463751b0a5648f',
}
SEQ_SHA='8e6f4616d763bb80e9ab448c78bda950432d6669f24a642f27a7e96493e90bb4'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def checked_checkout(path, revision):
    head=subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()
    dirty=subprocess.check_output(['git','-C',str(path),'status','--porcelain','--untracked-files=all'],text=True)
    if head!=revision or dirty:
        raise ValueError('expected a clean pinned checkout: '+str(path))
    return head

def execute(lab, name, args, output):
    proc=subprocess.run([sys.executable,'-B','-E','-s',str(lab/name),*map(str,args)],cwd=lab,capture_output=True,timeout=120)
    output.write_bytes(proc.stdout)
    output.with_suffix('.stderr.txt').write_bytes(proc.stderr)
    if proc.returncode!=0:
        raise RuntimeError(f'{name} failed with exit {proc.returncode}; see saved stdout/stderr')
    return proc.stdout

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sac',type=Path,required=True)
    p.add_argument('--amep',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    sac,amep,out=(x.resolve() for x in (a.sac,a.amep,a.out))
    if any(out==root or root in out.parents for root in (sac,amep)):
        raise ValueError('output must be outside both source checkouts')
    if sys.version_info[:2]!=(3,11):
        raise ValueError('use Python 3.11 for baseline reproduction')
    if importlib.metadata.version('cryptography')!='46.0.4':
        raise ValueError('install the pinned cryptography dependency')
    checked_checkout(sac,SAC_REV)
    checked_checkout(amep,AMEP_REV)
    out.mkdir(parents=True,exist_ok=False)
    lab=sac/'interop/service-acceptance/lab'
    data=out/'shared-test'
    data.mkdir()
    summary=dict(scope='synthetic reviewer-run reproduction; not independent certification',sac_revision=SAC_REV,amep_revision=AMEP_REV,python=sys.version,cryptography=importlib.metadata.version('cryptography'),status='INCOMPLETE',checks=[],payment_authority=False,settlement_execution=False)
    try:
        for name in ('evidence','anchors'):
            execute(lab,'shared_vectors.py',[name],data/(name+'.json'))
        (data/'oracle.json').write_bytes((lab.parent/'comparison-oracle.json').read_bytes())
        summary['input_sha256']={n:sha((data/n).read_bytes()) for n in EXPECTED}
        if summary['input_sha256']!=EXPECTED:
            raise ValueError('shared input bytes diverged from recorded baseline')
        if sha((amep/'vectors/sequences/operation-state.json').read_bytes())!=SEQ_SHA:
            raise ValueError('AMEP sequence fixture diverged')
        suites=[
            ('run_shared_b.py',[data],'shared-b',8),
            ('amep_boundary.py',[amep],'boundary',3),
            ('amep_join.py',[amep],'join',5),
            ('amep_recipient_scope.py',[amep],'recipient-scope',4),
            ('amep_state_baseline.py',[amep],'amep-state',7),
        ]
        for name,args,label,count in suites:
            raw=execute(lab,name,args,out/(label+'.json'))
            result=json.loads(raw)
            rows=result['rows']
            if len(rows)!=count or not all(r['match'] is True for r in rows):
                raise ValueError(label+' mismatch')
            if label=='shared-b' and result['input_sha256']!=EXPECTED:
                raise ValueError('Arm B reported input mismatch')
            if label=='amep-state' and (result['step_count']!=20 or result['sequence_file_sha256']!=SEQ_SHA):
                raise ValueError('AMEP sequence result mismatch')
            summary['checks'].append(dict(suite=label,rows=count,result_sha256=sha(raw)))
        summary['status']='MATCHED_BASELINE'
    finally:
        (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(summary,indent=2))
    return 0

if __name__=='__main__':
    raise SystemExit(main())
