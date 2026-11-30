"""Exact identifier representations are separate from phase correspondence."""
import sys,unittest
from pathlib import Path
from emmet.core.mpid import AlphaID
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'results/ml'))
from checkpoint18_mp_linkage_audit import canonical_mp_id


class MPIdentifiers(unittest.TestCase):
    def test_every_source_parent_round_trips_through_official_alpha_encoding(self):
        ids=pd.read_csv(ROOT/'results/ml/checkpoint18_parent_structure_crosswalk.csv').material_id
        for raw in ids:
            alpha=str(AlphaID(raw,padlen=8))
            self.assertEqual(canonical_mp_id(alpha),raw)
            self.assertEqual(canonical_mp_id(raw),raw)

    def test_known_cache_representation_is_exact(self):
        self.assertEqual(canonical_mp_id('mp-aaabfvhg'),'mp-559240')
        self.assertEqual(int(AlphaID('mp-aaabfvhg')),559240)

    def test_ambiguous_suffix_and_non_MP_identifiers_rejected(self):
        for raw in ['Li2MnSiO4','559240','mp-559240-old','mp-a1','MP-559240','',None]:
            with self.assertRaises(ValueError):canonical_mp_id(raw)


if __name__=='__main__':unittest.main()
