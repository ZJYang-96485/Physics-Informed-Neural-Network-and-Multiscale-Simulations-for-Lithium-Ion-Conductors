"""Primary-paper arithmetic review, separate from all training/source datasets.

Gurmesa2021 DOI10.1039/D1RA00642H pp9724,9728. Values below are transcribed
from rendered Table3, not digitized curves or experimental observations.
The paper assumes nu=1e13/s and D=a^2*nu*exp(-Eb/kBT). We reproduce THAT
formula only to audit the publication, never to fill material labels/rates.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();paper=Path('/tmp/checkpoint18_Gurmesa2021_surface.pdf')
    if not paper.is_file() or paper.read_bytes()[:5]!=b'%PDF-':raise FileNotFoundError('Retain the reviewed primary-paper copy before reproducing this audit')
    if sha(paper)!='9b03b49a727022fc44589b71d1bfa65798fb68fc85f0cd418364431f1f6b7667':
        raise ValueError('Primary-paper review copy changed; verify identity/rendered table before reuse')
    # Printed hop, length(A), barrier(eV), rate(s^-1), D(cm^2/s), rate last-digit half-width.
    printed=[('bulk','AB',3.13,.73,4.50e-7,4.40e-15,.005e-7),
      ('bulk','BC',3.13,.84,6.0e-9,6.10e-17,.05e-9),
      ('bulk','AE',3.19,.74,3.50e-7,3.10e-15,.005e-7),
      ('bulk','EF',3.18,.88,1.00e-9,1.30e-17,.005e-9),
      ('bulk','AG',3.13,.73,4.51e-7,4.40e-15,.005e-7),
      ('bulk','GH',4.41,1.88,1.60e-19,3.10e-34,.005e-19),
      ('001_surface','AB_XY',4.44,.06,1.09e12,2.14e-3,.005e12),
      ('001_surface','BC_X',3.14,.25,5.90e8,5.83e-7,.005e8),
      ('001_surface','BD_Y',2.94,.39,2.09e6,1.81e-9,.005e6),
      ('001_surface','AE_Z',2.99,.22,1.90e9,1.71e-6,.005e9)]
    T=298.;nu=1e13;KB=8.6173326e-5;rows=[]
    for specimen,path,a,E,r,D,dr in printed:
        reconstructed=nu*np.exp(-E/(KB*T))
        # Conventional nearest rounding at two displayed decimals is an explicit
        # diagnostic assumption, not a statement about unpublished precision.
        rate_low=nu*np.exp(-(E+.005)/(KB*T));rate_high=nu*np.exp(-(E-.005)/(KB*T))
        formula_D=a*a*1e-16*r
        implied_nu=r*np.exp(E/(KB*T))
        rows.append(dict(reference_DOI='10.1039/D1RA00642H',source_location='p9728 Table3; formula/parameters p9724',
            specimen=specimen,path=path,published_hop_length_A=a,published_barrier_eV=E,
            published_rate_s=r,published_D_cm2_s=D,paper_temperature_K=T,
            assumed_paper_prefactor_s=nu,paper_KB_eV_K=KB,
            formula_reproduced_rate_s=reconstructed,formula_D_from_published_rate_cm2_s=formula_D,
            published_rate_over_formula_rate=r/reconstructed,
            published_D_over_a2_published_rate=D/formula_D,
            implied_prefactor_from_published_rate_s=implied_nu,
            expected_rate_lower_from_display_rounding_s=rate_low,
            expected_rate_upper_from_display_rounding_s=rate_high,
            rate_consistent_with_formula_under_display_rounding=bool(r+dr>=rate_low and r-dr<=rate_high),
            interpretation='publication arithmetic context only; preserve published entries; no source correction, independently calculated prefactor or charge-mobility label',
            used_in_training=False,used_as_external_mobility_holdout=False))
    frame=pd.DataFrame(rows);frame.to_csv(R/'checkpoint18_gurmesa_transport_arithmetic.csv',index=False)
    flags=frame[~frame.rate_consistent_with_formula_under_display_rounding]
    if len(frame)!=10 or set(flags.path)!=set(['AB','BC','AE','EF','AG']):
        raise AssertionError('Rendered-table transcription/arithmetic classification changed; review original table')
    summary=dict(status='primary_paper_formula_audit_complete',
        source_DOI='10.1039/D1RA00642H',source_PDF_sha256=sha(paper),
        source_review='primary article identity checked against publisher metadata; rendered PDF pages4and8 (printed9724,9728) reviewed',
        review_copy_url='https://pdfs.semanticscholar.org/e841/cc1a1b2da3a8a439cbeb06bfe0cb320465de.pdf',
        publisher_PDF_and_HTML_attempt='403; landing record and rehosted primary PDF available',
        table_rows=10,table_rate_formula_disagreements_under_display_rounding=len(flags),
        flagged_bulk_paths=flags.path.tolist(),
        rounding_assumption='nearest rounding of displayed barriers at0.01eV and rate last digit; not a recovered unrounded dataset',
        additional_primary_text_conflict='bulkGH D is3.10e-34cm2/s in Table3, but3.12e-32 in the first SectionD paragraph; both source statements preserved',
        physical_scope='GPAW spin-polarized PBE+U, U3eV, bulk and slab calculations; assumed1e13/s prefactor, not harmonic prefactors or complete collective rate-network targets',
        exact_LiTraj_path_correspondence_verified=False,material_labels_created=0,
        experimental_rows_added=0,training_rows_added=0,
        source_values_corrected=False,
        conclusion='do not import these estimates as charge mobility or copy their assumed prefactor; use context and explicit arithmetic flags only',
        script_sha256=sha(Path(__file__)))
    (R/'checkpoint18_gurmesa_arithmetic_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    verify();print('10primary table rows checked;5bulk rate/formula mismatches;0labels or experimental rows added')


if __name__=='__main__':main()
