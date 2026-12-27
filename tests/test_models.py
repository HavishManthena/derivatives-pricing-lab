import unittest
import numpy as np
import numpy as np
from pricing import *

def test_known_price():
    np.testing.assert_allclose(bsm(100, 100, 1, 0.05, 0.2), 10.45058357, rtol=1e-06, atol=1e-07)

def test_parity():
    c = bsm(100, 105, 2, 0.03, 0.3, 0.02)
    p = bsm(100, 105, 2, 0.03, 0.3, 0.02, 'put')
    np.testing.assert_allclose(c - p, 100 * np.exp(-0.04) - 105 * np.exp(-0.06), rtol=1e-06, atol=1e-12)

def test_implied_roundtrip():
    for v in [0.1, 0.25, 0.8]:
        p = bsm(100, 105, 1, 0.03, v)
        np.testing.assert_allclose(implied_vol(p, 100, 105, 1, 0.03), v, rtol=1e-06, atol=1e-12)

def test_delta_and_gamma():
    s = 100
    h = 0.01
    g = greeks(s, 100, 1, 0.05, 0.2)
    lo = bsm(s - h, 100, 1, 0.05, 0.2)
    hi = bsm(s + h, 100, 1, 0.05, 0.2)
    mid = bsm(s, 100, 1, 0.05, 0.2)
    np.testing.assert_allclose(g['delta'], (hi - lo) / (2 * h), rtol=1e-06, atol=1e-12)
    np.testing.assert_allclose(g['gamma'], (hi - 2 * mid + lo) / h ** 2, rtol=1e-05, atol=1e-12)

def test_lattice():
    np.testing.assert_allclose(crr(100, 100, 1, 0.05, 0.2, steps=1000), bsm(100, 100, 1, 0.05, 0.2), rtol=1e-06, atol=0.01)

def test_american_put():
    assert crr(100, 100, 1, 0.05, 0.2, kind='put', american=True) > crr(100, 100, 1, 0.05, 0.2, kind='put')

def test_mc():
    mc = antithetic_mc(100, 100, 1, 0.05, 0.2)
    assert abs(mc['value'] - bsm(100, 100, 1, 0.05, 0.2)) < 4 * mc['standard_error']

def test_bounds():
    with unittest.TestCase().assertRaises(ValueError):
        implied_vol(120, 100, 100, 1, 0.05)

def load_tests(loader, tests, pattern):
    return unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f))
