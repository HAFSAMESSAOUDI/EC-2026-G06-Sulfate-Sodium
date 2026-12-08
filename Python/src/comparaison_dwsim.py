"""Comparaison DWSIM e-NRTL / Python pour le scénario 1 (47 kPa, Q = 2060 kW).

Lit Resultats/dwsim_enrtl_scenario1.csv (capture e-NRTL, voir comparaison_enrtl.py)
et écrit Resultats/comparaison_dwsim_python.csv. Le cas NRTL du fichier .dwxmz,
non physique, n'est plus la référence.
"""
import csv
from pathlib import Path

from .scenarios import scenario_1

RACINE = Path(__file__).resolve().parents[2]


def lire_dwsim():
    with open(RACINE / "Resultats" / "dwsim_enrtl_scenario1.csv", encoding="utf-8") as f:
        return {l["courant"]: {k: (v if k in ("courant", "source") else float(v)) for k, v in l.items()}
                for l in csv.DictReader(f)}


def comparer():
    """Retourne la liste (grandeur, unité, DWSIM e-NRTL, Python, écart relatif en %)."""
    dw = lire_dwsim()
    s1, vap, liq = dw["S1"], dw["Vapeur"], dw["Liquide_cristaux"]
    with open(RACINE / "Resultats" / "dwsim_enrtl_scenario1_energie.csv", encoding="utf-8") as f:
        q_dwsim = next(float(l["valeur"]) for l in csv.DictReader(f) if l["grandeur"].startswith("Q_"))
    py = scenario_1()
    lignes = [
        ("Temperature de sortie", "°C", s1["T_C"], py["T_C"]),
        ("Debit de vapeur", "kg/s", vap["debit_kg_s"], py["vapeur"]),
        ("Debit de cristaux", "kg/s", s1["debit_solide_kg_s"], py["cristaux"]),
        ("Debit de liqueur mere", "kg/s", s1["debit_liquide_kg_s"], py["liqueur_mere"]),
        ("Teneur en sel de la liqueur", "fraction massique", s1["w_sel_dans_liquide"],
         py["w_sel_liqueur"]),
        ("Sel entraine dans la vapeur", "kg/s", vap["w_sel_total"] * vap["debit_kg_s"], 0.0),
        ("Puissance du chauffeur (donnee imposee)", "kW", q_dwsim, py["Q_total"]),
    ]
    sortie = []
    for nom, unite, d, p in lignes:
        # une donnée imposée à Python n'est pas un résultat : aucun écart n'est calculé
        if "donnee imposee" in nom or abs(d) <= 1e-12:
            ecart = float("nan")
        else:
            ecart = (p - d) / d * 100
        sortie.append((nom, unite, d, p, ecart))
    return sortie


def ecrire_csv(lignes):
    with open(RACINE / "Resultats" / "comparaison_dwsim_python.csv", "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["grandeur", "unite", "DWSIM_eNRTL", "Python", "ecart_relatif_pct"])
        for nom, unite, d, p, e in lignes:
            w.writerow([nom, unite, f"{d:.5g}", f"{p:.5g}", "donnee" if "donnee imposee" in nom else f"{e:.3g}"])
