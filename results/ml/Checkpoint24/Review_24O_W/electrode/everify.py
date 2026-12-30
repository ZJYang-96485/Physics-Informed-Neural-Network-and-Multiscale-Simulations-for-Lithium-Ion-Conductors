"""Rebuild a fit and check byte-equivalence, including physical spreads in original family order.
Usage: everify.py BUNDLE PARQUET
"""
import json,sys
from pathlib import Path
from e24 import HERE, check, replay, packed, require, hash_payload
from epredict import FAMILIES, get_basis, spread, support, read
from eleak import verify
from efit import train,targets

def refit(bundle,parquet):
    seal=json.loads((bundle/'receipt.json').read_bytes())
    check(HERE,seal['code'])
    replay(bundle,parquet)
    d,s,ids=read(parquet)
    require(ids==seal['predictor_input'],'input change')
    # The portable receipt lists available methods alphabetically. Training iterates
    # the locked FAMILIES list. Restore that order before serializing spread rows.
    names=[k for k in FAMILIES if k in seal['requests']['base']]
    raw=get_basis(d,'base',names)
    truth=targets(parquet,d[:18])
    fit,dev=train(d[:18],s[:18],truth,{k:v[:18] for k,v in raw.items()})
    tests=verify(parquet,d,s,raw,json.loads(packed(fit)))
    for key,obj in [('spread',spread(d,raw)),('support',support(d)),('tests',tests),
                    ('model',fit),('development',dev)]:
        require((bundle/(key+'.json')).read_bytes()==packed(obj)+b'\n','refit '+key)
    print('All forecast hashes reproduced. Refit, support, leakage tests, spreads and training diagnostics byte-identical.')

if __name__=='__main__':refit(*map(Path,sys.argv[1:]))
