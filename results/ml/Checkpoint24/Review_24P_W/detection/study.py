"""Independent application of a frozen detector. Truth labels are scored only after blind calls."""
import csv
import hashlib
import io
import math
import numpy as np
from blind import score,calibrate
from inject import (N,SEED,GAINS,LABELS,TESTS,SCENARIOS,ROLE,ARMS,LEVELS,
                    electrical,levels_for,noise,observe,paired)

def check(ok,why):
    if not ok:
        raise ValueError(why)

def interval(k):
    """Two-sided 95% Wilson interval for an MC proportion conditional on calibration."""
    z = 1.959963984540054
    z2 = z*z
    m = (k+z2/2)/(N+z2)
    d = z*math.sqrt(k*(1-k/N)+z2/4)/(N+z2)
    return (k/N,max(0.,m-d) if k else 0.,min(1.,m+d) if k<N else 1.)

CI = np.array([interval(i) for i in range(N+1)])

def blind_trial(cubes,scenario):
    control = paired(cubes[:2])
    calib = np.stack([observe(v,noise(scenario,j)) for j,v in enumerate(cubes[:2])])
    rule = calibrate(control,calib)
    observations = np.empty((len(cubes),N,len(TESTS)))
    errors = noise(scenario,4)
    for j,v in enumerate(cubes):
        observations[j] = observe(v,noise(scenario,j+2) if j<2 else errors)
    # Shuffle rows. No parameter names, directions, widths by true label or label vector in the call.
    x = observations.reshape(-1,len(TESTS))
    rng = np.random.default_rng([SEED,SCENARIOS.index(scenario),5])
    order = rng.permutation(len(x))
    anonymous = x[order]
    # Only allowlisted measurements reach the scorer. Delete or swap held labels in the source packet.
    batch = dict(values=anonymous,truth=np.repeat(np.arange(len(cubes)),N)[order])
    def predict(packet):
        return score(packet['values'],rule)
    decisions = predict(batch)
    held = batch.pop('truth')
    check(np.array_equal(predict(batch),decisions),'label deletion')
    batch['truth'] = held[::-1].copy()
    check(not np.array_equal(held,batch['truth']),'ineffective label mutation')
    again = predict(batch)
    check(np.array_equal(again,decisions),'label withholding')
    check(np.array_equal(score(anonymous[::-1],rule)[::-1],decisions),'row order dependence')
    # Unblind for reporting only. Preserve the original trial order for paired comparisons.
    flat = np.empty_like(decisions)
    flat[order] = decisions
    calls = flat.reshape(observations.shape)
    check(np.array_equal(np.bincount(held),np.full(len(cubes),N)),'mixed labels')
    proof = dict(draws_per_label=N,mixed_rows=len(order),n_tests=len(TESTS),
                 calls_sha256=hashlib.sha256(decisions.tobytes()).hexdigest(),
                 mixed_sha256=hashlib.sha256(held.astype('<i2').tobytes()).hexdigest(),
                 score_inputs='anonymous_contrasts_and_rule',label_check=1,order_check=1)
    return observations,calls,rule,proof

def simulate(case,rows):
    sphere = levels_for(rows,'sphereA')
    coupled = levels_for(rows,'coupled')
    cubes = np.array([sphere,electrical(),*[sphere+k*(coupled-sphere) if k!=1. else coupled for k in GAINS]])
    truth = paired(cubes)
    delta = truth-truth[0]
    direction = np.sign(delta).astype('i1')
    direction[abs(delta)<=1e-6] = 0
    idx = LABELS.index('1')
    rates,summary,audits,examples = [],[],[],[]
    for scenario in SCENARIOS:
        obs,calls,rule,proof = blind_trial(cubes,scenario)
        audits.append(dict(case=case,scenario=scenario,**proof))
        detected = np.sum(calls!=0,axis=1)
        hit = np.sum((calls==direction[:,None,:])&(calls!=0),axis=1)
        wrong = np.sum((calls==-direction[:,None,:])&(calls!=0),axis=1)
        flip = np.sum((obs-truth[0])*direction[:,None,:] < -1e-6,axis=1)
        covered = np.sum(abs(obs-truth[:,None,:])<=rule[2]+1e-9,axis=1)
        for j,test in enumerate(TESTS):
            key = dict(case=case,test=test,scenario=scenario)
            s,r = (int(x) for x in detected[:2,j])
            fpr = max(CI[s,2],CI[r,2])
            good_null = fpr<=.05
            eligible = (CI[hit[:,j],1]>=.80)&good_null
            k = None
            for i in range(len(cubes)-1,1,-1):
                if not eligible[i]:
                    break
                k = i
            for i,label in enumerate(LABELS):
                alt = i>=2
                rates.append(dict(**key,label=label,calls=detected[i,j],correct_direction=hit[i,j] if alt else '',
                                  opposite=wrong[i,j] if alt else '',sign_flip=flip[i,j] if alt else '',
                                  covered=covered[i,j]))
            h,lo,hi = CI[hit[idx,j]]
            summary.append(dict(**key,role=ROLE[j],sphere_uV=truth[0,j],rc_uV=truth[1,j],coupled_uV=truth[idx,j],
                         delta_uV=delta[idx,j],radius_uV=rule[2,j],fp_sphere=CI[s,0],fp_rc=CI[r,0],
                         fp_upper_max=fpr,nominal_hit=h,hit_lo=lo,hit_hi=hi,
                         nominal_wrong=wrong[idx,j]/N,nominal_flip=flip[idx,j]/N,
                         nominal_coverage=covered[idx,j]/N,nominal_pass=int(eligible[idx]),
                         min_k=GAINS[k-2] if k is not None else '',
                         min_abs_delta_uV=abs(delta[k,j]) if k is not None else '',
                         min_signed_total_uV=truth[k,j] if k is not None else '',
                         status='false_alarm' if not good_null else 'no_scale' if k is None else 'threshold'))
            if j==0:
                for lab in ('RC','sphereA','0.5','1'):
                    i = LABELS.index(lab)
                    examples.append(dict(**key,label=lab,trial_zero_contrast_uV=obs[i,0,j],
                                         actual_uV=truth[i,j],residual_uV=obs[i,0,j]-truth[i,j],
                                         lower_uV=obs[i,0,j]-rule[2,j],upper_uV=obs[i,0,j]+rule[2,j],
                                         decision=int(calls[i,0,j])))
    return summary,rates,audits,examples

def formatval(x):
    if isinstance(x,(float,np.floating)):
        check(math.isfinite(x),'invalid statistic')
        return format(x,'.11g')
    return x

def table(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:formatval(v) for k,v in row.items()})
    return out.getvalue().encode()
