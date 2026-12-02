"""Standalone neural head definitions;no XGBoost dependency."""
import torch
from torch import nn

class Head(nn.Module):
    def __init__(self,kind,zdim,pdim,hidden,bankdim=24):
        super().__init__();self.kind=kind;self.spec=dict(kind=kind,zdim=zdim,pdim=pdim,hidden=hidden,bankdim=bankdim)
        if kind=='Gated_Physics':
            self.zproj=nn.Linear(zdim,hidden);self.pproj=nn.Linear(pdim,hidden);self.gate=nn.Linear(zdim+pdim,hidden);self.out=nn.Linear(hidden,1)
        elif kind=='Virtual_Attention':
            self.query=nn.Linear(zdim,16);self.key=nn.Linear(bankdim,16);self.value=nn.Linear(bankdim,16);self.net=nn.Sequential(nn.Linear(zdim+pdim+16,hidden),nn.SiLU(),nn.Linear(hidden,1))
        else:self.net=nn.Sequential(nn.Linear(zdim+pdim,hidden),nn.SiLU(),nn.Dropout(.1 if kind=='Regularized_MLP' else 0),nn.Linear(hidden,1))
    def forward(self,batch):
        z,p=batch['z'],batch['p']
        if self.kind=='Gated_Physics':
            gate=torch.sigmoid(self.gate(torch.cat([z,p],1)));value=self.out(gate*torch.tanh(self.zproj(z))+(1-gate)*torch.tanh(self.pproj(p)))
        elif self.kind=='Virtual_Attention':
            if not batch['mask'].any(1).all():raise ValueError('Virtual query requires at least one verified real neighbor')
            logits=(self.key(batch['bank'])*self.query(z)[:,None,:]).sum(-1)/4;logits=logits.masked_fill(~batch['mask'],-1e9);pool=(torch.softmax(logits,1)[:,:,None]*self.value(batch['bank'])).sum(1);value=self.net(torch.cat([z,p,pool],1))
        else:value=self.net(torch.cat([z,p],1))
        if self.kind=='Positive_MLP':value=torch.nn.functional.softplus(value)
        return value.flatten()

