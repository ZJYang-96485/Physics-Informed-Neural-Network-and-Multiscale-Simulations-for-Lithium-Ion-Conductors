"""Exact lookup acceleration of a SMALL, synthetic canonical rate model.

Precomputation exhaustively evaluates the existing Hamiltonian for each state;
it is neither interpolation nor an ML model. No unseen state is guessed.
The periodic configuration graph retains total-ion current and image winding.
"""
import numpy as np
from .checkpoint18_geometry import PeriodicEdge
from .checkpoint18_kmc import ExplicitNetwork


class EnumeratedSyntheticRates:
    def __init__(self,model,n_ions):
        if not model.provenance.lower().startswith('synthetic'):
            raise ValueError('Synthetic complete-enumeration rate model required')
        self.network=model.network;self.states,self.probability=model.canonical_states(n_ions,max_states=5000)
        M=len(self.network.fractional_sites)
        if M>60:raise ValueError('Explicit small-bitmask state table only')
        self.bits=np.left_shift(np.int64(1),np.arange(M,dtype=np.int64))
        self.keys=(self.states>=0).astype(np.int64)@self.bits
        self.index={int(key):i for i,key in enumerate(self.keys)}
        self.rate_table=np.array([model.rates(state,self.network) for state in self.states])
        self.rate_table.setflags(write=False)
        self.n_ions=int(n_ions);self.provenance='synthetic exhaustive canonical rate lookup; exact underlying pair-KRA model, no fitting'

    def rates(self,occupancy,network):
        if network is not self.network:raise ValueError('Rate table is bound to an exact ordered network')
        occupancy=np.asarray(occupancy)
        if occupancy.shape!=(len(self.bits),) or not np.issubdtype(occupancy.dtype,np.integer) or np.any(occupancy<-1):
            raise ValueError('Valid integer synthetic occupancy required')
        key=int((occupancy>=0).astype(np.int64)@self.bits)
        if key not in self.index:raise ValueError('Configuration not in prescribed canonical state space')
        return self.rate_table[self.index[key]]

    def equilibrium_occupancy(self,rng):
        state=self.states[rng.choice(len(self.states),p=self.probability)].copy()
        selected=state>=0;state[selected]=rng.permutation(self.n_ions)
        return state

    def configuration_graph(self):
        """Graph additive increment is sum(dr_ions), not center of mass."""
        network=self.network;source,target,displacement=network.arrays();A=network.cell_A
        aggregate=np.array([network.fractional_sites[state>=0].sum(axis=0) for state in self.states])
        frac=np.mod(aggregate,1.);edges=[];rates=[]
        hop_fractional=displacement*1e10@np.linalg.inv(A)
        for i,(state,key) in enumerate(zip(self.states,self.keys)):
            for e in np.flatnonzero(self.rate_table[i]>0):
                new_key=int(key)-int(self.bits[source[e]])+int(self.bits[target[e]])
                j=self.index[new_key]
                image_float=hop_fractional[e]-(frac[j]-frac[i]);image=np.rint(image_float).astype(int)
                if np.max(abs(image_float-image))>1e-10:raise AssertionError('Configuration current image is not integer')
                edges.append(PeriodicEdge(i,j,tuple(int(x) for x in image)));rates.append(self.rate_table[i,e])
        graph=ExplicitNetwork(frac,A,tuple(edges),np.asarray(rates),
            'synthetic canonical configuration quotient with total-ion-current winding').validate()
        # Equal coordinates are allowed: nodes denote different configurations,
        # and the retained periodic image distinguishes their additive currents.
        return graph
