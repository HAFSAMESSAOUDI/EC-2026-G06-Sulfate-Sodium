const $ = (s) => document.querySelector(s);
const form = $('#form');
let gPhases = null, gOpt = null;

const fmt = (v, d = 4) => (typeof v === 'number' ? v.toFixed(d) : v);

function donnees() {
  const d = Object.fromEntries(new FormData(form).entries());
  return d;
}

async function calculer() {
  $('#erreur').textContent = '';
  const rep = await fetch('/api/calcul', {method: 'POST', headers: {'Content-Type': 'application/json'},
                                           body: JSON.stringify(donnees())});
  const j = await rep.json();
  if (!rep.ok) { $('#erreur').textContent = j.erreur; return; }
  afficher(j);
}

function afficher(j) {
  const r = j.resultat;
  const cartes = [
    ['Température', fmt(r.T_C, 2), '°C'], ['Vapeur', fmt(r.vapeur), 'kg/s'],
    ['Cristaux', fmt(r.cristaux), 'kg/s'],
    [r.Q_externe != null ? 'Puissance externe' : 'Puissance', fmt(r.Q_externe != null ? r.Q_externe : r.Q_total, 1), 'kW'],
  ];
  $('#cartes').innerHTML = cartes.map(([n, v, u]) =>
    `<div class="carte"><span>${n}</span><b>${v} ${u}</b></div>`).join('');
  const lignes = [
    ['Phase solide', r.phase, ''], ['Pression', r.P_kPa == null ? '—' : fmt(r.P_kPa, 1), 'kPa'],
    ['Liqueur mère', fmt(r.liqueur_mere), 'kg/s'],
    ['Teneur en sel de la liqueur', fmt(100 * r.w_sel_liqueur, 2), '% massique'],
    ['Rendement cristallin', fmt(100 * r.rendement, 1), '%'],
    ['Chaleur sensible', fmt(r.Q_sensible, 1), 'kW'],
    ['Chaleur de vaporisation', fmt(r.Q_vaporisation, 1), 'kW'],
    ['Chaleur de cristallisation', fmt(r.Q_cristallisation, 1), 'kW'],
    ...(r.economie_vapeur != null ? [['Économie de vapeur (évaporé / vapeur vive)', fmt(r.economie_vapeur, 2), ''],
      ['Vapeur vive', fmt(r.vapeur_vive, 3), 'kg/s'], ['Écart de température minimal', fmt(r.dT_min, 1), 'K']] : []),
    ['Fermeture du bilan de matière', r.fermeture.toExponential(1), 'kg/s'],
  ];
  $('#tableau tbody').innerHTML = lignes.map(l => `<tr><td>${l[0]}</td><td>${l[1]}</td><td>${l[2]}</td></tr>`).join('');
  if (r.cristaux === 0) $('#erreur').textContent = 'Aucun cristal : la solution reste sous-saturée.';

  const data = {
    datasets: [
      {label: 'Saturation', data: j.phases.map(p => ({x: p.T, y: p.w})), borderColor: '#0b6bcb', pointRadius: 0, showLine: true},
      {label: 'Alimentation', data: [{x: j.alimentation.T, y: j.alimentation.w}], backgroundColor: '#2e9e5b', pointRadius: 6},
      {label: 'Liqueur mère', data: [{x: r.T_C, y: 100 * r.w_sel_liqueur}], backgroundColor: '#d1352b', pointRadius: 7},
    ]};
  const opts = {scales: {x: {type: 'linear', title: {display: true, text: 'Température (°C)'}},
                         y: {title: {display: true, text: 'Na₂SO₄ (% massique)'}, min: 0, max: 55}}};
  if (gPhases) gPhases.destroy();
  gPhases = new Chart($('#graph_phases'), {type: 'scatter', data, options: opts});
}

async function optimisation() {
  const rend = $('#rend').value / 100;
  const j = await (await fetch('/api/optimisation?rendement=' + rend)).json();
  if (j.erreur) return;
  if (gOpt) gOpt.destroy();
  gOpt = new Chart($('#graph_opt'), {type: 'line', data: {labels: j.P.map(p => p.toFixed(0)),
    datasets: [{label: 'MJ / kg de cristaux', data: j.E, borderColor: '#d1352b', pointRadius: 0}]},
    options: {scales: {x: {title: {display: true, text: 'Pression (kPa)'}}, y: {title: {display: true, text: 'MJ/kg'}}}}});
  $('#opt_txt').textContent = `Minimum sur le domaine : ${j.optimum.E.toFixed(2)} MJ/kg à ${j.optimum.P.toFixed(1)} kPa (${j.optimum.T.toFixed(1)} °C). ` +
    'L\'optimum tombe sur la borne basse et l\'énergie varie de moins de 4 % sur tout le domaine : le coût du vide, non modélisé, fixera l\'optimum réel.';
}

async function comparaison() {
  const rep = await fetch('/api/comparaison');
  const j = await rep.json();
  if (!rep.ok) { $('#comp tbody').innerHTML = `<tr><td colspan="4">${j.erreur}</td></tr>`; return; }
  $('#comp tbody').innerHTML = j.map(l => `<tr><td>${l.grandeur} (${l.unite})</td><td>${fmt(l.dwsim, 5)}</td><td>${fmt(l.python, 5)}</td><td>${l.ecart !== null ? l.ecart.toFixed(2) + ' %' : '—'}</td></tr>`).join('');
}

$('#mode').addEventListener('change', (e) => {
  const m = e.target.value;
  document.querySelector('.evap').hidden = m === 'refroidissement';
  document.querySelector('.refr').hidden = m !== 'refroidissement';
  document.querySelector('.multi').hidden = m !== 'multi_effets';
  calculer();
});
// La puissance de référence (2060 kW pour 1 kg/s) suit le débit tant que l'utilisateur ne la modifie pas.
let qManuel = false;
const champQ = form.elements['Q'], champF = form.elements['F'];
const q0 = parseFloat(champQ.value) / (parseFloat(champF.value) || 1);
champQ.addEventListener('input', () => { qManuel = true; });
champF.addEventListener('input', () => {
  const f = parseFloat(champF.value);
  if (!qManuel && f > 0) champQ.value = (q0 * f).toFixed(1);
});
$('#w').addEventListener('input', (e) => { $('#w_out').textContent = e.target.value; });
$('#rend').addEventListener('input', (e) => { $('#rend_out').textContent = e.target.value; });
$('#rend').addEventListener('change', optimisation);
form.addEventListener('submit', (e) => { e.preventDefault(); calculer(); });
$('#export').addEventListener('click', async () => {
  const rep = await fetch('/api/export', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(donnees())});
  if (!rep.ok) { $('#erreur').textContent = (await rep.json()).erreur; return; }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(await rep.blob()); a.download = 'resultats_na2so4.csv'; a.click();
});
calculer(); optimisation(); comparaison();
