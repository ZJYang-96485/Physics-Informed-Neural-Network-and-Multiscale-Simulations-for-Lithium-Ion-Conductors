"""Execute one locked branch stage or verify all results with the original inputs.
Python 3.11+, NumPy 2+, SciPy and PyArrow, no optimization.
"""
from common24p import *
import argparse

def main():
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['audit','predict','score','verify'])
    p.add_argument('parquet',type=Path)
    p.add_argument('O24',type=Path)
    p.add_argument('N24',type=Path)
    a=p.parse_args()
    check_inputs(a.parquet,a.O24,a.N24)
    check=a.mode=='verify'
    if check or a.mode=='audit':
        from audit24p import analyze
        data,stats=analyze(a.parquet)
        print(stats,flush=True)
        emit('audit',data,stats,check)
        if not check:return
    check_stage('audit')
    from predict24p import locked
    records,stats,params=locked(a.parquet,a.O24,check or a.mode=='predict')
    if check or a.mode=='predict':
        emit('forecast',params,stats,check)
        if not check:return
    if check:
        from rest24p import bridge
        from components24p import components
        emit('rest',*bridge(a.parquet),check=True)
        emit('components',*components(records,a.O24),check=True)
    from score24p import calculate
    require(check_stage('forecast')['stats']['predictions']==stats['predictions'],'predictions changed')
    data,stats=calculate(records,a.parquet,a.O24)
    print(stats,flush=True)
    emit('scores',data,stats,check)

if __name__=='__main__':main()
