import unittest
from src.transport.mobility_xgboost import assert_group_split
class TestGroupValidation(unittest.TestCase):
    def test_group_split(self): assert_group_split(['a','a','b'],[0,1],[2])
    def test_no_temperature_leak(self):
        with self.assertRaises(ValueError): assert_group_split(['a','a','b'],[0,2],[1])
