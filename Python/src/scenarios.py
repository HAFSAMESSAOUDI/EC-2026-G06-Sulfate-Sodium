"""Scénarios d'étude (alimentation 1 kg/s, 10 % massique de Na2SO4, 25 °C)."""
from .flash import flash
from .multi_effets import multi_effets
from .solveur import resoudre

CP_ALIMENTATION = 3.956  # kJ/(kg.K), valeur DWSIM à 25 °C pour 10 % massique

# Conditions du cas DWSIM Electrolyte NRTL (Master Property Table)
P_ENRTL_KPA = 47.0
Q_ENRTL_KW = 2060.0


def scenario_1():
    """Évaporation sous vide à 47 kPa, Q = 2060 kW : T, vapeur et cristaux sont calculés
    (mêmes données d'entrée que DWSIM e-NRTL, thénardite)."""
    return flash(1.0, 0.10, 25.0, P_ENRTL_KPA, CP_ALIMENTATION, Q=Q_ENRTL_KW)


def scenario_2():
    """Refroidissement à 5 °C, mirabilite, sans évaporation.

    La puissance inclut la chaleur de cristallisation de la mirabilite
    (valeur de substitution, voir ``bilans.DH_CRISTALLISATION``)."""
    return resoudre(1.0, 0.10, 25.0, 5.0, CP_ALIMENTATION, evaporation=0.0)


def scenario_3(n_effets=3):
    """Évaporation multi-effets (pressions étagées de 47 à 20 kPa).

    Même produit que le scénario 1 (même évaporation totale) ; la puissance de
    vapeur vive est calculée effet par effet (voir ``multi_effets``).
    """
    vapeur = scenario_1()["vapeur"]
    return multi_effets(n_effets, P1_kPa=P_ENRTL_KPA, vapeur_cible=vapeur,
                        cp=CP_ALIMENTATION)


TOUS = {"1_evaporation_47kPa_thenardite": scenario_1,
        "2_refroidissement_5C_mirabilite": scenario_2,
        "3_multi_effets_N3": scenario_3}
