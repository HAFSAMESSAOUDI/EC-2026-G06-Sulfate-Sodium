"""Propriétés thermodynamiques de l'eau et des solutions aqueuses de Na2SO4.

Contenu :
  * constantes molaires, conversions, chaleur sensible ;
  * pression de saturation de l'eau (équation de Wagner, IAPWS) ;
  * chaleur latente de vaporisation (ajustement sur les tables de vapeur) ;
  * activité de l'eau d'une solution de Na2SO4 par le modèle de Pitzer :
    paramètres d'interaction à 25 °C, paramètre de Debye-Hückel A_phi(T)
    calculé à la température réelle ;
  * température d'ébullition d'une solution à la pression P (élévation du
    point d'ébullition), indispensable pour fixer T à partir de P.

Limites : les paramètres de Pitzer (beta0, beta1, C_phi) sont ceux de 25 °C.
Leur dépendance en température est négligée. Contrôle : à 82,24 °C et
29 % massique, le modèle donne p_vap = 47,2 kPa, contre 47,0 kPa imposés
dans le cas DWSIM e-NRTL (écart 0,5 %).
"""
import math

import numpy as np
from scipy.optimize import brentq

M_NA2SO4 = 142.04   # g/mol
M_H2O = 18.015      # g/mol
M_MIRABILITE = M_NA2SO4 + 10 * M_H2O  # Na2SO4.10H2O, g/mol

# --- Pression de saturation de l'eau (Wagner, constantes IAPWS) -------------
_TC, _PC = 647.096, 22064.0  # K, kPa
_W = (-7.85951783, 1.84408259, -11.7866497, 22.6807411, -15.9618719, 1.80122502)


def pression_saturation_eau(T_C):
    """Pression de vapeur saturante de l'eau pure (kPa), 0-150 °C."""
    Tk = T_C + 273.15
    t = 1.0 - Tk / _TC
    s = (_W[0] * t + _W[1] * t ** 1.5 + _W[2] * t ** 3 + _W[3] * t ** 3.5
         + _W[4] * t ** 4 + _W[5] * t ** 7.5)
    return _PC * math.exp(_TC / Tk * s)


# --- Chaleur latente ----------------------------------------------------------
# Cubique ajustée sur les tables de vapeur 0-110 °C (écart maximal 0,65 kJ/kg).
_LAMBDA = (-8.05490805e-06, -3.23787324e-04, -2.32591668e+00, 2.50081465e+03)


def chaleur_vaporisation_eau(T_C):
    """Chaleur latente de vaporisation de l'eau (kJ/kg), 0-110 °C."""
    return float(np.polyval(_LAMBDA, T_C))


def molaire_vers_massique(x_eau, x_sel):
    """Fractions molaires -> fractions massiques (eau, sel)."""
    m_eau, m_sel = x_eau * M_H2O, x_sel * M_NA2SO4
    return m_eau / (m_eau + m_sel), m_sel / (m_eau + m_sel)


def chaleur_sensible(F, cp, T_in, T_out):
    """Puissance de chauffage (kW) : F (kg/s) * cp (kJ/kg/K) * dT (K)."""
    return F * cp * (T_out - T_in)


# --- Modèle de Pitzer pour Na2SO4(aq) -----------------------------------------
BETA0, BETA1, C_PHI = 0.01958, 1.113, 0.00497   # 25 °C (Pitzer, 1987, tableau 3 ; Pitzer 1979 / Harvie et al. 1984)
_NU, _NU_M, _NU_X, _Z_M, _Z_X = 3, 2, 1, 1, 2


def molalite_depuis_massique(w):
    """Molalité (mol/kg d'eau) d'une liqueur de fraction massique w en Na2SO4."""
    return w / (1.0 - w) * 1000.0 / M_NA2SO4


def molalite_depuis_solubilite(s_g_100g):
    """Molalité d'une solution contenant s g de Na2SO4 pour 100 g d'eau."""
    return s_g_100g * 10.0 / M_NA2SO4


def A_phi(T_C):
    """Paramètre de Debye-Hückel (osmotique) de l'eau à T (°C), échelle molale.

    Calculé à partir de la permittivité (Malmberg-Maryott) et de la masse
    volumique de l'eau (Kell). Vaut 0,392 à 25 °C.
    """
    t = T_C
    eps = 87.740 - 0.40008 * t + 9.398e-4 * t ** 2 - 1.410e-6 * t ** 3
    rho = ((999.83952 + 16.945176 * t - 7.9870401e-3 * t ** 2 - 46.170461e-6 * t ** 3
            + 105.56302e-9 * t ** 4 - 280.54253e-12 * t ** 5) / (1 + 16.879850e-3 * t))
    e, k, na, e0 = 1.602176634e-19, 1.380649e-23, 6.02214076e23, 8.8541878128e-12
    long_bjerrum = e ** 2 / (4 * math.pi * e0 * eps * k * (t + 273.15))
    return math.sqrt(2 * math.pi * na * rho) * long_bjerrum ** 1.5 / 3.0


def coefficient_osmotique(m, T_C):
    """Coefficient osmotique de Na2SO4 (Pitzer) à la molalité m et à T."""
    if m < 0:
        raise ValueError("Molalité négative.")
    sI = math.sqrt(0.5 * m * (_NU_M * _Z_M ** 2 + _NU_X * _Z_X ** 2))  # I = 3 m
    b_phi = BETA0 + BETA1 * math.exp(-2.0 * sI)
    return (1.0 - _Z_M * _Z_X * A_phi(T_C) * sI / (1.0 + 1.2 * sI)
            + m * (2.0 * _NU_M * _NU_X / _NU) * b_phi
            + m ** 2 * (2.0 * (_NU_M * _NU_X) ** 1.5 / _NU) * C_PHI)


def activite_eau(m, T_C):
    """Activité de l'eau d'une solution de Na2SO4 de molalité m."""
    return math.exp(-coefficient_osmotique(m, T_C) * _NU * m * M_H2O / 1000.0)


def pression_vapeur_solution(m, T_C):
    """Pression de vapeur (kPa) au-dessus d'une solution de Na2SO4 de molalité m."""
    return activite_eau(m, T_C) * pression_saturation_eau(T_C)


def temperature_ebullition(P_kPa, m, T_min=1.0, T_max=120.0):
    """Température (°C) à laquelle la solution de molalité m bout sous P (kPa).

    Résout a_w(m, T) * p_sat(T) = P. L'écart avec l'eau pure est l'élévation
    du point d'ébullition.
    """
    f = lambda T: pression_vapeur_solution(m, T) - P_kPa
    if f(T_min) > 0 or f(T_max) < 0:
        raise ValueError(f"Pression {P_kPa} kPa hors du domaine {T_min}-{T_max} °C.")
    return brentq(f, T_min, T_max, xtol=1e-10)
