"""Reference counts must not turn API operations or previews into papers."""
import sys,unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'results/ml'))
from checkpoint18_url_reference_audit import classify_url
from checkpoint18_reference_preparation import normalize


class ReferenceRoles(unittest.TestCase):
    def test_all_frozen_URLs_have_a_literal_resource_role(self):
        master=pd.read_csv(ROOT/'references/references_master.csv').fillna('')
        urls=master[master.doi.eq('')].official_url
        self.assertEqual(len(urls),172)
        for url in urls:
            self.assertNotEqual(classify_url(url)['identifier_class'],'URL_resource_type_pending',url)

    def test_API_operations_and_plot_PDFs_are_not_publications(self):
        a=classify_url('https://zenodo.org/api/records/15537285/request-deletion')
        self.assertEqual(a['identifier_class'],'repository_administrative_endpoint_URL')
        b=classify_url('https://zenodo.org/api/records/15537285/files/cathode_plot.pdf/content')
        self.assertEqual(b['identifier_class'],'dataset_figure_file_URL')
        self.assertEqual(a['canonical_container'],b['canonical_container'])
        c=classify_url('https://zenodo.org/api/iiif/record:15537285:figure.pdf/full/%5E100')
        self.assertEqual(c['identifier_class'],'repository_image_preview_or_manifest_URL')

    def test_DOI_case_and_URL_case_are_different(self):
        self.assertEqual(normalize('https://doi.org/10.1039/C8RA00624E'),'10.1039/c8ra00624e')
        self.assertEqual(normalize('https://github.com/NRC-Mila/OBELiX'),'https://github.com/NRC-Mila/OBELiX')
        self.assertEqual(classify_url('https://doi.org/')['identifier_class'],'invalid_or_incomplete_resource_URL')


if __name__=='__main__':unittest.main()
