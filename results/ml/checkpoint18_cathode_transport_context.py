"""Primary-author contextual evidence; no acquisition of a scientific dataset.

The poster and publication abstracts are literature sources. Activation
energies are retained in their original transport interpretation, never merged
with NEB path barriers or mobility training labels.
"""
import json,sys
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';REF=ROOT/'references/checkpoint18'
sys.path.insert(0,str(R));from checkpoint18_preflight import verify,sha


def main():
    verify();rows=[]
    values={'electronic conductivity activation energy':[.59,.59,.55],
            'ionic conductivity activation energy':[.74,.62,.62],
            'chemical diffusion activation energy':[.95,.70,.75]}
    for quantity,energies in values.items():
        for axis,value in zip(['a','b','c'],energies):
            rows.append(dict(material='LiFePO4',specimen='nominally pure single crystal, author poster summary',
                crystallographic_axis=axis,quantity=quantity,value=value,unit='eV',
                temperature_range_K='',SOC='',source='Amin, Weichert, Maier: Defect Chemistry of LiFePO4 Based on Single Crystal Experiments',
                source_url='https://www.fkf.mpg.de/3118099/PosterDefect_final.pdf',
                exact_location='poster TableI; heading gives300K context, not a documented Arrhenius fitting range',
                related_publication_DOI='10.1149/1.2839626;10.1149/1.2388240',
                numerical_verification='primary author poster text AND rendered table checked; related journal full tables not retrieved',
                DFT_migration_barrier_label=False,direct_mobility_label=False,training_eligible=False,
                limitation='apparent transport activation includes defect populations/association/thermodynamics; no direct equality to an isolated-hop electronic NEB barrier'))
    rows.append(dict(material='LiFePO4',specimen='defect-model extraction from single-crystal experiments',
        crystallographic_axis='',quantity='model-extracted Li-vacancy migration enthalpy',value=.55,unit='eV',
        temperature_range_K='',SOC='',source='same primary author poster',source_url='https://www.fkf.mpg.de/3118099/PosterDefect_final.pdf',
        exact_location='poster TableVI, h_v',related_publication_DOI='10.1149/1.2839626',
        numerical_verification='rendered primary poster checked; no unstated axis or temperature range inferred',
        DFT_migration_barrier_label=False,direct_mobility_label=False,training_eligible=False,
        limitation='defect-chemical model estimate; no exact phase/SOC/defect mapping to reconstructed DFT path'))
    pd.DataFrame(rows).to_csv(REF/'cathode_transport_activation_context.csv',index=False)
    sources=[dict(source_url='https://www.fkf.mpg.de/3118099/PosterDefect_final.pdf',
        local_review_copy='/tmp/checkpoint18_Amin_defect_poster.pdf',sha256=sha(Path('/tmp/checkpoint18_Amin_defect_poster.pdf')),
        source_kind='primary author poster',access='full PDF read and rendered',
        important_definition='Eq5 normalizes ionic mobility to Li-vacancy concentration; Eq6 includes ambipolar and trapping terms',
        year='not assigned: poster publication date not established'),
      dict(source_url='https://www.sciencedirect.com/science/article/pii/S0167273808005158',
        DOI='10.1016/j.ssi.2008.06.028',source_kind='primary publisher abstract and available methods excerpt',
        access='abstract and limited methods only; full numeric conductivity curves not extracted',
        important_definition='reports predominantly b-axis transport in Pnma notation; do not conflate with the other single-crystal specimen or Pbnm axis labels'),
      dict(source_url='https://dspace.mit.edu/entities/publication/75e15451-284a-4b4f-b6be-2945d341acac',
        DOI='10.1149/2.0131608jes',source_kind='primary author repository publication record',
        access='record/abstract reviewed; direct PDF returned429; no numeric curves extracted',
        important_definition='NMC333 and NMC523 as a function of Li content; NOT a LiFePO4 review or a matched LiTraj pilot label')]
    (REF/'cathode_context_source_review.json').write_text(json.dumps(sources,indent=2)+'\n')
    verify();print('Context-only activation entries:',len(rows),'new mobility labels: 0')


if __name__=='__main__':main()
