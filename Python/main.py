"""Point d'entrée : scénarios, comparaison DWSIM, optimisation et figures.

Usage (depuis la racine du dépôt) :
    python Python/main.py
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from src import optimisation as opt
from src.comparaison_dwsim import comparer, ecrire_csv
from src.equilibre import T_TRANSITION, fraction_massique_saturation
from src.scenarios import TOUS

RACINE = Path(__file__).resolve().parents[1]
RES = RACINE / "Resultats"
IMG = RACINE / "docs" / "images"


def enregistrer(fig, nom):
    for dossier in (RES, IMG):
        dossier.mkdir(exist_ok=True)
        fig.savefig(dossier / nom, dpi=150)


def ecrire_scenarios():
    cles = ["phase", "vapeur", "cristaux", "liqueur_mere", "w_sel_liqueur", "rendement",
            "Q_sensible", "Q_vaporisation", "Q_cristallisation", "Q_total", "Q_externe",
            "fermeture"]
    with open(RES / "scenarios_python.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scenario"] + cles)
        for nom, fonction in TOUS.items():
            r = fonction()
            r.setdefault("Q_externe", r["Q_total"])
            w.writerow([nom] + [f"{r[k]:.5g}" if isinstance(r[k], float) else r[k] for k in cles])
    return {nom: f() for nom, f in TOUS.items()}


def ecrire_multi_effets():
    """Comparaison de 1 à 4 effets (même produit) et détail du cas N = 3."""
    from src.multi_effets import multi_effets
    from src.scenarios import CP_ALIMENTATION, P_ENRTL_KPA, scenario_1
    cible = scenario_1()["vapeur"]
    cas = {n: multi_effets(n, P1_kPa=P_ENRTL_KPA, vapeur_cible=cible, cp=CP_ALIMENTATION)
           for n in (1, 2, 3, 4)}
    with open(RES / "multi_effets_comparaison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n_effets", "Q_vapeur_vive_kW", "vapeur_vive_kg_s", "economie_vapeur",
                    "evaporation_kg_s", "cristaux_kg_s", "T_dernier_effet_C", "dT_min_K"])
        for n, r in cas.items():
            w.writerow([n, f"{r['Q_externe']:.1f}", f"{r['vapeur_vive']:.4f}",
                        f"{r['economie_vapeur']:.3f}", f"{r['vapeur']:.5f}",
                        f"{r['cristaux']:.5f}", f"{r['T_C']:.2f}", f"{r['dT_min']:.2f}"])
    with open(RES / "multi_effets_detail_N3.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["effet", "P_kPa", "T_C", "vapeur_kg_s", "Q_chauffe_kW", "cristaux_kg_s",
                    "w_sel_liqueur", "dT_chauffe_K"])
        for e in cas[3]["effets"]:
            w.writerow([e["effet"], f"{e['P_kPa']:.2f}", f"{e['T_C']:.2f}",
                        f"{e['vapeur']:.5f}", f"{e['Q_chauffe']:.1f}", f"{e['cristaux']:.5f}",
                        f"{e['w_sel_liqueur']:.4f}", f"{e['dT_chauffe']:.2f}"])
    return cas


def figure_phases(res):
    import matplotlib.pyplot as plt
    T = np.linspace(0, 100, 201)
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.plot(T, [100 * fraction_massique_saturation(t, "crc") for t in T], "k-",
            label="Saturation expérimentale (CRC)")
    ax.plot(T, [100 * fraction_massique_saturation(t, "enrtl") for t in T], "b--",
            label="Saturation calée e-NRTL (T > 32,4 °C)")
    ax.axvline(T_TRANSITION, color="gray", ls="--", lw=1)
    ax.text(T_TRANSITION + 1, 3, "32,4 °C", fontsize=8, color="gray")
    ax.text(8, 45, "mirabilite", fontsize=9)
    ax.text(60, 45, "thénardite", fontsize=9)
    ax.plot(25, 10, "go", label="Alimentation (10 %)")
    s1 = res["1_evaporation_47kPa_thenardite"]
    ax.plot(s1["T_C"], 100 * s1["w_sel_liqueur"], "rs",
            label=f"Scénario 1 : liqueur mère, {s1['T_C']:.1f} °C")
    ax.plot(5, 100 * res["2_refroidissement_5C_mirabilite"]["w_sel_liqueur"], "b^",
            label="Scénario 2 : liqueur mère à 5 °C")
    ax.set_xlabel("Température (°C)")
    ax.set_ylabel("Teneur en Na$_2$SO$_4$ (% massique)")
    ax.set_ylim(0, 55)
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    enregistrer(fig, "fig_diagramme_phases.png")


def figure_optimisation():
    import matplotlib.pyplot as plt
    P, E = opt.courbe_pression()
    r, Er = opt.courbe_rendement()
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
    axes[0].plot(P, E / 1000, "b-")
    axes[0].set_xlabel("Pression de l'évaporateur (kPa)")
    axes[0].set_ylabel("Énergie (MJ / kg de cristaux)")
    axes[0].set_title("Rendement fixé à 55 %", fontsize=10)
    axes[1].plot(100 * r, Er / 1000, "r-")
    axes[1].set_xlabel("Rendement cristallin (%)")
    axes[1].set_title("Pression fixée à 47 kPa", fontsize=10)
    for a in axes:
        a.grid(alpha=0.3)
    fig.tight_layout()
    enregistrer(fig, "fig_optimisation.png")


def figure_comparaison(lignes):
    import matplotlib.pyplot as plt
    choix = [l for l in lignes if l[0] in ("Debit de vapeur", "Temperature de sortie")]
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.4))
    for a, (nom, unite, d, p, e) in zip(axes, choix):
        a.bar(["DWSIM e-NRTL", "Python"], [d, p], color=["tab:blue", "tab:orange"])
        a.set_title(f"{nom} ({unite})", fontsize=9)
        a.set_ylim(0, max(d, p) * 1.15)
        a.text(0.5, max(d, p) * 1.05, f"écart {e:+.2f} %", ha="center", fontsize=9)
    fig.tight_layout()
    enregistrer(fig, "fig_comparaison_dwsim_python.png")


def main():
    RES.mkdir(exist_ok=True)
    from src import comparaison_enrtl as ce
    ce.ecrire_enrtl()          # CSV e-NRTL (capture) : nécessaire à la comparaison
    res = ecrire_scenarios()
    ecrire_multi_effets()
    lignes = comparer()
    ecrire_csv(lignes)
    ce.figure(*ce.comparer())
    P, E = opt.courbe_pression()
    r, Er = opt.courbe_rendement()
    P_opt, T_opt, E_opt = opt.optimiser_pression()
    with open(RES / "optimisation_pression.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["P_kPa", "energie_MJ_par_kg_cristaux"])
        w.writerows([[f"{p:.1f}", f"{e/1000:.4f}"] for p, e in zip(P, E)])
    with open(RES / "optimisation_rendement.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rendement", "energie_MJ_par_kg_cristaux"])
        w.writerows([[f"{x:.3f}", f"{e/1000:.4f}"] for x, e in zip(r, Er)])
    with open(RES / "optimisation_resume.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cas", "P_optimale_kPa", "T_C", "energie_MJ_par_kg_cristaux"])
        w.writerow(["rendement 55 %, P entre 6 et 90 kPa", f"{P_opt:.2f}", f"{T_opt:.1f}",
                    f"{E_opt/1000:.4f}"])
    figure_phases(res)
    figure_optimisation()
    figure_comparaison(lignes)
    for nom, r_ in res.items():
        print(f"{nom}: vapeur={r_['vapeur']:.4f} cristaux={r_['cristaux']:.4f} "
              f"Q_externe={r_.get('Q_externe', r_['Q_total']):.1f} kW")
    for l in lignes:
        print(f"{l[0]:34s} e-NRTL={l[2]:10.5g}  Python={l[3]:10.5g}  écart={l[4]:.3g} %")
    print(f"Optimum : P = {P_opt:.1f} kPa (T = {T_opt:.1f} °C), {E_opt/1000:.2f} MJ/kg de cristaux")


if __name__ == "__main__":
    main()
