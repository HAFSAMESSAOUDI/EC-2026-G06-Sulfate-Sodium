"""Compare NRTL (fichier DWSIM sauvegardé), e-NRTL (capture d'écran) et Python.

Les valeurs e-NRTL viennent de la Master Property Table de la capture
DWSIM/captures/enrtl_flowsheet_et_master_table.png : le fichier e-NRTL n'a pas pu
être sauvegardé (modèle soumis à licence). Le modèle Python résout le flash avec les
mêmes données d'entrée (P = 47 kPa, Q = 2060 kW) : T, vapeur et cristaux sont calculés.

Usage (depuis la racine du dépôt) :
    python Python/src/comparaison_enrtl.py
"""
import csv
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "Python"))

from src.bilans import bilan_energie, bilan_matiere  # noqa: E402

SORTIE = RACINE / "Resultats"

# --- Capture e-NRTL (Master Property Table) : valeurs recopiées telles quelles
ENRTL = {
    "F_alimentation":   dict(T=298.15,  P=101325, m=1.0,      vap=0.0,      liq=1.0,      sol=0.0,       w_sel=0.1,    w_na_liq=0.0323712, w_so4_liq=0.0676288),
    "S1":               dict(T=355.389, P=47000,  m=1.0,      vap=0.797446, liq=0.144485, sol=0.0580689, w_sel=0.1,    w_na_liq=0.0939448, w_so4_liq=0.196267),
    "Vapeur":           dict(T=355.389, P=47000,  m=0.797446, vap=0.797446, liq=0.0,      sol=0.0,       w_sel=0.0,    w_na_liq=0.0,       w_so4_liq=0.0),
    "Liquide_cristaux": dict(T=355.389, P=47000,  m=0.202554, vap=1.02554e-9, liq=0.713316, sol=0.286684, w_sel=0.4937, w_na_liq=0.0939448, w_so4_liq=0.196267),
}
Q_ENRTL = 2060.0  # kW (Heat Added, Evaporateur_chauffage)


