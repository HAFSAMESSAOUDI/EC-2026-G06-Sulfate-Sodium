"""Flash évaporateur-cristalliseur à pression imposée (équivalent du cas DWSIM e-NRTL).

Entrées comme dans DWSIM : alimentation (F, w, T_in), pression P de l'évaporateur
et puissance Q du chauffeur. Inconnues : T, vapeur, cristaux, liqueur mère.

Équations résolues :
  1. équilibre liquide-vapeur : a_w(m, T) * p_sat(T) = P  (Pitzer, thermo.py) ;
  2. équilibre solide-liquide : liqueur saturée dès que des cristaux existent ;
  3. bilans de matière (bilans.bilan_matiere) ;
  4. bilan d'énergie (bilans.bilan_energie).

Avec cristaux, T est fixée par P seule (liqueur saturée : T = T_sat(P)).
Q fixe alors la quantité d'eau évaporée, résolue par brentq.
"""
from scipy.optimize import brentq

from .bilans import bilan_energie, bilan_matiere
from .equilibre import T_TRANSITION, solubilite
from .thermo import (molalite_depuis_solubilite, temperature_ebullition)

T_MAX = 100.0  # °C : limite du tableau de solubilité


def temperature_saturation(P_kPa):
    """T (°C) où la liqueur saturée en thénardite bout sous P_kPa."""
    def f(T):
        from .thermo import pression_vapeur_solution
        return pression_vapeur_solution(molalite_depuis_solubilite(solubilite(T)), T) - P_kPa
    lo, hi = T_TRANSITION + 1e-6, T_MAX
    if f(lo) > 0 or f(hi) < 0:
        raise ValueError(f"P = {P_kPa} kPa : la liqueur saturée bout hors de "
                         f"{lo:.1f}-{hi:.0f} °C (thénardite).")
    return brentq(f, lo, hi, xtol=1e-10)


def _etat_pour_evaporation(F, w, P_kPa, V):
    """(T, bilan de matière) pour une quantité d'eau évaporée V (kg/s)."""
    eau_liq = F * (1.0 - w) - V
    if eau_liq <= 0:
        raise ValueError("Évaporation supérieure ou égale à l'eau disponible.")
    m_libre = (F * w / eau_liq) * 1000.0 / 142.04
    T_s = temperature_saturation(P_kPa)
    m_sat = molalite_depuis_solubilite(solubilite(T_s))
    T = temperature_ebullition(P_kPa, m_libre) if m_libre < m_sat else T_s
    return T, bilan_matiere(F, w, T, V)


def flash(F, w, T_in, P_kPa, cp, Q=None, vapeur=None, dH_cristallisation=None):
    """Résout le flash. Fournir exactement un de : Q (kW) ou vapeur (kg/s)."""
    if (Q is None) == (vapeur is None):
        raise ValueError("Fournir exactement un des deux : Q ou vapeur.")
    eau = F * (1.0 - w)

    def puissance(V):
        T, mat = _etat_pour_evaporation(F, w, P_kPa, V)
        return T, mat, bilan_energie(F, cp, T_in, T, V, dH_cristallisation, mat["cristaux"])

    if vapeur is None:
        V0 = 1e-9
        T0, _, e0 = puissance(V0)
        if Q <= e0["Q_total"]:      # liquide sous-refroidi : pas d'ébullition
            T = T_in + Q / (F * cp)
            vapeur = 0.0
            mat = bilan_matiere(F, w, T, 0.0)
            en = bilan_energie(F, cp, T_in, T, 0.0)
            return {**mat, **en, "T_C": T, "P_kPa": P_kPa, "Q_impose": Q}
        V1 = eau * (1 - 1e-9)
        q_max = puissance(V1)[2]["Q_total"]
        if Q > q_max:
            raise ValueError(f"Puissance trop élevée : {Q:.0f} kW évaporerait toute l'eau "
                             f"(maximum {q_max:.0f} kW pour cette alimentation et cette pression).")
        vapeur = brentq(lambda V: puissance(V)[2]["Q_total"] - Q, V0, V1, xtol=1e-14)
    T, mat, en = puissance(vapeur)
    return {**mat, **en, "T_C": T, "P_kPa": P_kPa, "Q_impose": Q}
