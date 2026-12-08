"""Tests : fermeture des bilans, valeurs limites, cohérence avec DWSIM."""
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.bilans import bilan_matiere, evaporation_pour_rendement
from src.equilibre import T_TRANSITION, phase_stable, solubilite
from src.scenarios import scenario_1, scenario_2
from src.solveur import resoudre
from src.thermo import chaleur_vaporisation_eau, molaire_vers_massique

DWSIM = Path(__file__).resolve().parents[2] / "Resultats" / "dwsim_enrtl_scenario1.csv"
from src.flash import flash, temperature_saturation
from src.thermo import (A_phi, activite_eau, pression_saturation_eau, temperature_ebullition,
                        molalite_depuis_solubilite)
from src.equilibre import source


@pytest.mark.parametrize("T", [5.0, 20.0, 40.0, 80.0, 100.0])
def test_fermeture_matiere(T):
    b = bilan_matiere(1.0, 0.20, T, 0.3)
    assert abs(b["fermeture"]) < 1e-12


@pytest.mark.parametrize("T,V", [(5.0, 0.0), (20.0, 0.1), (80.0, 0.8), (60.0, 0.85)])
def test_liqueur_saturee(T, V):
    """Quand des cristaux existent, la liqueur mère est exactement saturée."""
    b = bilan_matiere(1.0, 0.10, T, V)
    if b["cristaux"] > 0:
        w = b["w_sel_liqueur"]
        s = w / (1.0 - w)  # g de sel par g d'eau dans la liqueur (sans eau de cristallisation)
        assert s * 100.0 == pytest.approx(solubilite(T), rel=1e-9)


def test_bilan_sel_thenardite():
    b = bilan_matiere(1.0, 0.10, 80.0, 0.85)
    sel_liqueur = b["w_sel_liqueur"] * b["liqueur_mere"]
    assert b["cristaux"] + sel_liqueur == pytest.approx(0.10, abs=1e-12)


def test_pas_de_cristaux_sous_saturation():
    assert bilan_matiere(1.0, 0.10, 80.0, 0.0)["cristaux"] == 0.0


def test_rendement_demande_respecte():
    V = evaporation_pour_rendement(1.0, 0.10, 80.0, 0.8)
    assert bilan_matiere(1.0, 0.10, 80.0, V)["rendement"] == pytest.approx(0.8, abs=1e-9)
    V = evaporation_pour_rendement(1.0, 0.10, 5.0, 0.3)
    assert bilan_matiere(1.0, 0.10, 5.0, V)["rendement"] == pytest.approx(0.3, abs=1e-9)


def test_rendement_nul_donne_debut_cristallisation():
    V = evaporation_pour_rendement(1.0, 0.10, 80.0, 0.0)
    assert bilan_matiere(1.0, 0.10, 80.0, V + 1e-6)["cristaux"] > 0
    assert bilan_matiere(1.0, 0.10, 80.0, V - 1e-6)["cristaux"] == 0


def test_evaporation_excessive():
    with pytest.raises(ValueError):
        bilan_matiere(1.0, 0.10, 80.0, 0.95)


def test_solubilite_continue_a_la_transition():
    assert solubilite(T_TRANSITION - 1e-9) == pytest.approx(solubilite(T_TRANSITION + 1e-9), rel=1e-6)
    assert phase_stable(20.0) == "mirabilite" and phase_stable(60.0) == "thenardite"


def test_hors_domaine():
    with pytest.raises(ValueError):
        solubilite(150.0)


def test_unites_fraction_massique():
    w_eau, w_sel = molaire_vers_massique(0.9, 0.1)
    assert w_eau + w_sel == pytest.approx(1.0)
    assert w_sel == pytest.approx(0.467, abs=1e-3)


def test_chaleur_vaporisation_100C():
    assert chaleur_vaporisation_eau(100.0) == pytest.approx(2257.0, rel=0.01)


def test_solveur_un_seul_parametre():
    with pytest.raises(ValueError):
        resoudre(1.0, 0.1, 25, 80, 3.9)


def test_refroidissement_mirabilite():
    r = scenario_2()
    assert r["phase"] == "mirabilite" and r["cristaux"] > 0 and r["Q_total"] < 0


