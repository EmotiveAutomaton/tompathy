import unittest

import numpy as np
import r47_clarify as c
import r47_inquiry as q


class Control(unittest.TestCase):
    def test_logistic_equivalence(self):
        from scipy.sparse import hstack
        from scipy.special import expit
        from sklearn.linear_model import LogisticRegression

        x = c.bag(["a b", "b c", "a a", "c c", "a b", "c a", "b", "a"])
        y = np.array([0, 1, 0, 1, 1, 0, 0, 1])
        ref = LogisticRegression(C=1, solver="liblinear", tol=1e-9, random_state=7).fit(
            x, y
        )
        full = hstack([x, np.ones((len(y), 1))], format="csr")
        np.testing.assert_allclose(
            expit(full @ c.logistic(full, y)), ref.predict_proba(x)[:, 1], atol=1e-6
        )

    def test_display(self):
        assert c.fixtures() == {"valid": 1, "invalidRejected": 6, "modelCalls": 0}

    def test_blind(self):
        x = {
            "conditions": "a(x)",
            "goals": "b(y)",
            "all_valid_qs": "['a','b']",
            "all_qs": "['a','b']",
            "gt_qs": "{'a'}",
        }
        a = c.feature(q.visible("Planning-Q", x))
        x.update(gt_qs="[]", all_qs="['a','b','No questions needed.']")
        assert c.feature(q.visible("Planning-Q", x)) == a
        assert not c.act(0.75, 1) and c.act(0.751, 1) and not c.act(1, 0)
        with self.assertRaises(ValueError):
            c.act(np.nan, 1)

    def test_support(self):
        assert not c.contested([2]) and c.contested([1, 2])
        assert not c.eligible_votes([0, 0, 0, 1]) and c.eligible_votes([0, 1, 2, 3])

    def test_fold(self):
        import json

        groups = np.repeat(np.arange(80), 2)
        cases = [q.Problem((f"thing({i})", "a(b)"), ("a", "b"), ()) for i in groups]
        labels = np.arange(len(groups)) % 2
        p, f = c.forecast(cases, groups, labels, lambda: None)
        self.assertEqual(
            json.loads(json.dumps([c.act(x, 1) for x in p])), [False] * len(cases)
        )
        assert np.allclose(p, 0.5, atol=1.0e-5) and (f[::2] == f[1::2]).all()
        other = labels.copy()
        other[f == 1] = 1
        z, _ = c.forecast(cases, groups, other, lambda: None)
        assert np.array_equal(z[f == 1], p[f == 1])
