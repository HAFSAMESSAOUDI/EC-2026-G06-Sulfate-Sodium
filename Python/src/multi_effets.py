"""Évaporation multi-effets à alimentation directe (même sens que la vapeur).

Remplace l'hypothèse « vapeur vive = Q / (N x 0,9) » par un calcul effet par
effet, avec des pressions étagées P1 > P2 > ... > PN :

* effet 1 : chauffé par de la vapeur vive (puissance Q1, inconnue) ;
* effet i >= 2 : chauffé par la condensation de la vapeur de l'effet i-1, soit
  Q_i = V_(i-1) x lambda(T_sat(P_(i-1))) (condensat saturé, pas de pertes) ;
* l'alimentation de l'effet i est la boue (liqueur + cristaux) de l'effet i-1,
  à la température de cet effet ;
* chaque effet est résolu par ``flash`` (équilibre liquide-vapeur de Pitzer,
  solubilité, bilans) ;
* Q1 est calée pour que l'évaporation totale égale celle du scénario 1, de sorte
  que le produit est le même et que seule l'énergie change.

Hypothèses (non sourcées) : Cp de la boue pris égal à celui de l'alimentation,
pas de perte thermique, pas d'entraînement de liquide, condensats saturés.
Les écarts de température entre vapeur de chauffe et liqueur sont calculés et
vérifiés (``dT_min``), sans modèle de surface d'échange.
"""
from scipy.optimize import brentq

from .flash import flash
from .thermo import chaleur_vaporisation_eau, temperature_ebullition

P_VAPEUR_VIVE_KPA = 101.325   # vapeur vive saturée à 1 atm (100 °C) : hypothèse
P_DERNIER_EFFET_KPA = 20.0    # pression du dernier effet : hypothèse (condenseur)


def temperature_saturation_eau(P_kPa):
    """Température de saturation de l'eau pure (°C) à P_kPa."""
    return temperature_ebullition(P_kPa, 0.0)


def pressions_etagees(n_effets, P1_kPa, Pn_kPa=P_DERNIER_EFFET_KPA):
    """Pressions en progression géométrique de P1 à Pn."""
    if n_effets == 1:
        return [P1_kPa]
    if P1_kPa <= Pn_kPa:
        raise ValueError(f"Multi-effets : la pression du premier effet doit dépasser "
                         f"celle du dernier ({Pn_kPa:.0f} kPa).")
    r = (Pn_kPa / P1_kPa) ** (1.0 / (n_effets - 1))
    return [P1_kPa * r ** i for i in range(n_effets)]


def _calculer(Q1, pressions, F, w, T_in, cp):
    """Résout les effets en série pour une puissance de vapeur vive Q1 (kW)."""
    effets, Q_i, F_i, T_i = [], Q1, F, T_in
    for i, P in enumerate(pressions):
        w_i = F * w / F_i
        r = flash(F_i, w_i, T_i, P, cp, Q=Q_i)
        r = {**r, "effet": i + 1, "Q_chauffe": Q_i, "F_entree": F_i}
        effets.append(r)
        # effet suivant : chauffé par la condensation de la vapeur de celui-ci
        Q_i = r["vapeur"] * chaleur_vaporisation_eau(temperature_saturation_eau(P))
        F_i, T_i = F_i - r["vapeur"], r["T_C"]
    return effets


def multi_effets(n_effets=3, P1_kPa=47.0, vapeur_cible=None, F=1.0, w=0.10, T_in=25.0,
                 cp=3.956, Pn_kPa=P_DERNIER_EFFET_KPA, P_vive_kPa=P_VAPEUR_VIVE_KPA):
    """Multi-effets dont l'évaporation totale vaut ``vapeur_cible`` (kg/s)."""
    if vapeur_cible is None:
        raise ValueError("vapeur_cible (kg/s) est requise.")
    pressions = pressions_etagees(n_effets, P1_kPa, Pn_kPa)

    def ecart(Q1):
        try:
            return sum(e["vapeur"] for e in _calculer(Q1, pressions, F, w, T_in, cp)) \
                - vapeur_cible
        except ValueError:      # trop de puissance : toute l'eau d'un effet évaporée
            return 1.0

    grille = [F * (300.0 + 60.0 * k) for k in range(0, 40)]   # kW, proportionnelle à F
    for a, b in zip(grille, grille[1:]):
        if ecart(a) < 0 <= ecart(b):
            Q1 = brentq(ecart, a, b, xtol=1e-9)
            break
    else:
        raise ValueError("Aucune puissance de vapeur vive n'atteint l'évaporation visée.")

    effets = _calculer(Q1, pressions, F, w, T_in, cp)
    lam_vive = chaleur_vaporisation_eau(temperature_saturation_eau(P_vive_kPa))
    T_chauffe = [temperature_saturation_eau(P_vive_kPa)] + \
                [temperature_saturation_eau(p) for p in pressions[:-1]]
    for e, Tc in zip(effets, T_chauffe):
        e["dT_chauffe"] = Tc - e["T_C"]
    V = sum(e["vapeur"] for e in effets)
    dernier = effets[-1]
    return {
        "phase": dernier["phase"], "alimentation": F, "vapeur": V,
        "cristaux": dernier["cristaux"], "liqueur_mere": dernier["liqueur_mere"],
        "w_sel_liqueur": dernier["w_sel_liqueur"], "rendement": dernier["rendement"],
        "Q_sensible": sum(e["Q_sensible"] for e in effets),
        "Q_vaporisation": sum(e["Q_vaporisation"] for e in effets),
        "Q_cristallisation": sum(e["Q_cristallisation"] for e in effets),
        "Q_total": sum(e["Q_total"] for e in effets),
        "Q_externe": Q1,
        "vapeur_vive": Q1 / lam_vive,
        "economie_vapeur": V / (Q1 / lam_vive),
        "dT_min": min(e["dT_chauffe"] for e in effets),
        "n_effets": n_effets, "pressions_kPa": pressions, "effets": effets,
        "fermeture": F - V - dernier["cristaux"] - dernier["liqueur_mere"],
        "T_C": dernier["T_C"],
    }
