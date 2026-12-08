"""Bilans de matière et d'énergie de l'évaporateur-cristalliseur.

Débits en kg/s, températures en °C, énergies en kW.
Cristaux : thénardite (Na2SO4 anhydre) au-dessus de 32,4 °C,
mirabilite (Na2SO4.10H2O) en dessous.
"""
from .equilibre import phase_stable, solubilite
from .thermo import (M_H2O, M_MIRABILITE, M_NA2SO4, chaleur_sensible,
                     chaleur_vaporisation_eau)

# Chaleur de cristallisation (kJ par kg de cristaux ; négative = chaleur libérée).
# Mirabilite : VALEUR DE SUBSTITUTION. On prend la chaleur de fusion du décahydrate
# à 32,4 °C, environ 251-254 kJ/kg (brevet CA 1104334 : 108 BTU/lb ; Ahmed et al.,
# Arab J. Nucl. Sci. Appl., art. 440359 : 254 J/g). Ce n'est pas la chaleur de
# cristallisation à partir de la solution à 5 °C, qui dépend de T et de la
# concentration : à remplacer par la valeur de Marliacy et al., Thermochim. Acta
# 344 (2000) 85-94 dès que l'article est consulté.
# Thénardite : terme nul, hypothèse (chaleur de dissolution de l'anhydre faible,
# de l'ordre du kW ici ; non sourcé).
DH_CRISTALLISATION = {"thenardite": 0.0, "mirabilite": -250.0}

# Fraction massique de sel dans les cristaux et eau cristallisée par kg de sel
W_SEL_CRISTAL = {"thenardite": 1.0, "mirabilite": M_NA2SO4 / M_MIRABILITE}
EAU_PAR_SEL = {"thenardite": 0.0, "mirabilite": 10 * M_H2O / M_NA2SO4}


def bilan_matiere(F, w_sel, T_C, evaporation):
    """Bilan de matière à saturation à la température T_C.

    Retourne un dictionnaire : vapeur, cristaux (masse de cristaux, hydratés
    le cas échéant), liqueur_mere, w_sel_liqueur, rendement (part du sel
    cristallisée), phase et fermeture (écart de bilan, doit être ~0).
    """
    phase = phase_stable(T_C)
    s = solubilite(T_C) / 100.0
    r = EAU_PAR_SEL[phase]
    sel, eau = F * w_sel, F * (1.0 - w_sel) - evaporation
    if eau <= 0:
        raise ValueError("Évaporation supérieure ou égale à l'eau disponible.")
    sel_cristallise = max(0.0, (sel - s * eau) / (1.0 - s * r))
    cristaux = sel_cristallise / W_SEL_CRISTAL[phase]
    liqueur = F - evaporation - cristaux
    sel_liq = sel - sel_cristallise
    return {
        "phase": phase, "alimentation": F, "vapeur": evaporation,
        "cristaux": cristaux, "liqueur_mere": liqueur,
        "w_sel_liqueur": sel_liq / liqueur,
        "rendement": sel_cristallise / sel,
        "fermeture": F - evaporation - cristaux - liqueur,
    }


def evaporation_pour_rendement(F, w_sel, T_C, rendement):
    """Eau à évaporer (kg/s) pour cristalliser la fraction `rendement` du sel."""
    phase = phase_stable(T_C)
    s = solubilite(T_C) / 100.0
    sel = F * w_sel
    eau0 = F * (1.0 - w_sel)
    eau_liqueur = (1.0 - rendement) * sel / s
    return eau0 - EAU_PAR_SEL[phase] * rendement * sel - eau_liqueur


def bilan_energie(F, cp, T_in, T_C, evaporation, dH_cristallisation=None, cristaux=0.0):
    """Puissance thermique (kW) : chaleur sensible + vaporisation + cristallisation.

    dH_cristallisation (kJ/kg de cristaux, négatif = chaleur libérée) : si None,
    la valeur de ``DH_CRISTALLISATION`` de la phase stable à T_C est utilisée.
    """
    if dH_cristallisation is None:
        dH_cristallisation = DH_CRISTALLISATION[phase_stable(T_C)]
    q_sens = chaleur_sensible(F, cp, T_in, T_C)
    q_vap = evaporation * chaleur_vaporisation_eau(T_C)
    q_cris = cristaux * dH_cristallisation
    return {"Q_sensible": q_sens, "Q_vaporisation": q_vap,
            "Q_cristallisation": q_cris, "Q_total": q_sens + q_vap + q_cris}
