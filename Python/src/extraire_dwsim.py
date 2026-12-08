"""Extrait les résultats d'un flowsheet DWSIM (.dwxmz) vers des fichiers CSV.

Un fichier .dwxmz est une archive zip contenant un XML. Le script lit ce XML,
sans ouvrir DWSIM, et écrit deux CSV dans Resultats/ :
  - dwsim_scenario1.csv          : un courant matière par ligne
  - dwsim_scenario1_energie.csv  : bilan d'énergie du chauffeur

Usage (depuis la racine du dépôt) :
    python Python/src/extraire_dwsim.py DWSIM/flowsheet_na2so4.dwxmz
"""
import csv
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "Resultats"


def lire_xml(chemin):
    with zipfile.ZipFile(chemin) as z:
        nom = next(n for n in z.namelist() if n.endswith(".xml"))
        return ET.fromstring(z.read(nom))


def _texte(el, balise):
    sous = el.find(balise)
    return sous.text if sous is not None else None


def extraire(chemin):
    racine = lire_xml(chemin)
    etiquettes = {
        g.find("Name").text: _texte(g, "Tag") for g in racine.find("GraphicObjects")
    }
    infos = {
        "version_dwsim": _texte(racine.find("GeneralInfo"), "BuildVersion"),
        "modele_thermo": _texte(racine.find("PropertyPackages/PropertyPackage"), "ComponentName"),
        "composes": [c.find("Name").text for c in racine.find("Compounds")],
    }
    courants, chauffeur = [], {}
    for obj in racine.find("SimulationObjects"):
        nom = etiquettes.get(_texte(obj, "ComponentName"))
        type_obj = _texte(obj, "Type") or ""
        if "Heater" in type_obj:
            chauffeur = {
                "nom": nom,
                "T_sortie_K": float(_texte(obj, "OutletTemperature")),
                "chute_pression_Pa": float(_texte(obj, "DeltaP")),
                "Q_kW": float(_texte(obj, "DeltaQ")),
            }
        if "MaterialStream" not in type_obj:
            continue
        phases = {_texte(p, "ComponentName"): p for p in obj.findall("Phases/Phase")}
        melange = phases["Mixture"]
        props = next(p for p in melange.findall("Properties") if p.find("temperature") is not None)
        val = lambda k: float(props.find(k).text)
        comp = {
            c.find("Name").text: c for c in melange.find("Compounds").findall("Compound")
        }
        flux = lambda ph: sum(float(c.find("MassFlow").text)
                              for c in phases[ph].find("Compounds").findall("Compound")
                              if c.find("MassFlow") is not None) if ph in phases else 0.0
        courants.append({
            "courant": nom,
            "T_K": val("temperature"),
            "T_C": val("temperature") - 273.15,
            "P_Pa": val("pressure"),
            "debit_massique_kg_s": val("massflow"),
            "w_H2O": float(comp["Water"].find("MassFraction").text),
            "w_Na2SO4": float(comp["Sodium Sulfate"].find("MassFraction").text),
            "x_H2O": float(comp["Water"].find("MoleFraction").text),
            "x_Na2SO4": float(comp["Sodium Sulfate"].find("MoleFraction").text),
            "debit_vapeur_kg_s": flux("Vapor"),
            "debit_solide_kg_s": flux("Solid"),
            "Cp_kJ_kgK": val("heatCapacityCp"),
            "H_kJ_kg": val("enthalpy"),
            "masse_volumique_kg_m3": val("density"),
        })
    return infos, courants, chauffeur


def ecrire(courants, chauffeur, f_alim, f_sortie):
    SORTIE.mkdir(exist_ok=True)
    with open(SORTIE / "dwsim_scenario1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(courants[0]))
        w.writeheader()
        w.writerows(courants)
    dH = f_sortie["H_kJ_kg"] * f_sortie["debit_massique_kg_s"] - f_alim["H_kJ_kg"] * f_alim["debit_massique_kg_s"]
    ecart = abs(dH - chauffeur["Q_kW"]) / chauffeur["Q_kW"] * 100
    with open(SORTIE / "dwsim_scenario1_energie.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["grandeur", "valeur", "unite"])
        w.writerow(["Q_chauffage_DWSIM", f"{chauffeur['Q_kW']:.4f}", "kW"])
        w.writerow(["Delta_H_courants (S1 - alimentation)", f"{dH:.4f}", "kW"])
        w.writerow(["ecart_relatif_fermeture", f"{ecart:.4f}", "%"])
        w.writerow(["T_sortie_chauffeur", f"{chauffeur['T_sortie_K'] - 273.15:.2f}", "C"])
        w.writerow(["chute_pression_chauffeur", f"{chauffeur['chute_pression_Pa']:.0f}", "Pa"])


if __name__ == "__main__":
    chemin = sys.argv[1] if len(sys.argv) > 1 else RACINE / "DWSIM" / "flowsheet_na2so4.dwxmz"
    infos, courants, chauffeur = extraire(chemin)
    par_nom = {c["courant"]: c for c in courants}
    ecrire(courants, chauffeur, par_nom["F_alimentation"], par_nom["S1"])
    print("DWSIM", infos["version_dwsim"], "|", infos["modele_thermo"], "|", infos["composes"])
    for c in courants:
        print(f"{c['courant']:18s} T={c['T_C']:6.2f} C  P={c['P_Pa']/1e3:7.2f} kPa  "
              f"m={c['debit_massique_kg_s']:.4f} kg/s  w_Na2SO4={c['w_Na2SO4']:.4f}  "
              f"vap={c['debit_vapeur_kg_s']:.4f}  solide={c['debit_solide_kg_s']:.4f}")
    print("Q chauffage =", round(chauffeur["Q_kW"], 3), "kW")
