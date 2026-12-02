"""Freeze CP20B sensitivities before any new outer prediction is examined."""
from pathlib import Path
import json,sys
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import initialize,verify,log,A,sha

def main():
    initialize();folder=OUT/'XGBoost';folder.mkdir(exist_ok=True);dest=folder/'training_protocol.json'
    if dest.exists():raise FileExistsError('Immutable protocol already exists; version any scientific change')
    original=json.loads((A/'Checkpoint20A_XGB_Controlled_Protocol.json').read_text())
    recipes=json.loads(json.dumps(original['recipes']));blocks=json.loads(json.dumps(original['feature_blocks']))
    blocks['Interaction_physics']=blocks['Endpoint_compact']+['x20_line_anion_clearance_A']
    extra={}
    for name,source,weight in [('S0_tempered_core','X1_group_weighted','tempered_group'),('S1_unweighted_endpoint','X2_endpoint_depth2','unweighted'),('S2_tempered_endpoint','X2_endpoint_depth2','tempered_group')]:
        extra[name]=json.loads(json.dumps(recipes[source]));extra[name]['weighting']=weight;extra[name]['hypothesis']='Prespecified weight sensitivity on an otherwise identical model.'
    for name,mode in [('S3_unconstrained_motifs','none'),('S4_within_block_motifs','within'),('S5_cross_block_motifs','physical')]:
        extra[name]=json.loads(json.dumps(recipes['X2_endpoint_depth2']));extra[name].update(feature_block='Interaction_physics',interaction_mode=mode,hypothesis='Matched20-feature comparison: no restrictions, disjoint chemistry/geometry, or disjoint physical interaction motifs.')
    recipes.update(extra)
    for name,recipe in recipes.items():
        recipe.setdefault('interaction_mode','within' if recipe.get('interaction_constraints') else 'none')
    data=dict(version='CP20B_controlled_v1',status='frozen_before_new_model_evaluation',inherited_protocol_sha256=sha(A/'Checkpoint20A_XGB_Controlled_Protocol.json'),
      recipes=recipes,feature_blocks=blocks,original_recipe_ids=list(original['recipes']),original_nine_block_ids=list(original['feature_blocks']),
      feature_ablation_recipe=original['feature_ablation_recipe'],maximum_XGB_recipes=16,no_Cartesian_grid=True,
      weighting={'unweighted':'ones','equal_group':'N/(G*n_g)','tempered_group':'n_g**(-0.5), normalized to arithmetic mean1'},
      balanced_median='Training weighted median of labels with N/(G*n_g); average adjacent minimizers at an exact half-weight boundary.',
      interactions={'within':'Disjoint chemistry vs geometry blocks, inherited intent.',
        'physical':'Disjoint motifs: ion×coordination; host chemistry×anion clearance/radial geometry; hop/density/volume×cage distortion/angles/site volume. No overlapping bridge feature or monotonic claim.'},
      selection='Inner three grouped folds; equal-group MAE; 0.01eV practical band then fewer features, complexity rank/depth/tree count, pooled MAE and stable ID. Never outer-test selection.',
      outer_split_manifest_sha256=sha(OUT/'Validation/split_manifest.csv'),
      endpoint_contract='Independent source-reconstructed known-path endpoints supported by the published data workflow, not target NEB intermediates. Cross-cell scalar deltas are configuration comparisons; no interpolation without a justified common cell.',
      uncertainty='GP conditional SD; at most12 training-group-deletion fits for selected XGB; uncalibrated.',
      seeds=[404,405,406],seed_sensitivity='X0_CP19_fixed and X2_endpoint_depth2 on historical A; fixed in advance, no seed selection.',
      promotion='Require positive LOGO and threefold gains vs both median references, group-balanced gains, stability and inference availability; all developmental. No automatic CP19 replacement.',
      hybrid={'bulk_weights_sha256':'9d200ba7378d72027c3bf912e7cdb7c1ac80267b6f6e3ba5784260e7e594af1e','barrier_finetuned_weights_allowed':False,
        'representation':'Concatenate global endpoint mean/delta and migrating-site endpoint mean/delta (1024dims); frozen encoder, no barrier-supervised backbone update.',
        'dimension_reduction':'Train-only standardization and PCA min(8,n_train−1); never fitted across the outer holdout.',
        'probe':'Ridge alpha10 on training-only PCA; a frozen neural encoder with linear barrier readout, not published MODEL3 fine-tuning.',
        'XGB_recipe':'Fixed X2 equal-group depth2,120trees,learning_rate0.03; physical19, PCA-only and physical19+PCA matched controls.',
        'ensemble':'Fixed physical X2 + frozen-MPT Ridge probe; alpha in [0,.25,.5,.75,1] selected from training-group OOF predictions only; not selected on outer labels.',
        'ordered_path':'Five MIC-interpolated snapshots only where common cell, atom mapping and unique image hold; gross collision guard0.5Å. No actual NEB image is predictive.'},
      new154_training_allowed=False,source_framework_identifiers_as_predictors=False,no_commit_push=True)
    dest.write_text(json.dumps(data,indent=2)+'\n');log('CP20B_protocol_frozen',command=' '.join(sys.argv),recipes=len(recipes),sha256=sha(dest));verify();print('Frozen16recipes,9ablations and cooperative controls.')

if __name__=='__main__':main()