def test_pression_saturation_eau():
    assert pression_saturation_eau(100.0) == pytest.approx(101.325, rel=2e-3)
    assert pression_saturation_eau(25.0) == pytest.approx(3.170, rel=3e-3)


def test_A_phi_25C():
    assert A_phi(25.0) == pytest.approx(0.392, abs=2e-3)


def test_activite_eau_na2so4_saturee_25C():
    """Humidité relative au-dessus de la solution saturée en mirabilite, 25 °C : ~93 %."""
    a = activite_eau(molalite_depuis_solubilite(28.0), 25.0)
    assert a == pytest.approx(0.93, abs=0.015)


def test_elevation_point_ebullition_positive():
    T0 = temperature_ebullition(47.0, 1e-9)
    T1 = temperature_ebullition(47.0, 2.9)
    assert 1.5 < T1 - T0 < 3.5


def test_flash_ferme_les_bilans():
    r = flash(1.0, 0.10, 25.0, 47.0, 3.956, Q=2060.0)
    assert abs(r["fermeture"]) < 1e-12
    assert r["Q_total"] == pytest.approx(2060.0, abs=1e-6)
    assert r["cristaux"] > 0 and r["phase"] == "thenardite"


def test_flash_T_fixee_par_P_en_presence_de_cristaux():
    t1 = flash(1.0, 0.10, 25.0, 47.0, 3.956, Q=2060.0)["T_C"]
    t2 = flash(1.0, 0.10, 25.0, 47.0, 3.956, Q=2100.0)["T_C"]
    assert t1 == pytest.approx(t2, abs=1e-8) == pytest.approx(temperature_saturation(47.0), abs=1e-8)


def test_flash_sous_refroidi():
    r = flash(1.0, 0.10, 25.0, 47.0, 3.956, Q=100.0)
    assert r["vapeur"] == 0.0 and r["T_C"] == pytest.approx(25.0 + 100.0 / 3.956)


def test_flash_vapeur_imposee_donne_Q_coherent():
    r = flash(1.0, 0.10, 25.0, 47.0, 3.956, Q=2060.0)
    r2 = flash(1.0, 0.10, 25.0, 47.0, 3.956, vapeur=r["vapeur"])
    assert r2["Q_total"] == pytest.approx(2060.0, rel=1e-9)


@pytest.mark.skipif(not DWSIM.exists(), reason="CSV DWSIM e-NRTL absent (lancer main.py)")
def test_convergence_avec_dwsim_enrtl():
    """Mêmes entrées que DWSIM e-NRTL (P, Q) : T, vapeur, cristaux, liqueur concordent."""
    with open(DWSIM, encoding="utf-8") as f:
        dw = {l["courant"]: l for l in csv.DictReader(f)}
    s1 = dw["S1"]
    with source("enrtl"):
        py = scenario_1()
    assert py["T_C"] == pytest.approx(float(s1["T_C"]), abs=0.3)
    assert py["vapeur"] == pytest.approx(float(dw["Vapeur"]["debit_kg_s"]), rel=0.01)
    assert py["cristaux"] == pytest.approx(float(s1["debit_solide_kg_s"]), rel=0.03)
    assert py["w_sel_liqueur"] == pytest.approx(float(s1["w_sel_dans_liquide"]), abs=0.002)
    assert py["liqueur_mere"] == pytest.approx(float(s1["debit_liquide_kg_s"]), rel=0.03)


def test_source_crc_plus_soluble_que_enrtl():
    with source("crc"):
        a = solubilite(80.0)
    with source("enrtl"):
        b = solubilite(80.0)
    assert a > b


def test_flash_puissance_excessive_message_clair():
    with pytest.raises(ValueError, match="Puissance trop élevée"):
        flash(1.0, 0.10, 25.0, 47.0, 3.956, Q=1e5)


# --- Chaleur de cristallisation et multi-effets -------------------------------

