"""Freeze neural and hybrid experiments before observing any CP21 neural scores."""
from pathlib import Path
import json,sys
OUT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(OUT))
from preflight import sha,verify,log

def main():
    verify();p=OUT/'IonPath_ALIGNN/neural_protocol_v1.json'
    if p.exists():raise FileExistsError('Preserve neural protocol')
    protocol=dict(version='CP21_neural_v1',seed=2101,created_before_CP21_neural_scores=True,
      backbone='unchanged bulk MPT ALIGNN,4.373m parameters;frozen extraction in eval mode',
      representation='[mean(global_i,global_f),abs(global_f-global_i),mean(local_i,local_f),abs(local_f-local_i)]',
      PCA_dimensions={'A':8,'B':32,'C':32},PCA='fit scaler and nonwhitened full-SVD PCA only on current training partition;cap by n_train-1',
      heads=['Frozen_Ridge','Frozen_Linear','MLP','Regularized_MLP','Positive_MLP','Gated_Physics','Virtual_Attention'],
      controls=['Global_Ridge','Local_Ridge','Random_Frozen_Ridge','Midpoint_Ridge'],
      ridge_alpha=10.,hidden={'A':16,'B':32,'C':32},optimizer='Adam',head_lr=.001,batch_size={'A':32,'B':128,'C':128},
      max_epochs=200,min_epochs=20,early_stopping_patience=25,weight_decay_regularized=.01,dropout_regularized=.1,
      loss='equal-group weighted squared error in original eV;positive head Softplus only;no unsupported monotonicity/PDE constraint',
      epoch_selection='one fixed GroupShuffleSplit(test_size=.15,random_state=2101) of outer training groups only;fit all transforms on inner training;refit full outer training for selected epoch',
      validation='exact frozen cathode58/LiTraj5strict+published split;paper-reproduction row overlap remains labelled;composition sensitivity classical only',
      physics_block='CP19_12',virtual_token='learned nonchemical query conditions on mover-local PCA;real host-node bank, distance RBF sigma3A;32bankcap,ties preserved;no dummy species inserted',
      neural_primary_no_outer_selection=True,all_data_interface='fixed Regularized_MLP with inner-selected epochs,not performance-selected',
      ordered=dict(population='44 CP20B independently generated five-image paths;matched controls only',heads=['Flatten_Ridge','GRU'],synthetic=True,GRU_hidden=16,max_epochs=100),
      hybrid=dict(PCA={'A':8,'B':32,'C':32},XGB_recipe='fixed XGB_shallow from CP21 frozen protocol',
        views=['physics','embedding','physics_embedding','physics_BVSE','physics_embedding_BVSE'],
        ensemble_alpha=[0.,.25,.5,.75,1.],selection='3fold inner-group OOF equal-group MAE;0.005eV tie prefer less neural weight;never outer targets',
        neural_ensemble_member='frozen embedding Ridge alpha10',reason='low-cost independent,deterministic neural readout permits exact nested cooperative evaluation'),
      pilot=dict(heldout_source='strict LiTraj fold1',groups_train=96,groups_val=24,groups_test=24,selection='seed2101 groups independent of labels',BVSE_train_cap=1024,
        DFT_paths_train_cap=None,pretraining_epoch_cap=100,partial_steps=24,partial_layer='last ALIGNN layer only;all backbone BN eval',
        backbone_lr=.00001,head_lr=.001,full_backbone_unfreeze=False,full122k_go='only if bounded actual pilot and compute budget support'),
      retrospective=dict(task='D only',input='actual DFT highest energy image;not rigorously converged TS',model='fixed XGB_shallow',validation='strict5group',no_A_B_feature_transfer=True),
      split_sha256=sha(OUT/'Data/Validation_Split_Manifest_v1.csv'),target_contract_sha256=sha(OUT/'task_contracts_v1.json'))
    p.write_text(json.dumps(protocol,indent=2)+'\n');log('neural_protocol_frozen',sha256=sha(p));print('Frozen',p)
if __name__=='__main__':main()
