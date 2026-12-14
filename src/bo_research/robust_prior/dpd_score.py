"""Scores for hyperprior updates (branch B).  Higher score = better predictive fit.

DPD (density-power) score, alpha > 0, Gaussian predictive q = N(mu, v), v >= v_min > 0:
    s_alpha(q, y) = q(y)^alpha / alpha - (1/(1+alpha)) * int q^{1+alpha}
    q(y)^alpha    = (2 pi v)^{-alpha/2} exp(-alpha (y-mu)^2 / (2v))
    int q^{1+alpha} = (2 pi v)^{-alpha/2} / sqrt(1+alpha)
Prior art: Basu et al. (1998); Ghosh & Basu (2016) robust Bayes with DPD; Jewson, Smith & Holmes (2018).
Not a new invention.  The sign convention (positive = better) follows from it being the negative of the DPD loss
up to a y-independent constant.

Lemma B-S (boundedness).  With c(v) = (2 pi v)^{-alpha/2}:
    -c(v) (1+alpha)^{-3/2} <= s_alpha(q, y) <= c(v) (1/alpha - (1+alpha)^{-3/2}),
both ends attained (y -> inf, y = mu).  c(v) is decreasing in v, so for v >= v_min every score lies in
[-c_min (1+alpha)^{-3/2}, c_min (1/alpha - (1+alpha)^{-3/2})], c_min = (2 pi v_min)^{-alpha/2}.  Hence
S_alpha := max|s| = c_min max(1/alpha - (1+alpha)^{-3/2}, (1+alpha)^{-3/2}) and, for ANY two predictive laws with
variances >= v_min,  |s_p - s_q| <= D_alpha := c_min / alpha  ( <= 2 S_alpha ).
Lemma B-L (one-step log-odds).  w_{t+1}(p) = w_t(p) exp(eta s_p) / Z  =>
    log[w_{t+1}(p)/w_{t+1}(q)] - log[w_t(p)/w_t(q)] = eta (s_p - s_q),  |.| <= eta D_alpha <= 2 eta S_alpha.
(The normaliser Z cancels exactly.)  This is one-step stability only; no regret or identification claim.
Clipped log score (ablation, B7): s(q,y) = -0.5 log(2 pi v) - 0.5 min((y-mu)^2/v, k^2), k = 3.
"""
from __future__ import annotations

import math

import numpy as np


def dpd_score(y, mu, v, alpha):
    v = np.asarray(v, float)
    c = (2.0 * math.pi * v) ** (-alpha / 2.0)
    return c * (np.exp(-alpha * (y - mu) ** 2 / (2.0 * v)) / alpha - (1.0 + alpha) ** -1.5)


def log_score(y, mu, v):
    v = np.asarray(v, float)
    return -0.5 * np.log(2.0 * math.pi * v) - 0.5 * (y - mu) ** 2 / v


def clipped_log_score(y, mu, v, k=3.0):
    v = np.asarray(v, float)
    return -0.5 * np.log(2.0 * math.pi * v) - 0.5 * np.minimum((y - mu) ** 2 / v, k * k)


def dpd_bounds(alpha, v_min):
    c = (2.0 * math.pi * v_min) ** (-alpha / 2.0)
    lo, hi = -c * (1 + alpha) ** -1.5, c * (1.0 / alpha - (1 + alpha) ** -1.5)
    return {"lo": lo, "hi": hi, "S_alpha": max(abs(lo), abs(hi)), "D_alpha": c / alpha}


def score(kind, y, mu, v, alpha=0.1):
    if kind == "log":
        return log_score(y, mu, v)
    if kind == "clipped_log":
        return clipped_log_score(y, mu, v)
    if kind == "dpd":
        return dpd_score(y, mu, v, alpha)
    raise ValueError(kind)
