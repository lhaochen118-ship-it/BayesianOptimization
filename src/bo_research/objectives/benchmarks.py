"""Benchmark objectives on [0,1]^d, formulated for MAXIMISATION (f = -original for minimisation problems).

optimum() returns the known maximum value (analytical) or a documented reference.
"""
from __future__ import annotations

import math

import torch

torch.set_default_dtype(torch.float64)


class Objective:
    name = "base"
    d = 1

    def evaluate(self, X: torch.Tensor) -> torch.Tensor:  # clean value, X in [0,1]^d, shape (n,d)
        raise NotImplementedError

    def optimum(self) -> float:
        raise NotImplementedError

    def domain(self):
        return torch.zeros(self.d), torch.ones(self.d)


class Forrester(Objective):
    name, d = "forrester", 1

    def evaluate(self, X):
        x = X[..., 0]
        return -((6 * x - 2) ** 2 * torch.sin(12 * x - 4))

    def optimum(self):  # max of -forrester at x~0.75725
        x = torch.linspace(0.7, 0.8, 200001)[:, None]
        return float(self.evaluate(x).max())


class Branin(Objective):
    name, d = "branin", 2

    def evaluate(self, X):
        x1, x2 = 15 * X[..., 0] - 5, 15 * X[..., 1]
        a, b, c, r, s, t = 1, 5.1 / (4 * math.pi**2), 5 / math.pi, 6, 10, 1 / (8 * math.pi)
        return -(a * (x2 - b * x1**2 + c * x1 - r) ** 2 + s * (1 - t) * torch.cos(x1) + s)

    def optimum(self):
        return -0.39788735772973816


class Hartmann6(Objective):
    name, d = "hartmann6", 6
    A = torch.tensor([[10, 3, 17, 3.5, 1.7, 8], [0.05, 10, 17, 0.1, 8, 14], [3, 3.5, 1.7, 10, 17, 8], [17, 8, 0.05, 10, 0.1, 14]])
    P = 1e-4 * torch.tensor([[1312, 1696, 5569, 124, 8283, 5886], [2329, 4135, 8307, 3736, 1004, 9991],
                             [2348, 1451, 3522, 2883, 3047, 6650], [4047, 8828, 8732, 5743, 1091, 381]])
    alpha = torch.tensor([1.0, 1.2, 3.0, 3.2])

    def evaluate(self, X):
        inner = (self.A * (X[..., None, :] - self.P) ** 2).sum(-1)
        return (self.alpha * torch.exp(-inner)).sum(-1)

    def optimum(self):
        return 3.322368011415515


class Ackley(Objective):
    name = "ackley"

    def __init__(self, d=10):
        self.d = d
        self.name = f"ackley{d}"

    def evaluate(self, X):
        z = 65.536 * X - 32.768  # standard domain [-32.768, 32.768]
        a, b, c = 20, 0.2, 2 * math.pi
        t1 = -a * torch.exp(-b * torch.sqrt((z**2).mean(-1)))
        t2 = -torch.exp(torch.cos(c * z).mean(-1))
        return -(t1 + t2 + a + math.e)

    def optimum(self):
        return 0.0


class AnisotropicQuadratic(Objective):
    """f(x) = -sum_i a_i (x_i - c_i)^2, a_i log-spaced in [1e-2, 1e2]; effective dimension ~ #large a_i."""

    def __init__(self, d=20, seed=0):
        self.d = d
        self.name = f"anisoquad{d}"
        g = torch.Generator().manual_seed(seed)
        self.a = torch.logspace(-2, 2, d)[torch.randperm(d, generator=g)]
        self.c = 0.2 + 0.6 * torch.rand(d, generator=g)

    def evaluate(self, X):
        return -(self.a * (X - self.c) ** 2).sum(-1)

    def optimum(self):
        return 0.0


def make(name: str) -> Objective:
    table = {"forrester": Forrester, "branin": Branin, "hartmann6": Hartmann6}
    if name in table:
        return table[name]()
    if name.startswith("ackley"):
        return Ackley(int(name[6:]))
    if name.startswith("anisoquad"):
        return AnisotropicQuadratic(int(name[9:]))
    raise ValueError(name)


ARGMAX = {
    "forrester": [0.7572487],
    "branin": [[0.1238938, 0.8166667], [0.5427728, 0.1516667], [0.9616520, 0.1650000]],
    "hartmann6": [0.20169, 0.150011, 0.476874, 0.275332, 0.311652, 0.6573],
}


def argmax_points(obj):
    if obj.name.startswith("ackley"):
        return torch.full((1, obj.d), 0.5)
    v = torch.tensor(ARGMAX[obj.name], dtype=torch.float64)
    return v.reshape(-1, obj.d)
