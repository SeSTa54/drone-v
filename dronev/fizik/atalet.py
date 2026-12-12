"""Basit katı atalet formülleri ve paralel eksen teoremi (K3)."""

import numpy as np


def kutu_ataleti(m, boyut_m):
    x, y, z = boyut_m
    return np.diag([m * (y * y + z * z) / 12, m * (x * x + z * z) / 12, m * (x * x + y * y) / 12])


def silindir_ataleti(m, r_m, h_m, eksen="z"):
    eksenel = m * r_m * r_m / 2
    yanal = m * (3 * r_m * r_m + h_m * h_m) / 12
    d = {"x": [eksenel, yanal, yanal], "y": [yanal, eksenel, yanal], "z": [yanal, yanal, eksenel]}[eksen]
    return np.diag(d)


def cubuk_ataleti(m, bas_m, son_m):
    """İnce çubuk: kendi kütle merkezinde atalet ve kütle merkezi."""
    a, b = np.asarray(bas_m, float), np.asarray(son_m, float)
    u = b - a
    L = np.linalg.norm(u)
    e = u / L
    I = m * L * L / 12 * (np.eye(3) - np.outer(e, e))
    return I, tuple((a + b) / 2)


def paralel_eksen(I_cog, m, d_m):
    d = np.asarray(d_m, float)
    return np.asarray(I_cog, float) + m * (d @ d * np.eye(3) - np.outer(d, d))


def ataletleri_topla(bilesenler, cog_m):
    cog = np.asarray(cog_m, float)
    I = np.zeros((3, 3))
    for b in bilesenler:
        I += paralel_eksen(np.array(b.atalet_kendi_3x3), b.kutle_kg, np.array(b.konum_m) - cog)
    return (I + I.T) / 2
