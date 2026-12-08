"""Équilibres solide-liquide du système Na2SO4-H2O.

Deux sources de solubilité sont disponibles :

* ``"crc"``   : CRC Handbook of Chemistry and Physics, 97e éd., tableau « Aqueous
  Solubility of Inorganic Compounds at Various Temperatures » (% massique,
  converti en g / 100 g d'eau : s = 100 w / (100 - w)). Points 0 et 10 °C et
  point de transition à vérifier.
* ``"enrtl"`` (défaut) : même courbe, multipliée par un facteur constant pour
  reproduire la liqueur mère du cas DWSIM Electrolyte NRTL
  (29,02 % massique à 82,239 °C, soit 40,89 g / 100 g d'eau). C'est un calage
  sur un seul point : le facteur croît linéairement de 1 (32,4 °C) à sa valeur
  de calage (82,239 °C), puis reste constant.

Le modèle e-NRTL de DWSIM sous-estime la solubilité de la thénardite d'environ
4,5 % par rapport à l'expérience : c'est l'écart que mesure ce facteur.
"""
import csv
from contextlib import contextmanager
from pathlib import Path

import numpy as np

T_TRANSITION = 32.4  # °C : mirabilite <-> thénardite
DATA = Path(__file__).resolve().parents[1] / "data" / "solubilite_na2so4.csv"

# Point de calage : Master Property Table e-NRTL (w Na+ + w SO4 2- de la liqueur)
T_CALAGE = 82.239                          # °C
W_LIQUEUR_ENRTL = 0.0939448 + 0.196267     # fraction massique de sel
S_ENRTL_CALAGE = 100.0 * W_LIQUEUR_ENRTL / (1.0 - W_LIQUEUR_ENRTL)  # g / 100 g d'eau

_source = "enrtl"


def source_courante():
    return _source


def definir_source(nom):
    """Choisit la source de solubilité : 'crc' ou 'enrtl'."""
    global _source
    if nom not in ("crc", "enrtl"):
        raise ValueError("source : 'crc' ou 'enrtl'")
    _source = nom


@contextmanager
def source(nom):
    """Change temporairement la source : ``with source('crc'): ...``."""
    ancienne = _source
    definir_source(nom)
    try:
        yield
    finally:
        definir_source(ancienne)


def _charger():
    with open(DATA, encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    T = np.array([float(l["T_C"]) for l in lignes])
    s = np.array([float(l["solubilite_g_100g_eau"]) for l in lignes])
    return T, s


def phase_stable(T_C):
    """Phase solide stable à la saturation : 'mirabilite' ou 'thenardite'."""
    return "mirabilite" if T_C < T_TRANSITION else "thenardite"


def _solubilite_crc(T_C):
    T, s = _charger()
    if T_C < T.min() or T_C > T.max():
        raise ValueError(f"Température hors du domaine {T.min():.0f}-{T.max():.0f} °C.")
    masque = T <= T_TRANSITION if T_C < T_TRANSITION else T >= T_TRANSITION
    return float(np.interp(T_C, T[masque], s[masque]))


def facteur_enrtl():
    """Rapport solubilité e-NRTL / solubilité expérimentale à 82,239 °C."""
    return S_ENRTL_CALAGE / _solubilite_crc(T_CALAGE)


def solubilite(T_C, source=None):
    """Solubilité (g de Na2SO4 anhydre pour 100 g d'eau) de la phase stable.

    Le facteur e-NRTL ne concerne que la thénardite (T >= 32,4 °C). Il passe
    linéairement de 1 à 32,4 °C (point invariant, valeur expérimentale) à sa
    valeur de calage à 82,239 °C, puis reste constant : la courbe est continue.
    """
    source = _source if source is None else source
    s = _solubilite_crc(T_C)
    if source == "enrtl" and T_C >= T_TRANSITION:
        a = min(1.0, (T_C - T_TRANSITION) / (T_CALAGE - T_TRANSITION))
        s *= 1.0 + a * (facteur_enrtl() - 1.0)
    return s


def fraction_massique_saturation(T_C, source=None):
    """Teneur en sel de la solution saturée (fraction massique)."""
    s = solubilite(T_C, source)
    return s / (100.0 + s)
