"""Exact integer winding-lattice invariants for small periodic quotients.

Rank alone does not establish connectivity of an infinite periodic lift.
Example: one site with hops by2a,b,c has rank3 but two interleaved components.
Smith determinantal divisors are computed with Python integers and standard
library gcd/combinations, without adding a symbolic-algebra dependency.
This geometric audit assigns no rate or kinetic-completeness acceptance.
"""
from itertools import combinations
from math import gcd
import numpy as np
from .checkpoint18_geometry import graph_topology


def _integer_rows(vectors):
    raw=np.asarray(vectors,dtype=object)
    if raw.size==0:
        if raw.ndim==2 and raw.shape[1]!=3:raise ValueError('Empty winding arrays must still have three columns')
        return []
    if raw.ndim!=2 or raw.shape[1]!=3:raise ValueError('N-by3 exact integer winding vectors required')
    rows=[]
    for row in raw:
        if any(isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,np.integer)) for v in row):
            raise ValueError('Winding components must be exact integers, not rounded real coordinates')
        values=tuple(int(v) for v in row)
        if any(values):rows.append(values)
    return sorted(set(rows))


def _det3(a,b,c):
    return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])


def winding_lattice_invariants(vectors,max_minor_evaluations=2000000):
    """Z^3/W = free Z^(3-rank) plus Smith cyclic torsion factors.

    Δ_k is the gcd of all k-by-k minors; nonzero Smith factors are
    s_k=Δ_k/Δ_(k-1), Δ_0=1. Their product is the finite torsion order.
    For rank3 that order is the number of disconnected infinite-lift components
    belonging to ONE connected quotient component. For lower rank, infinitely
    many affine copies exist and the torsion order is not a finite total count.
    """
    rows=_integer_rows(vectors);work=0
    if isinstance(max_minor_evaluations,bool) or not isinstance(max_minor_evaluations,int) or max_minor_evaluations<1:
        raise ValueError('Positive integer exact-enumeration work bound required')
    d1=0
    for row in rows:
        for v in row:d1=gcd(d1,abs(v))
    divisors=[]
    if d1:
        divisors.append(d1);d2=0
        for a,b in combinations(rows,2):
            for i,j in [(0,1),(0,2),(1,2)]:
                d2=gcd(d2,abs(a[i]*b[j]-a[j]*b[i]));work+=1
                if work>max_minor_evaluations:raise ValueError('Exact winding-minor audit exceeds explicit work bound')
            if d2==1:break
        if d2:
            divisors.append(d2);d3=0
            for a,b,c in combinations(rows,3):
                d3=gcd(d3,abs(_det3(a,b,c)));work+=1
                if work>max_minor_evaluations:raise ValueError('Exact winding-minor audit exceeds explicit work bound')
                if d3==1:break
            if d3:divisors.append(d3)
    previous=1;factors=[]
    for value in divisors:
        if value%previous:raise AssertionError('Determinantal divisors do not divide')
        factors.append(value//previous);previous=value
    if any(b%a for a,b in zip(factors,factors[1:])):raise AssertionError('Smith factors do not divide consecutively')
    rank=len(divisors);torsion=divisors[-1] if divisors else 1
    return dict(integer_rank=rank,Smith_nonzero_factors=factors,
        nontrivial_torsion_factors=[x for x in factors if x>1],torsion_order=torsion,
        free_integer_directions=3-rank,
        infinite_lift_component_count_per_connected_quotient=torsion if rank==3 else None,
        infinitely_many_lift_components=rank<3,minor_evaluations=work,
        interpretation='exact periodic geometry only; no rate or mechanism completeness certification')


def audit_periodic_lift(n_sites,edges):
    """Componentwise graph winding audit, retaining finite/infinite distinction."""
    if isinstance(n_sites,(bool,np.bool_)) or not isinstance(n_sites,(int,np.integer)) or n_sites<1:
        raise ValueError('Positive integer quotient site count required')
    topology=graph_topology(n_sites,edges);components=[]
    for component in topology['components']:
        result=winding_lattice_invariants(component['cycle_vectors'])
        if result['integer_rank']!=component['winding_rank']:
            raise ValueError('Float-rank topology and exact integer rank disagree; review source graph')
        components.append(dict(sites=component['sites'],**result))
    all_full=all(c['integer_rank']==3 for c in components)
    count=sum(c['torsion_order'] for c in components) if all_full else None
    return dict(quotient_component_count=len(components),components=components,
        infinite_lift_components=count,
        infinite_lift_has_infinitely_many_components=not all_full,
        infinite_lift_connected=bool(count==1),
        all_full_rank_components_have_primitive_winding=all(c['torsion_order']==1 for c in components if c['integer_rank']==3),
        rates_assigned=0,kinetic_completeness_certified=False)


def finite_torus_component_prediction(component_cycle_vectors,L):
    """Index [Z^3:(W+L Z^3)] for one quotient component in an L³ torus.

    A small finite torus can alias disconnected infinite sublattices together
    when L is coprime to their Smith factors. This is an audit, not convergence.
    """
    if isinstance(L,(bool,np.bool_)) or not isinstance(L,(int,np.integer)) or L<1:
        raise ValueError('Positive integer torus repeat required')
    rows=_integer_rows(component_cycle_vectors)+[(int(L),0,0),(0,int(L),0),(0,0,int(L))]
    result=winding_lattice_invariants(rows)
    if result['integer_rank']!=3:raise AssertionError('Finite-torus augmented lattice lacks full rank')
    return result['torsion_order']
