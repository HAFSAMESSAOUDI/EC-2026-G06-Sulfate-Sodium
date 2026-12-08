"""Solveur : combine bilan de matière et bilan d'énergie pour un cas donné."""
from .bilans import bilan_energie, bilan_matiere, evaporation_pour_rendement


def resoudre(F, w_sel, T_in, T_C, cp, rendement=None, evaporation=None,
             dH_cristallisation=None):
    """Résout un cas. Fournir `rendement` OU `evaporation` (kg/s)."""
    if (rendement is None) == (evaporation is None):
        raise ValueError("Fournir exactement un des deux : rendement ou evaporation.")
    if evaporation is None:
        evaporation = evaporation_pour_rendement(F, w_sel, T_C, rendement)
    matiere = bilan_matiere(F, w_sel, T_C, evaporation)
    energie = bilan_energie(F, cp, T_in, T_C, evaporation, dH_cristallisation,
                            matiere["cristaux"])
    q = energie["Q_total"]
    cristaux = matiere["cristaux"]
    return {**matiere, **energie,
            "energie_specifique_kJ_par_kg_cristaux": (q / cristaux if cristaux > 0 else float("nan"))}
