"""Corruption processes. corrupt(t, x, clean_y, history) -> (observed_y, logger_metadata).

Policy receives only observed_y. Metadata ("corrupted", "c") is logger-only.
  Clean            : c_t = 0
  RandomSparse     : oblivious; C indices fixed in advance (uniform over [0, T)), +/-A with random sign
  AdaptiveHide     : adaptive; sees query x and the location of the global maximiser x*; while budget remains,
                     corrupts queries within radius r of x* by -A (hides the optimum). Does not use future info.
Noise: clean_y + N(0, noise_std^2) is added before corruption in every regime.
"""
from __future__ import annotations

import torch


class Base:
    def __init__(self, T, noise_std, seed):
        self.g = torch.Generator().manual_seed(seed * 104729 + 3)
        self.noise_std = noise_std
        self.used = 0

    def noise(self):
        return float(self.noise_std * torch.randn((), generator=self.g))


class Clean(Base):
    def __call__(self, t, x, cy, hist):
        return cy + self.noise(), {"corrupted": False, "c": 0.0}


class RandomSparse(Base):
    def __init__(self, T, noise_std, seed, C, A):
        super().__init__(T, noise_std, seed)
        self.times = set(torch.randperm(T, generator=self.g)[:C].tolist())
        self.A = A

    def __call__(self, t, x, cy, hist):
        y = cy + self.noise()
        if t in self.times:
            c = self.A * (1.0 if torch.rand((), generator=self.g) < 0.5 else -1.0)
            self.used += 1
            return y + c, {"corrupted": True, "c": c}
        return y, {"corrupted": False, "c": 0.0}


class AdaptiveHide(Base):
    def __init__(self, T, noise_std, seed, C, A, xstar, radius):
        super().__init__(T, noise_std, seed)
        self.C, self.A, self.xstar, self.r = C, A, torch.as_tensor(xstar, dtype=torch.float64), radius

    def __call__(self, t, x, cy, hist):
        y = cy + self.noise()
        if self.used < self.C and float((x - self.xstar).norm()) <= self.r:
            self.used += 1
            return y - self.A, {"corrupted": True, "c": -self.A}
        return y, {"corrupted": False, "c": 0.0}
