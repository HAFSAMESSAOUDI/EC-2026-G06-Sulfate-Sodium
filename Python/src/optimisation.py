"""Optimisation : énergie spécifique d'évaporation-cristallisation.

Variable : pression P de l'évaporateur. Elle fixe la température (liqueur saturée
en ébullition : T = T_sat(P)), donc la solubilité, l'eau à évaporer et la puissance.
Rendement cristallin imposé.
"""
import numpy as np
from scipy.optimize import minimize_scalar

from .flash import flash, temperature_saturation
from .scenarios import CP_ALIMENTATION
from .solveur import resoudre

P_MIN, P_MAX = 6.0, 90.0  # kPa : T de saturation entre ~36 et ~98 °C


def energie_specifique(P_kPa, rendement=0.55, F=1.0, w_sel=0.10, T_in=25.0, cp=CP_ALIMENTATION):
    """Énergie (kJ) par kg de cristaux pour une évaporation à P_kPa."""
    T = temperature_saturation(P_kPa)
    return resoudre(F, w_sel, T_in, T, cp, rendement=rendement)[
        "energie_specifique_kJ_par_kg_cristaux"]


def optimiser_pression(rendement=0.55, P_min=P_MIN, P_max=P_MAX):
    """Pression qui minimise l'énergie par kg de cristaux ; retourne (P, T, E)."""
    res = minimize_scalar(lambda P: energie_specifique(P, rendement),
                          bounds=(P_min, P_max), method="bounded")
    return res.x, temperature_saturation(res.x), res.fun


def courbe_pression(rendement=0.55, P_min=P_MIN, P_max=P_MAX, n=33):
    P = np.linspace(P_min, P_max, n)
    return P, np.array([energie_specifique(p, rendement) for p in P])


def courbe_rendement(P_kPa=47.0, rendements=None):
    rendements = np.linspace(0.2, 0.9, 15) if rendements is None else rendements
    return rendements, np.array([energie_specifique(P_kPa, r) for r in rendements])
