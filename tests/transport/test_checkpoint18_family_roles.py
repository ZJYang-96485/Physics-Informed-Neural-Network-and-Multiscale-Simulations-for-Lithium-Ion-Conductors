"""Validation groups can ignore chemistry without erasing mobile-site roles."""
import sys,unittest
from pathlib import Path
from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'results/ml'))
from checkpoint18_structural_family_proposal import host_composition_key,role_structure,Union


class FamilyRoles(unittest.TestCase):
    def test_host_key_keeps_different_Li_counts_together(self):
        a=Structure.from_file(ROOT/'results/ml/checkpoint18_sources/Sato2012_table_reconstruction.cif')
        b=a.copy();b.remove_sites([next(i for i,s in enumerate(b) if s.specie.symbol=='Li')])
        self.assertEqual(host_composition_key(a),host_composition_key(b))

    def test_role_prototype_matches_host_substitution_and_preserves_mobile_role(self):
        a=Structure.from_file(ROOT/'results/ml/checkpoint18_sources/Sato2012_table_reconstruction.cif')
        b=a.copy();b.replace_species({'Mn':'Fe','O':'S'})
        matcher=StructureMatcher(ltol=.15,stol=.15,angle_tol=3)
        self.assertTrue(matcher.fit(role_structure(a),role_structure(b)))
        c=a.copy();c.replace_species({'Li':'Na'})
        self.assertFalse(matcher.fit(role_structure(a),role_structure(c)))

    def test_transitive_groups_prevent_pairwise_bridge_leakage(self):
        u=Union(['a','b','c']);u.join('a','b');u.join('b','c')
        self.assertEqual(len({u.find(x) for x in ['a','b','c']}),1)


if __name__=='__main__':unittest.main()
