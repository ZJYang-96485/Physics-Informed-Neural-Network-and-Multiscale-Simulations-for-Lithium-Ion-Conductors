"""Build local solver variants from verified archive modules. Never modify archive modules."""
from setupw import *
folder=ROOT/'src/cathode_transport'
def build():
 h=(folder/'fields/hybrid.py').read_text()
 m=(folder/'design/reference.py').read_text()
 for path in ['fields/hybrid.py','design/reference.py']:
    assert sha256(folder/path) in df('Published_23V').published.values
 h=h.replace('from ..ports23r','from src.cathode_transport.ports23r')
 h=h.replace('sheet_ends=False','sheet_ends=False,rule="legacy"')
 h=h.replace('H=h*(B@D@B.T+abs(B)@(D*np.eye(3))@abs(B).T)','''diag=np.diagonal(D,axis1=1,axis2=2)
        if rule=='legacy':s=diag
        elif rule=='conditional':s=1/np.diagonal(np.linalg.inv(D),axis1=1,axis2=2)
        elif rule=='spectral':s=np.linalg.eigvalsh(D)[:,2,None]*np.ones_like(diag)
        else:s=diag*float(rule)
        # Correct only anisotropic cells with nonzero mixed derivatives.
        self.stab=np.where((np.abs(D-D*np.eye(3)).max(axis=(1,2))>1e-11)[:,None],s,diag)
        H=h*(B@D@B.T+abs(B)@(self.stab[:,:,None]*np.eye(3))@abs(B).T)''')
 m=m.replace('from ..fields.hybrid','from stencilw').replace('from ..','from src.cathode_transport.')
 m=m.replace('np.diagonal(op.D,axis1=1,axis2=2)','op.stab')
 for name,txt in [('stencilw',h),('referencew',m)]:
    (W/'scripts'/(name+'.py')).write_text(txt,encoding='utf8')
if __name__=='__main__':build()