def ecrire_enrtl():
    SORTIE.mkdir(exist_ok=True)
    with open(SORTIE / "dwsim_enrtl_scenario1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["courant", "T_K", "T_C", "P_Pa", "debit_kg_s", "debit_vapeur_kg_s",
                    "debit_liquide_kg_s", "debit_solide_kg_s", "w_sel_total",
                    "w_sel_dans_liquide", "source"])
        for nom, d in ENRTL.items():
            liq = d["m"] * d["liq"] if nom not in ("S1",) else d["liq"]
            if nom == "Liquide_cristaux":
                liq = d["m"] * d["liq"]
            sol = d["sol"] if nom == "S1" else d["m"] * d["sol"]
            w_liq = d["w_na_liq"] + d["w_so4_liq"]
            # fraction massique TOTALE de sel (dissous + solide) : la capture donne pour
            # Liquide_cristaux la fraction de solide (0,2867), pas la teneur totale en sel
            w_total = (liq * w_liq + sol) / d["m"]
            w.writerow([nom, d["T"], round(d["T"] - 273.15, 3), d["P"], d["m"],
                        d["vap"], round(liq, 6), round(sol, 6), round(w_total, 6),
                        round(w_liq, 6), "capture e-NRTL"])
    with open(SORTIE / "dwsim_enrtl_scenario1_energie.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["grandeur", "valeur", "unite"])
        w.writerow(["Q_chauffage_DWSIM_eNRTL", Q_ENRTL, "kW"])
        w.writerow(["T_sortie", round(355.389 - 273.15, 3), "C"])
        w.writerow(["P_sortie", 47000, "Pa"])


def lire_nrtl():
    with open(SORTIE / "dwsim_scenario1.csv", encoding="utf-8") as f:
        c = {r["courant"]: r for r in csv.DictReader(f)}
    with open(SORTIE / "dwsim_scenario1_energie.csv", encoding="utf-8") as f:
        q = float(next(csv.DictReader(f))["valeur"])
    v, l = c["Vapeur"], c["Liquide_cristaux"]
    return dict(T_C=float(v["T_C"]), P_kPa=float(v["P_Pa"]) / 1e3,
                vapeur=float(v["debit_massique_kg_s"]), solide=float(l["debit_solide_kg_s"]),
                w_liq=float(l["w_Na2SO4"]), sel_vap=float(v["debit_massique_kg_s"]) * float(v["w_Na2SO4"]),
                Q=q)


def comparer():
    """Python (flash, T/vapeur/cristaux calculés) contre DWSIM NRTL et e-NRTL."""
    from src.equilibre import source
    from src.flash import flash
    from src.scenarios import CP_ALIMENTATION, P_ENRTL_KPA
    n = lire_nrtl()
    T_C = 355.389 - 273.15
    e = dict(T_C=T_C, P_kPa=47.0, vapeur=0.797446, solide=0.0580689,
             w_liq=0.0939448 + 0.196267, sel_vap=0.0, Q=Q_ENRTL)

    def cas(src):
        with source(src):
            r = flash(1.0, 0.1, 25.0, P_ENRTL_KPA, CP_ALIMENTATION, Q=Q_ENRTL)
        return dict(T_C=r["T_C"], P_kPa=P_ENRTL_KPA, vapeur=r["vapeur"], solide=r["cristaux"],
                    w_liq=r["w_sel_liqueur"], sel_vap=0.0, Q=r["Q_total"])
    p, p_crc = cas("enrtl"), cas("crc")
    lignes = [
        ("Température de sortie", "°C", "T_C"),
        ("Pression de sortie (donnee imposee)", "kPa", "P_kPa"),
        ("Débit de vapeur", "kg/s", "vapeur"),
        ("Débit de solide (cristaux)", "kg/s", "solide"),
        ("Fraction massique de sel dans la liqueur", "-", "w_liq"),
        ("Sel entraîné dans la vapeur", "kg/s", "sel_vap"),
        ("Puissance de chauffe (donnee imposee)", "kW", "Q"),
    ]
    with open(SORTIE / "comparaison_nrtl_enrtl_python.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["grandeur", "unite", "DWSIM_NRTL", "DWSIM_eNRTL", "Python_calage_eNRTL",
                    "Python_solubilite_CRC", "ecart_Python_calage_vs_eNRTL",
                    "ecart_Python_CRC_vs_eNRTL"])
        for nom, u, k in lignes:
            if k in ("P_kPa", "Q"):   # données imposées à Python : pas d'écart
                ec = ec2 = "donnee"
            elif k == "T_C":   # écart absolu en K
                ec, ec2 = f"{p[k] - e[k]:+.3f} K", f"{p_crc[k] - e[k]:+.3f} K"
            elif e[k] == 0:
                ec = ec2 = ""
            else:
                ec = f"{(p[k] - e[k]) / e[k] * 100:+.2f} %"
                ec2 = f"{(p_crc[k] - e[k]) / e[k] * 100:+.2f} %"
            w.writerow([nom, u, f"{n[k]:.6g}", f"{e[k]:.6g}", f"{p[k]:.6g}", f"{p_crc[k]:.6g}", ec, ec2])
    return n, e, p


def figure(n, e, p):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.6))
    noms = ["NRTL", "e-NRTL", "Python"]
    for a, (titre, cle, u) in zip(ax, [("Vapeur (kg/s)", "vapeur", ""), ("Solide (kg/s)", "solide", ""),
                                       ("Puissance (kW)", "Q", "")]):
        vals = [n[cle], e[cle], p[cle]]
        b = a.bar(noms, vals, color=["#c0504d", "#4f81bd", "#9bbb59"])
        a.set_title(titre)
        a.bar_label(b, fmt="%.3g", fontsize=8)
        a.set_ylim(0, max(vals) * 1.18)
    fig.suptitle("Na$_2$SO$_4$ : DWSIM NRTL, DWSIM e-NRTL (capture) et Python", fontsize=10)
    fig.tight_layout()
    fig.savefig(SORTIE / "fig_comparaison_nrtl_enrtl_python.png", dpi=150)
    fig.savefig(RACINE / "docs" / "images" / "fig_comparaison_nrtl_enrtl_python.png", dpi=150)


if __name__ == "__main__":
    ecrire_enrtl()
    figure(*comparer())
    print("Fichiers écrits dans Resultats/ et docs/images/")
