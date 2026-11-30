"""Separate unfilled electronic-feature specification; no electronic calculation.

The primary 85-variable registry and 27-feature proposal are unchanged. These
optional definitions need protocol/method review and real supporting outputs
before registration or a later ablation. MP annotations cannot fill this block.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();data=pd.read_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv')
    definitions=[dict(feature_name='optional_DFT_band_gap_eV',units='eV',
        proposed_definition='same-cohort Kohn-Sham eigenvalue gap between occupied and unoccupied states under declared spin/occupation/k-mesh conventions at the independently relaxed configuration',
        required_inputs='accepted equilibrium geometry, electronic/magnetic branch, PAW/functional/U/occupation convention, converged eigenvalues/k mesh',
        normalization='energy difference; invariant to periodic cell replication when electronic sampling is equivalent',
        reference_required=False,method_review='verify spin channel and occupation/band-edge definitions; no optical-gap or transport-conductivity substitution',
        scientific_caveat='functional-dependent electronic descriptor, not an ionic barrier or experimental conductivity'),
      dict(feature_name='optional_DFT_DOS_at_Fermi',units='states/(eV atom)',
        proposed_definition='spin-summed electronic DOS evaluated at the declared Fermi-energy convention, divided by total atoms in the equilibrium calculation cell',
        required_inputs='accepted equilibrium geometry and electronic branch, dense converged k mesh, declared DOS broadening/integration and Fermi convention',
        normalization='per total atom; raw states/eV per supercell is excluded',
        reference_required=False,method_review='test k-mesh/broadening convergence and band-gap Fermi placement; Gaussian tails are not automatically metallic transport',
        scientific_caveat='DOS alone does not determine electronic conductivity or isolate ionic current'),
      dict(feature_name='optional_DFT_charge_redistribution',units='e per mobile ion',
        proposed_definition='PROPOSAL: mean mobile-ion partial charge in the vacancy configuration minus its mean in an independently calculated full-occupancy reference of the verified same host phase',
        required_inputs='both independent equilibrium charge densities, verified atom/host-phase correspondence, identical declared population partition and pseudopotential-valence convention',
        normalization='average over modeled mobile ions in each declared composition; record both reference compositions/cells',
        reference_required=True,method_review='population-analysis method, density-grid convergence and full-occupancy reference are UNSELECTED; definition must be reviewed before implementation',
        scientific_caveat='partial-charge redistribution is method/reference dependent, not an oxidation-state proof or a target-path charge difference')]
    rows=[]
    for item in definitions:
        item.update(definition_status='proposed_pending_physical_method_review',
            primary_model_included=False,implementation_available=False,
            compatible_archived_values_available=False,availability_percent=0.,
            target_NEB_or_KMC_required=False,
            unseen_candidate_route='independent pre-NEB equilibrium electronic calculations after protocol/method review',
            source_fidelity='must match accepted target/feature electronic cohort; not MP/UMA/BVSE substitution',
            primary_output_documentation='https://vasp.at/wiki/index.php/DOSCAR;https://vasp.at/wiki/index.php/CHGCAR;https://vasp.at/wiki/index.php/Smearing_technique')
        for record in data.itertuples():
            rows.append(dict(observation_id=record.observation_id,material_id=record.material_id,
                feature_name=item['feature_name'],value=np.nan,units=item['units'],
                available=False,primary_model_included=False,
                absence_reason='no compatible archived eigenvalues/DOS/charge-density outputs; proposed method/reference not yet accepted',
                fidelity_substitution_permitted=False))
    registry=pd.DataFrame(definitions);available=pd.DataFrame(rows)
    registry.to_csv(R/'checkpoint18_optional_electronic_registry.csv',index=False)
    available.to_csv(R/'checkpoint18_optional_electronic_availability.csv',index=False)
    if len(available)!=3*len(data) or available.value.notna().any() or available.available.any():
        raise AssertionError('Optional electronic preparation fabricated values or lost planned rows')
    primary_registry=R/'checkpoint18_mobility_feature_registry.csv'
    primary_manifest=R/'checkpoint18_feature_set_manifest.json'
    feature_sets=json.loads(primary_manifest.read_text())['feature_sets']
    summary=dict(status='separate_optional_block_specified_not_implemented',registered_optional_proposals=3,
        planned_phase_SOC_T_rows=len(data),availability_rows=len(available),compatible_available_values=0,
        primary_feature_registry_unchanged=True,primary_variables=len(pd.read_csv(primary_registry)),
        primary_combined_feature_count=len(feature_sets['combined_available_structural_proposal']),
        primary_registry_sha256=sha(primary_registry),primary_feature_manifest_sha256=sha(primary_manifest),
        DFT_jobs_launched=0,dependencies_installed=0,Materials_Project_values_substituted=False,
        future_use='review definitions/protocol, obtain independent equilibrium electronic outputs, register validated features and test a separate grouped ablation; never add these columns automatically',
        source_planned_dataset_sha256=sha(R/'checkpoint18_dft_mobility_feature_dataset.csv'),
        script_sha256=sha(Path(__file__)))
    (R/'checkpoint18_optional_electronic_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    verify();print(f'{len(registry)}optional electronic proposals;{len(available)}explicit unavailable entries; primary block unchanged;0DFT jobs')


if __name__=='__main__':main()
