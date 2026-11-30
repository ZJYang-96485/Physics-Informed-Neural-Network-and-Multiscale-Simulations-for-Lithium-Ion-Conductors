import ast,unittest
from pathlib import Path
import numpy as np
from src.transport.checkpoint18_future_modeling import grouped_evaluate_accepted_population,regression_metrics,family_bootstrap_interval


class DisabledFutureModeling(unittest.TestCase):
    def test_disabled_entry_rejects_before_importing_or_constructing_estimator(self):
        with self.assertRaisesRegex(RuntimeError,'ML fitting disabled'):
            grouped_evaluate_accepted_population(None,None,None,None,None)

    def test_static_fit_sites_are_only_inside_explicitly_guarded_function(self):
        path=Path(__file__).resolve().parents[2]/'src/transport/checkpoint18_future_modeling.py'
        tree=ast.parse(path.read_text());functions=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
        entry=next(n for n in functions if n.name=='grouped_evaluate_accepted_population')
        guard=entry.body[1] # docstring then explicit disabled guard
        self.assertIsInstance(guard,ast.If)
        self.assertIn('execute_training is not True',ast.unparse(guard.test))
        self.assertTrue(any(isinstance(n,ast.Raise) for n in ast.walk(guard)))
        for node in tree.body:
            self.assertFalse(isinstance(node,ast.Expr) and isinstance(node.value,ast.Call))

    def test_family_balanced_metrics_do_not_count_temperature_rows_as_families(self):
        actual=np.zeros(4);predicted=np.array([0.,0.,0.,4.]);groups=['A','A','A','B']
        result=regression_metrics(actual,predicted,groups)
        self.assertEqual(result['MAE_log10'],1.);self.assertEqual(result['equal_family_MAE_log10'],2.)
        self.assertEqual(result['families'],2);self.assertTrue(np.isnan(result['R2']))
        lo,hi=family_bootstrap_interval(actual,predicted,groups,repeats=2000)
        self.assertEqual(lo,0.);self.assertEqual(hi,4.)


if __name__=='__main__':unittest.main()
