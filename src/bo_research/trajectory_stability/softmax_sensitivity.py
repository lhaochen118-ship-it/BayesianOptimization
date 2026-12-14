"""Softmax / Gibbs-policy total-variation sensitivity (branch C, Lemma C0).

Lemma C0.  For z, z' in R^n, TV(softmax(z), softmax(z')) <= min(1, osc(z' - z)/4) <= min(1, ||z' - z||_inf / 2),
osc(u) = max_i u_i - min_i u_i, TV = 0.5 * l1.  Hence TV(softmax(eta a), softmax(eta a')) <= min(1, eta ||a-a'||_inf)
(the spec's form) holds with a factor-2 margin, and the osc/4 form is attained to first order
(n = 2, z = 0, z' = (0, d): TV = tanh(d/4)/2 ~ d/4).
Proof (complete).  z(s) = z + s u, u = z' - z, p(s) = softmax(z(s)).  dp_i/ds = p_i (u_i - E_p[u]), so
||dp/ds||_1 = E_p|u - E_p u|, the mean absolute deviation of a random variable U = u_I (I ~ p) supported in
[min u, max u]; for any variable supported on an interval of length r, E|U - EU| <= r/2 (the MAD is maximised by
the two-point law with mass 1/2 at each end).  Integrating over s in [0,1]: ||p(1) - p(0)||_1 <= osc(u)/2, so
TV <= osc(u)/4 <= ||u||_inf/2.  TV <= 1 trivially.
Mixture.  pi = (1-eps) q + eps U with the SAME U: pi - pi' = (1-eps)(q - q'), so TV is multiplied by (1-eps).
"""
from __future__ import annotations

import numpy as np


def softmax(z):
    z = np.asarray(z, float)
    m = z.max(axis=-1, keepdims=True)
    e = np.exp(z - m)
    return e / e.sum(axis=-1, keepdims=True)


def gibbs(a, eta, eps=0.0):
    a = np.asarray(a, float)
    return (1.0 - eps) * softmax(eta * a) + eps / a.shape[-1]


def tv(p, q):
    return 0.5 * np.abs(np.asarray(p) - np.asarray(q)).sum(axis=-1)


def tv_bound(a, a2, eta, eps=0.0, sharp=False):
    """spec form (1-eps) min(1, eta ||a'-a||_inf); sharp=True: (1-eps) min(1, eta osc(a'-a)/4)."""
    u = np.asarray(a2, float) - np.asarray(a, float)
    d = 0.25 * (u.max(-1) - u.min(-1)) if sharp else np.abs(u).max(-1)
    return (1.0 - eps) * np.minimum(1.0, eta * d)
