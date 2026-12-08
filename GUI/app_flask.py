"""Interface web Flask : évaporation-cristallisation de Na2SO4.

Lancement (depuis la racine du dépôt) :
    python GUI/app_flask.py
puis ouvrir http://127.0.0.1:5000
"""
import csv
import io
import sys
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "Python"))
from src import optimisation as opt  # noqa: E402
from src.comparaison_dwsim import comparer  # noqa: E402
from src.equilibre import T_TRANSITION, fraction_massique_saturation, source  # noqa: E402
from src.flash import flash  # noqa: E402
from src.multi_effets import multi_effets  # noqa: E402
from src.scenarios import CP_ALIMENTATION, P_ENRTL_KPA, Q_ENRTL_KW  # noqa: E402
from src.solveur import resoudre  # noqa: E402

DOSSIER = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(DOSSIER / "templates"),
            static_folder=str(DOSSIER / "static"))


def _nombre(donnees, cle, defaut, mini, maxi):
    try:
        v = float(donnees.get(cle, defaut))
    except (TypeError, ValueError):
        raise ValueError(f"« {cle} » doit être un nombre.")
    if not mini <= v <= maxi:
        raise ValueError(f"« {cle} » doit être compris entre {mini} et {maxi}.")
    return v


def calculer(d):
    """Résout un cas à partir d'un dictionnaire de paramètres (JSON ou formulaire)."""
    mode = d.get("mode", "evaporation")
    src = d.get("source", "enrtl")
    if src not in ("enrtl", "crc"):
        raise ValueError("source inconnue")
    F = _nombre(d, "F", 1.0, 0.01, 1000)
    w = _nombre(d, "w", 10.0, 0.5, 30) / 100
    T_in = _nombre(d, "T_in", 25.0, 0, 100)
    cp = _nombre(d, "cp", CP_ALIMENTATION, 2.0, 4.5)
    with source(src):
        if mode == "evaporation":
            P = _nombre(d, "P", P_ENRTL_KPA, 6, 90)
            Q = _nombre(d, "Q", Q_ENRTL_KW * F, 0, 1e6)
            r = flash(F, w, T_in, P, cp, Q=Q)
        elif mode == "multi_effets":
            P = _nombre(d, "P", P_ENRTL_KPA, 21, 90)
            Q = _nombre(d, "Q", Q_ENRTL_KW * F, 0, 1e6)
            n = int(_nombre(d, "n_effets", 3, 1, 6))
            cible = flash(F, w, T_in, P, cp, Q=Q)["vapeur"]   # évaporation d'un effet simple de Q kW
            r = multi_effets(n, P1_kPa=P, vapeur_cible=cible, F=F, w=w, T_in=T_in, cp=cp)
            r["P_kPa"] = P
        else:
            T = _nombre(d, "T_final", 5.0, 0, 30)
            r = resoudre(F, w, T_in, T, cp, evaporation=0.0)
            r["T_C"], r["P_kPa"] = T, None
        phases = [{"T": t, "w": 100 * fraction_massique_saturation(t)}
                  for t in [i * 2.0 for i in range(0, 51)]]
    return {"resultat": r, "phases": phases, "T_transition": T_TRANSITION,
            "alimentation": {"T": T_in, "w": 100 * w}}


@app.route("/")
def index():
    return render_template("index.html", defauts={
        "P": P_ENRTL_KPA, "Q": Q_ENRTL_KW, "cp": CP_ALIMENTATION})


@app.post("/api/calcul")
def api_calcul():
    try:
        return jsonify(calculer(request.get_json(force=True)))
    except ValueError as e:
        return jsonify({"erreur": str(e)}), 400


@app.get("/api/optimisation")
def api_optimisation():
    try:
        rend = _nombre(request.args, "rendement", 0.55, 0.05, 0.95)
    except ValueError as e:
        return jsonify({"erreur": str(e)}), 400
    P, E = opt.courbe_pression(rend)
    P_opt, T_opt, E_opt = opt.optimiser_pression(rend)
    return jsonify({"P": list(P), "E": [e / 1000 for e in E],
                    "optimum": {"P": P_opt, "T": T_opt, "E": E_opt / 1000}})


@app.get("/api/comparaison")
def api_comparaison():
    try:
        lignes = comparer()
    except FileNotFoundError:
        return jsonify({"erreur": "Lancer d'abord : python Python/main.py"}), 404
    return jsonify([{"grandeur": n, "unite": u, "dwsim": d, "python": p, "ecart": None if e != e else e}
                    for n, u, d, p, e in lignes])


@app.post("/api/export")
def api_export():
    try:
        r = calculer(request.get_json(force=True))["resultat"]
    except ValueError as e:
        return jsonify({"erreur": str(e)}), 400
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["grandeur", "valeur"])
    for k, v in r.items():
        w.writerow([k, v])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=resultats_na2so4.csv"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
