"""Assemble seven original vector figure pages, without reusing literature graphics."""
import pandas as pd
from common import *
def work():
    story=pd.read_csv(OUT/'figures/08_Presentation_Selection/presentation_storyboard.csv')
    subprocess.run(['pdfunite',*[str(OUT/n) for n in story.PDF],str(OUT/'Checkpoint22M_Presentation_Figures.pdf')],check=True,capture_output=True)
    dump('presentation_packet.json',dict(created_UTC=now(),pages=len(story),figure_order=story.figure_id.tolist(),
        inputs={n:sha(OUT/n) for n in story.PDF},source_figures_vector=True,literature_graphics_reused=False,
        purpose='Seven-figure review/presentation packet; use original captions and storyboard',
        PDF_sha256=sha(OUT/'Checkpoint22M_Presentation_Figures.pdf')))
INPUTS=[OUT/'figures/08_Presentation_Selection/presentation_storyboard.csv',Path(__file__),OUT/'common.py']
if (OUT/'figure_manifest.csv').exists():INPUTS+=[OUT/n for n in pd.read_csv(OUT/'figure_manifest.csv').PDF]
OUTPUTS=['Checkpoint22M_Presentation_Figures.pdf','presentation_packet.json']
if __name__=='__main__':stage('11_presentation_packet',INPUTS,OUTPUTS,work)