def test_chaleur_cristallisation_mirabilite_incluse():
    """Scénario 2 : la puissance de refroidissement inclut la chaleur libérée."""
    from src.bilans import DH_CRISTALLISATION
    r = scenario_2()
    assert r["Q_cristallisation"] == pytest.approx(r["cristaux"] * DH_CRISTALLISATION["mirabilite"])
    assert r["Q_cristallisation"] < 0
    assert r["Q_total"] == pytest.approx(r["Q_sensible"] + r["Q_cristallisation"])
    assert r["Q_total"] < r["Q_sensible"]          # il faut refroidir davantage


def test_thenardite_sans_terme_de_cristallisation():
    r = scenario_1()
    assert r["Q_cristallisation"] == 0.0
    assert r["Q_total"] == pytest.approx(2060.0, rel=1e-6)


def test_dH_explicite_prioritaire():
    r = resoudre(1.0, 0.10, 25.0, 5.0, 3.956, evaporation=0.0, dH_cristallisation=0.0)
    assert r["Q_cristallisation"] == 0.0


def test_multi_effets_bilans_et_economie():
    from src.scenarios import scenario_3
    s1 = scenario_1()
    r3 = scenario_3(3)
    assert abs(r3["fermeture"]) < 1e-9
    assert r3["vapeur"] == pytest.approx(s1["vapeur"], rel=1e-6)   # même produit
    assert r3["Q_externe"] < s1["Q_total"]                          # moins d'énergie
    assert 1.5 < r3["economie_vapeur"] < 3.0                        # < N effets
    assert r3["dT_min"] > 3.0                                       # transfert possible
    assert r3["T_C"] > 32.4                                         # thénardite partout


def test_multi_effets_economie_croissante_avec_n():
    from src.scenarios import scenario_3
    eco = [scenario_3(n)["economie_vapeur"] for n in (1, 2, 3)]
    assert eco[0] < eco[1] < eco[2]


def test_multi_effets_cible_obligatoire():
    from src.multi_effets import multi_effets
    with pytest.raises(ValueError):
        multi_effets(3)


# ------------------------------------------- données e-NRTL et comparaison
ENRTL_CSV = Path(__file__).resolve().parents[2] / "Resultats" / "dwsim_enrtl_scenario1.csv"


@pytest.mark.skipif(not ENRTL_CSV.exists(), reason="CSV e-NRTL absent (lancer main.py)")
def test_enrtl_fraction_totale_de_sel_par_courant():
    """w_sel_total = (sel dissous + sel solide) / débit, pour chaque courant."""
    with ENRTL_CSV.open(encoding="utf-8") as f:
        c = {l["courant"]: {k: (v if k in ("courant", "source") else float(v))
                            for k, v in l.items()} for l in csv.DictReader(f)}
    for d in c.values():
        sel = d["debit_liquide_kg_s"] * d["w_sel_dans_liquide"] + d["debit_solide_kg_s"]
        assert d["w_sel_total"] * d["debit_kg_s"] == pytest.approx(sel, abs=1e-5)
    # la valeur 0,2867 de la capture est la fraction de solide, pas la teneur totale
    liq = c["Liquide_cristaux"]
    assert liq["w_sel_total"] == pytest.approx(0.4937, abs=5e-4)
    assert liq["debit_solide_kg_s"] / liq["debit_kg_s"] == pytest.approx(0.2867, abs=5e-4)
    # bilan de sel du flash : tout le sel de S1 est dans Liquide_cristaux
    assert liq["w_sel_total"] * liq["debit_kg_s"] == pytest.approx(0.1, abs=1e-4)


@pytest.mark.skipif(not ENRTL_CSV.exists(), reason="CSV e-NRTL absent (lancer main.py)")
def test_puissance_imposee_n_est_pas_comparee():
    """La puissance de 2060 kW est une donnée : aucun écart ne doit être affiché."""
    from src.comparaison_dwsim import comparer
    lignes = {l[0]: l for l in comparer()}
    nom = next(n for n in lignes if n.startswith("Puissance"))
    assert "donnee imposee" in nom
    assert lignes[nom][4] != lignes[nom][4]          # nan : pas d'écart
    assert lignes["Debit de vapeur"][4] == lignes["Debit de vapeur"][4]   # un vrai résultat a un écart
