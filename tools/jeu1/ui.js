(function () {
const D = window.JEU1_DATA, E = window.JEU1_ENGINE, B = window.JEU1_BOTS, P = D.PARAM;
const $ = (s, r) => (r || document).querySelector(s);
const pf = x => (x > 0 ? "+" : x < 0 ? "−" : "") + Math.abs(x).toString().replace(".", ",") + " %";
const neg = n => n > 0 ? "−" + eur(n) : eur(0);
const eur = n => Math.round(n).toLocaleString("fr-FR").replace(/ /g, " ") + " €";
const COL = { fm: "#1F3A5F", loyer: "#1F3A5F", charges: "#1F3A5F", salaire: "#1F3A5F", tentation: "#D6336C", alea: "#E8590C", viepro: "#2F9E44", banque: "#7048E8", logement: "#8D5524", assurance: "#0C8599", epargne: "#66A80F", impots: "#495057", depart: "#C92A2A", banquier: "#7048E8", conges: "#1098AD", soldes: "#F08C00" };
const ICO = { fm: "€", loyer: "⌂", charges: "€", salaire: "€", tentation: "★", alea: "⚡", viepro: "☺", banque: "€", logement: "⌂", assurance: "☂", epargne: "♥", impots: "§", depart: "⚑", banquier: "€", conges: "☀", soldes: "%" };
const LAB = { fm: "Fin de mois", loyer: "Loyer", charges: "Charges", salaire: "Salaire", tentation: "Tentation", alea: "Aléa", viepro: "Vie pro", banque: "Banque", logement: "Logement", assurance: "Assurance", epargne: "Épargne", impots: "Impôts", depart: "Départ", banquier: "Banquier", conges: "Congés", soldes: "Soldes" };
const PCOL = ["#e03131", "#1c7ed6", "#2f9e44", "#f08c00", "#7048e8", "#0c8599"];
const TAGS = { telephone: "téléphone", vehicule: "véhicule", ordinateur: "ordinateur", tenue: "tenue", diplome: "diplôme" };
const LOGT = { heberge: "Hébergé", coloc: "Colocation", locataire: "Locataire T2", hlm: "Logement social", proprio: "Propriétaire" };

let G = null, current = 0, busy = false, setupCfg = null;
const wait = ms => new Promise(r => setTimeout(r, ms));

function humanBot() {
  return { nom: "humain", human: true, rembourse: false, reserve: 0, usesSavings: false, _c: {},
    tentation(p, G, t, prix) { const c = this._c; return c.id === t.id ? c.mode : "skip"; },
    assurance(p) { return this._c.assurance ?? p.assurance; }, epargne(p) { return this._c.epargne || 0; },
    logement(p) { return this._c.logement || "stay"; }, wantRevolving() { return this._c.rev || 0; }, regroupe() { return !!this._c.regroupe; }, placement() { return this._c.placement || 0; }, paiement() { return this._c.pay || null; } };
}

function setup() {
  setupCfg = [0, 1, 2].map(i => ({ profil: D.PROFILS[i].id, type: i === 0 ? "humain" : "moyen" }));
  renderSetup();
}
function renderSetup() {
  const app = $("#app");
  app.innerHTML = `<div class="panel setup" style="grid-column:1/-1"><h3>Nouvelle partie</h3>
  <p class="hint">4 côtés = 4 mois ; la partie dure 3 tours de plateau (12 mois). Il n'y a pas de gagnant : on compare des progressions.</p>
  <div id="lines"></div><div class="btns"><button id="add">+ joueur</button><button id="rm">− joueur</button><button class="primary" id="go">Commencer</button></div></div>`;
  const draw = () => {
    $("#lines").innerHTML = setupCfg.map((c, i) => `<div class="line"><span class="tk" style="background:${PCOL[i]}">${i + 1}</span>
      <select data-i="${i}" data-k="profil">${D.PROFILS.map(p => `<option value="${p.id}" ${p.id === c.profil ? "selected" : ""}>${p.nom} – ${p.titre}</option>`).join("")}</select>
      <select data-i="${i}" data-k="type"><option value="humain" ${c.type === "humain" ? "selected" : ""}>Humain</option><option value="prudent" ${c.type === "prudent" ? "selected" : ""}>Automate prudent</option><option value="moyen" ${c.type === "moyen" ? "selected" : ""}>Automate moyen</option><option value="impulsif" ${c.type === "impulsif" ? "selected" : ""}>Automate impulsif</option></select></div>`).join("");
    $("#lines").querySelectorAll("select").forEach(s => s.onchange = () => { setupCfg[+s.dataset.i][s.dataset.k] = s.value; });
  };
  draw();
  $("#add").onclick = () => { if (setupCfg.length < 6) { setupCfg.push({ profil: D.PROFILS[setupCfg.length].id, type: "moyen" }); draw(); } };
  $("#rm").onclick = () => { if (setupCfg.length > 2) { setupCfg.pop(); draw(); } };
  $("#go").onclick = start;
}

function start() {
  const profils = setupCfg.map(c => D.PROFILS.find(p => p.id === c.profil));
  const bots = setupCfg.map(c => c.type === "humain" ? humanBot() : B[c.type]);
  G = E.G_new(profils, bots, Math.floor(Math.random() * 1e9)); current = 0; busy = false;
  render(); next();
}

function boardHTML() {
  const cells = [];
  const pos = i => i === 0 ? [11, 11] : i <= 9 ? [11, 11 - i] : i === 10 ? [11, 1] : i <= 19 ? [11 - (i - 10), 1] : i === 20 ? [1, 1] : i <= 29 ? [1, 1 + (i - 20)] : i === 30 ? [1, 11] : [1 + (i - 30), 11];
  D.CASES.forEach((c, i) => {
    const [r, col] = pos(i);
    const here = G.players.map((p, k) => p.pos % 40 === i ? k : -1).filter(k => k >= 0);
    const label = LAB[c.t];
    cells.push(`<div class="sq" style="grid-row:${r};grid-column:${col}" title="${LAB[c.t]}"><b style="background:${COL[c.t]}">${["loyer","charges","salaire"].includes(c.t) ? "MOIS" : ""}</b><span class="n"><i style="color:${COL[c.t]}">${ICO[c.t]}</i><br>${label}</span><div class="tokens">${here.map(k => `<div class="tk" style="background:${PCOL[k]}">${k + 1}</div>`).join("")}</div></div>`);
  });
  const p = G.players[current];
  cells.push(`<div class="centre"><h2>Mêmes aléas,<br>pas les mêmes vies</h2><div id="status" class="hint"></div><div class="btns"><button class="primary" id="roll" disabled>🎲 Lancer le dé</button><button id="retrait" disabled>Retirer de l'épargne</button></div><div id="dice" style="font-size:34px">&nbsp;</div></div>`);
  return `<div class="board">${cells.join("")}</div>`;
}
function cubesHTML(n, color, max) { let s = ""; for (let i = 0; i < n; i++) s += `<span class="cube" style="background:${color}"></span>`; return `<span class="cubes">${s || "<span class='hint'>–</span>"}</span>`; }
function accountHTML(p) {
  const b = E.bilan(p), eqs = p.histo.map(h => h.eq ? "●" : "○").join("");
  const cr = p.credits.map(c => `${c.nom} : ${c.mens} €/mois, mois ${c.k}/${c.n}`).join("<br>") || "–";
  return `<div class="panel" style="border-color:${PCOL[G.players.indexOf(p)]}"><h3>${G.players.indexOf(p) + 1}. ${p.nom} <small class="hint">${p.profil.titre}</small></h3>
  <div class="row"><span>Billets</span><b>${eur(p.billets)}</b></div><div class="row"><span>Épargne</span><b>${eur(p.epargne)}</b></div>
  <div class="row"><span>Découvert (plafond ${p.plafond})</span>${cubesHTML(p.rouge, "#e03131")}</div>
  <div class="row"><span>Revolving</span>${cubesHTML(p.orange, "#f08c00")}</div>
  <div class="row"><span>Impayés</span>${cubesHTML(p.noir, "#212529")}</div>
  <div class="row"><span>Agios et intérêts par mois</span><b class="${p.rouge + p.orange + p.noir ? "warn" : ""}" title="${p.rouge} rouge × ${P.agioRouge} € + ${p.orange} orange × ${P.interetOrange} € + ${p.noir} noir × ${P.penaliteNoir} €">${eur(p.rouge * P.agioRouge + p.orange * P.interetOrange + p.noir * P.penaliteNoir)}</b></div>
  <div class="row"><span>Crédits</span><span style="text-align:right;font-size:12px">${cr}</span></div>
  <div class="row"><span>Niveau de vie</span><b>${p.niveau} / 12</b></div>
  <div class="row"><span>Logement</span><b>${LOGT[p.logement.type]}${p.assurance ? " · assuré" : ""}</b></div>
  <div class="row"><span>Objets</span><span>${[...p.items].map(t => TAGS[t]).join(", ") || "–"}</span></div>
  ${p.profil.aise ? `<div class="row"><span>Placements</span><span style="text-align:right;font-size:12px">${p.placements.length ? p.placements.map(pl => `${pl.nom} : <b>${eur(pl.valeur)}</b>${pl.perdu ? " (perdu)" : pl.bloque > 0 ? ` · bloqué ${pl.bloque} mois` : (p.bot.human && !G.players.every(x => x.fini) ? ` <button data-vendre="${pl.id}">Vendre</button>` : " · libre")}`).join("<br>") : "–"}</span></div>` : ""}
  <div class="row"><span>Mois (● équilibré, 12 au total)</span><span>${eqs || "–"}</span></div>
  <div class="row"><span>Manque noté (à régler au salaire)</span><b>${eur(p.manque)}</b></div>
  <div class="row"><span>Impôts et taxes à chaque Départ</span><b>${eur(E.impotsTiers(p))}</b></div>
  <div class="row"><span>Coût de l'argent</span><b>${eur(p.coutArgent)}</b></div>
  ${p.dossier ? `<div class="warn"><b>Dossier de surendettement</b></div>` : ""}</div>`;
}
function render() {
  const app = $("#app");
  const p = G.players[current];
  app.innerHTML = `<div><div id="boardwrap">${boardHTML()}</div></div><div><div id="acc">${accountHTML(p)}</div><details class="panel"><summary>Tous les comptes</summary>${G.players.map(accountHTML).join("")}</details><div class="panel"><h3>Journal</h3><div class="log" id="log"></div></div></div>`;
  const lg = $("#log"); lg.innerHTML = G.logs.slice(-40).reverse().map(l => `<div><b>${l.p}</b> ${l.msg}</div>`).join("");
  const st = $("#status"); if (st) st.textContent = G.players.every(x => x.fini) ? "Partie terminée" : `Au tour de ${p.nom}${p.bot.human ? " (toi)" : ""} · tour ${Math.min(3, Math.floor(p.pos / 40) + 1)}/3 · ${D.MOIS[Math.min(11, D.moisDeCase(p.pos))]}${G.marche ? " · marché : " + G.marche.titre : ""}`;
}
function modal(html) { return new Promise(res => { const m = document.createElement("div"); m.className = "modal"; m.innerHTML = `<div class="box">${html}</div>`; document.body.appendChild(m); m.querySelectorAll("[data-v]").forEach(b => b.onclick = () => { const v = b.dataset.v; m.remove(); res(v); }); m._res = res; m.querySelectorAll("[data-fn]").forEach(b => b.onclick = () => { const v = window.__modalFn[b.dataset.fn](m); if (v !== undefined) { m.remove(); res(v); } }); }); }
window.__modalFn = {};
function cardHTML(deck, c, extra) {
  const color = COL[deck === "viepro" ? "viepro" : deck];
  const fx = [];
  if (c.cout) fx.push(`<span class="warn"><b>−${eur(c.cout)}</b></span>` + (c.assurable ? ` (assuré : −${P.assuranceFranchise} €)` : ""));
  if (c.gain) fx.push(`<span class="ok"><b>+${eur(c.gain)}</b></span>`);
  if (c.niveau) fx.push(`Niveau de vie ${c.niveau > 0 ? "+" : "−"}${Math.abs(c.niveau)}`);
  return `<div class="cardv" style="--c:${color}"><div class="h">${(deck === "viepro" ? "VIE PRO ET FAMILLE" : deck).toUpperCase()}</div><div class="t">${c.titre || c.nom}</div>
  ${c.prix !== undefined ? `<div class="big">${c.prix ? eur(extra && extra.prix || c.prix) : c.mensuel + " €/mois"}</div><div class="note">« ${c.slogan} »</div><div>${c.niveau ? "Niveau de vie +" + c.niveau + ". " : ""}${c.pro ? "Statut pro : " + TAGS[c.pro] + ". " : ""}${c.mensuel && c.prix ? "+ " + c.mensuel + " €/mois à payer." : ""}</div>` : `<div>${c.texte || ""}</div><div>${fx.join(" · ")}</div>`}
  ${c.note ? `<div class="note">? ${c.note}</div>` : ""}</div>`;
}

async function humanTentation(p, deckName, cards, soldes) {
  const bot = p.bot;
  let idx = 0;
  if (soldes && cards.length > 1) {
    const v = await modal(`<h3>Soldes : choisis une carte (−20 %)</h3>${cards.map((c, i) => cardHTML("tentation", c, { prix: Math.round(c.prix * .8 / 10) * 10 }) + `<div class="btns"><button data-v="${i}">Prendre celle-ci</button></div>`).join("")}${E.peutRefuser(p) ? `<div class="btns"><button data-v="-1">Aucune</button></div>` : '<p class="warn">Niveau de vie < 2 : tu dois en acheter une.</p>'}`);
    if (+v < 0) { bot._c = {}; return; } idx = +v;
  }
  const t = cards[idx], prix = soldes ? Math.round(t.prix * .8 / 10) * 10 : t.prix;
  const opts = [];
  if (prix === 0 || p.billets >= prix) opts.push(["cash", prix ? "Payer comptant (billets)" : "Prendre l'abonnement"]);
  else if (p.billets + p.epargne >= prix) opts.push(["epargne", `Payer en retirant ${eur(prix - p.billets)} de l'épargne`]);
  if (prix > 0) {
    [12, 24, 36].forEach(n => { if (E.consoPossible(p, prix, n)) { const m = D.mensualite(E.ceil100(prix), n); opts.push(["conso" + n, `Crédit ${n} mois : ${m} €/mois (coût ${eur(m * n - E.ceil100(prix))})`]); } });
    const cubes = Math.ceil(prix / P.cube); if (!p.dossier && p.orange + cubes <= P.plafondRevolving) opts.push(["revolving", `Revolving : ${cubes} cube(s) orange (${cubes * P.interetOrange} €/mois)`]);
  }
  const forced = !E.peutRefuser(p);
  if (forced && prix > 0 && !opts.some(o => o[0] === "cash" || o[0] === "epargne")) opts.push(["decouvert", "Payer quand même (découvert, puis impayés si besoin)"]);
  const html = `<h3>${soldes ? "Soldes" : "Tentation"}</h3>${cardHTML("tentation", t, { prix })}${forced ? `<p class="warn"><b>Niveau de vie ${p.niveau} (< ${P.niveauResist}) : tu ne peux pas résister.</b> Choisis seulement comment payer.</p>` : ""}<div class="btns">${opts.map(([k, l]) => `<button data-v="${k}">${l}</button>`).join("")}${forced ? "" : `<button data-v="skip">Passer</button>`}</div>
    ${E.consoPossible(p, Math.max(prix, 300), 12) ? "" : '<p class="hint">Crédit amortissable refusé : impayé, dossier, ou taux d\'endettement > 35 %.</p>'}`;
  const v = await modal(html);
  bot._c = { id: t.id, mode: v };
}

// Quand les billets ne suffisent pas : épargne, crédit, revolving ou découvert, avec le coût de chacun
async function choixPaiement(p, du, titre, intro) {
  const bot = p.bot; bot._c.pay = null;
  let manque = du - p.billets;
  while (manque > 0) {
    const opts = [];
    if (p.epargne > 0) { const t = Math.min(p.epargne, manque); opts.push(["epargne", `Retirer ${eur(t)} de l'épargne`, "aucun intérêt, mais ton épargne baisse"]); }
    [12, 24, 36].forEach(n => { if (E.consoPossible(p, manque, n)) { const Pp = E.ceil100(manque), m = D.mensualite(Pp, n); opts.push(["conso" + n, `Crédit ${n} mois pour ${eur(Pp)}`, `${m} €/mois pendant ${n} mois · coût : ${eur(m * n - Pp)} de plus`]); } });
    if (!p.dossier && p.orange < P.plafondRevolving) { const k = Math.min(Math.ceil(manque / P.cube), P.plafondRevolving - p.orange); opts.push(["revolving", `Revolving : ${k} cube(s) orange`, `${k * P.interetOrange} €/mois d'intérêts, sans fin programmée`]); }
    const n = Math.ceil(manque / P.cube), room = Math.max(0, p.plafond - p.rouge), rouge = Math.min(n, room), noir = n - rouge;
    opts.push(["decouvert", "Découvert (cubes rouges)", (rouge ? `${rouge} cube(s) rouge : ${rouge * P.agioRouge} € d'agios par mois, sans fin programmée` : "plafond de découvert atteint") + (noir ? ` · ${noir} impayé(s) noir(s) : ${noir * P.penaliteNoir} €/mois + ${P.fraisIncident} € de frais d'incident chacun` : "")]);
    const v = await modal(`<h3>Tes billets ne suffisent pas</h3><p>${intro || `${titre} : ${eur(du)} à payer.`} Billets : ${eur(p.billets)} → il manque <b>${eur(manque)}</b>. Comment paies-tu ?</p><div class="btns" style="flex-direction:column">${opts.map(([k, l, d]) => `<button data-v="${k}" style="text-align:left"><b>${l}</b><br><small>${d}</small></button>`).join("")}</div>`);
    if (v === "epargne") { E.retirer(p, Math.min(p.epargne, manque)); render(); manque = du - p.billets; continue; }
    bot._c.pay = v === "decouvert" ? null : v; break;
  }
}

async function humanTurn(p) {
  const bot = p.bot; bot._c = {};
  $("#roll").disabled = false;
  const rb = $("#retrait"); rb.disabled = p.epargne <= 0;
  rb.onclick = async () => {
    const opts = [100, 200, 500, 1000, 2000].filter(x => x < p.epargne);
    const v = await modal(`<h3>Retirer de l'épargne</h3><p>Épargne : ${eur(p.epargne)} · billets : ${eur(p.billets)}. L'épargne ne se dépense que si tu la retires.</p><div class="btns">${opts.map(x => `<button data-v="${x}">${eur(x)}</button>`).join("")}<button data-v="${p.epargne}">Tout (${eur(p.epargne)})</button><button data-v="0">Annuler</button></div>`);
    E.retirer(p, +v); $("#acc").innerHTML = accountHTML(p); rb.disabled = p.epargne <= 0;
  };
  await new Promise(r => $("#roll").onclick = r); $("#roll").disabled = true; rb.disabled = true;
  const d = Math.floor(G.r() * 6) + 1; $("#dice").textContent = ["", "⚀", "⚁", "⚂", "⚃", "⚄", "⚅"][d];
  const from = p.pos;
  for (let i = 1; i <= d; i++) {
    const idx = from + i, c = D.CASES[idx % 40];
    if (idx % 40 === 0) {
      { const imp = E.impotsTiers(p); if (imp > p.billets) await choixPaiement(p, imp, "Impôts et taxes"); }
      E.passeDepart(p, G, idx); p.bot._c.pay = null; const b = p.bilans[p.bilans.length - 1], last = idx >= P.casesTotal;
      await modal(`<h3>${last ? "Arrivée : bilan final" : "Passage par le Départ (tour " + (idx / 40) + "/3)"}</h3><table><tr><td>Impôts et taxes (1/3)</td><td class="warn">−${eur(p.dernierImpot)}</td></tr><tr><td>Patrimoine net</td><td>${eur(b.patrimoine)}</td></tr>${p.profil.aise ? `<tr><td>dont placements</td><td>${eur(b.placements)}</td></tr>` : ""}<tr><td>Niveau de vie</td><td>${b.niveau} / 12</td></tr><tr><td>Mois équilibrés</td><td>${b.moisEq}</td></tr><tr><td>Coût de l'argent</td><td>${eur(b.cout)}</td></tr><tr><td>dont agios et frais d'incident</td><td>${eur(b.agios)}</td></tr><tr><td><b>Score</b></td><td><b>${b.score}</b></td></tr></table><div class="btns"><button data-v="ok">OK</button></div>`);
      if (last) { p.pos = P.casesTotal; p.fini = true; render(); return; }
      render(); continue;
    }
    if (["loyer", "charges", "salaire"].includes(c.t)) { await humanCase(p, c, idx); render(); }
  }
  p.pos = from + d; render();
  const c = D.CASES[p.pos % 40];
  if (!["loyer", "charges", "salaire", "depart"].includes(c.t)) await humanLanding(p, c);
}

async function humanCase(p, c, idx) {
  if (c.t === "salaire") {
    const besoin = p.manque + p.agioBase - (p.billets + E.revenuBase(p));
    if (besoin > 0) await choixPaiement(p, p.manque + p.agioBase - E.revenuBase(p), "Dépenses du mois et agios", `Au salaire (≈ ${eur(E.revenuBase(p))}), tu dois régler les manques notés (${eur(p.manque)}) et les agios (${eur(p.agioBase)}).`);
  }
  E.processCase(p, G, c, idx); p.bot._c.pay = null; const f = p.moisRec, m = f.mois;
  if (c.t === "loyer") {
    await modal(`<h3>${m} · Case 2 : loyer et crédits</h3><table><tr><td>Logement</td><td>${neg(f.logement)}</td></tr><tr><td>Mensualités de crédit</td><td>${neg(f.credits)}</td></tr></table><p>Billets restants : <b>${eur(p.billets)}</b>.${p.manque ? ` <span class="warn">Manque noté : ${eur(p.manque)} (réglé au salaire).</span>` : ""}</p><div class="btns"><button data-v="ok">OK</button></div>`);
  } else if (c.t === "charges") {
    await modal(`<h3>${m} · Case 6 : charges</h3><table><tr><td>Charges courantes</td><td>${neg(f.charges)}</td></tr><tr><td>Abonnements, véhicules</td><td>${neg(f.mensuels)}</td></tr><tr><td>Assurance</td><td>${neg(f.assurance)}</td></tr><tr><td>Cartes durables</td><td>${f.durables < 0 ? "+" + eur(-f.durables) : neg(f.durables)}</td></tr></table><p>Billets restants : <b>${eur(p.billets)}</b>.${p.manque ? ` <span class="warn">Manque noté : ${eur(p.manque)} (réglé au salaire).</span>` : ""}</p><div class="btns"><button data-v="ok">OK</button></div>`);
  } else {
    const h = p.histo[p.histo.length - 1];
    await modal(`<h3>${m} · Case 8 : salaire et bilan</h3><table><tr><td>Revenu</td><td class="ok">+${eur(f.revenu)}</td></tr><tr><td>Manques réglés</td><td>${neg(f.manque)}</td></tr><tr><td>Agios et intérêts <span class="hint">(${[["rouge", P.agioRouge], ["orange", P.interetOrange], ["noir", P.penaliteNoir]].filter(([k]) => (f.cubesAgios || {})[k]).map(([k, v]) => `${f.cubesAgios[k]} cube(s) ${k} × ${v} €`).join(" + ") || "aucun cube de dette"})</span></td><td class="warn">${neg(f.agios)}</td></tr>${f.incident ? `<tr><td>Frais d'incident</td><td class="warn">${neg(f.incident)}</td></tr>` : ""}</table>
      ${p.placements.length ? `<table>${p.placements.map(pl => { const h = pl.histo[pl.histo.length - 1]; return `<tr><td>${pl.nom} : dé ${h.d}${h.dEff !== h.d ? " (marché → " + h.dEff + ")" : ""} : ${(() => { const pr = D.PLACEMENTS.find(x => x.id === pl.id); return pr.arnaque ? (h.dEff === 1 ? "−100 %" : "+5 %") : pf(pr.des[h.dEff - 1]); })()}, ligne ${h.base} € → ${h.gain > 0 ? "+" : h.gain < 0 ? "−" : ""}${Math.abs(h.gain)} €</td><td class="${h.gain >= 0 ? "ok" : "warn"}">${eur(pl.valeur)}</td></tr>`; }).join("")}</table>` : ""}
      ${p.placementsFinis.filter(x => x.finiAt === p.moisFaits).map(x => `<p class="warn"><b>${x.nom} : valeur à 0 €, le placement prend fin.</b></p>`).join("")}
      <p>Billets ${eur(p.billets)} · épargne ${eur(p.epargne)} · cubes rouge ${p.rouge}, orange ${p.orange}, noir ${p.noir}.</p>${(() => { const fut = p.rouge * P.agioRouge + p.orange * P.interetOrange + p.noir * P.penaliteNoir; const nv = p.rouge + p.orange + p.noir - (f.cubesAgios ? f.cubesAgios.rouge + f.cubesAgios.orange + f.cubesAgios.noir : 0); return fut ? `<p class="warn">${nv > 0 ? `Découvert, revolving ou impayés pris ce mois : <b>+${nv} cube(s)</b>. ` : ""}Dès le mois prochain, tes cubes te coûteront <b>${eur(fut)} par mois</b> (${p.rouge} rouge × ${P.agioRouge} € + ${p.orange} orange × ${P.interetOrange} € + ${p.noir} noir × ${P.penaliteNoir} €).</p>` : ""; })()}
      <p class="${h.eq ? "ok" : "warn"}"><b>${h.eq ? "Mois équilibré ● (dette en baisse ou stable, pas de nouveau crédit)" : "Mois non équilibré ○ (dette en hausse, nouveau crédit ou impayé)"}</b></p><div class="btns"><button data-v="ok">OK</button></div>`);
    while (p.billets >= P.cube && (p.noir || p.rouge || p.orange)) {
      const which = p.noir ? "noir" : p.rouge ? "rouge" : "orange";
      const v = await modal(`<h3>Rembourser un cube ?</h3><p>Il te reste ${eur(p.billets)}. Un cube ${which} = 100 € de dette${which === "rouge" ? " (5 € d'agios par mois)" : which === "orange" ? " (4 € d'intérêts par mois)" : " (15 € de pénalités par mois)"}.</p><div class="btns"><button data-v="y">Rembourser 1 cube ${which}</button><button data-v="n">Garder mon argent</button></div>`);
      if (v !== "y") break; if (p.noir) p.noir--; else if (p.rouge) p.rouge--; else p.orange--; p.billets -= P.cube;
    }
  }
}

async function humanLanding(p, c) {
  const bot = p.bot; const t = c.t;
  if (t === "tentation") { await humanTentation(p, "tentation", G.decks.tentation.peek(1, E.okFor(p)), false); }
  else if (t === "soldes") { await humanTentation(p, "tentation", G.decks.tentation.peek(2, E.okFor(p)), true); }
  else if (t === "alea" || t === "viepro") { const card = G.decks[t].peek(1, E.okFor(p))[0]; await modal(`<h3>${t === "alea" ? "Aléa" : "Vie pro et famille"}</h3>${cardHTML(t, card)}${card.si && !E.conditionOk(p, card.si) ? '<p class="hint">Cette carte ne te concerne pas : sans effet.</p>' : ""}<div class="btns"><button data-v="ok">OK</button></div>`); 
    if (E.conditionOk(p, card.si) && card.cout) { let cout = card.cout; if (card.assurable && p.assurance) cout = Math.min(cout, P.assuranceFranchise); if (cout > p.billets) await choixPaiement(p, cout, card.titre); } }
  else if (t === "banque" && p.profil.aise) { await humanPlacement(p); }
  else if (t === "banque") {
    const card = G.decks.banque.peek(1)[0];
    let html = `<h3>Guichet de la banque</h3>${cardHTML("banque", card)}`;
    if (card.offre === "revolving") { const max = Math.min(card.max, P.plafondRevolving - p.orange); const v = await modal(html + `<p>Combien de cubes orange (100 € chacun, ${P.interetOrange} €/mois par cube) ?</p><div class="btns">${[...Array(max + 1).keys()].map(n => `<button data-v="${n}">${n}</button>`).join("")}</div>`); bot._c = { rev: +v }; }
    else if (card.offre === "regroupement") { const cubes = p.rouge + p.orange + p.noir; if (cubes >= 3) { const Pp = E.ceil100(cubes * 110), m = D.mensualite(Pp, 36); const v = await modal(html + `<p>${cubes} cubes → crédit de ${eur(Pp)} sur 36 mois : ${m} €/mois (coût total ${eur(m * 36 - cubes * 100)} de plus).</p><div class="btns"><button data-v="y">Regrouper</button><button data-v="n">Non merci</button></div>`); bot._c = { regroupe: v === "y" }; } else await modal(html + `<p class="hint">Il faut au moins 3 cubes de dette.</p><div class="btns"><button data-v="ok">OK</button></div>`); }
    else { await modal(html + `<div class="btns"><button data-v="ok">OK</button></div>`); const cb = card.siRouge ? (p.rouge > 0 ? card.cout : 0) : (card.cout && E.conditionOk(p, card.si) ? card.cout : 0); if (cb > p.billets) await choixPaiement(p, cb, card.titre); }
  }
  else if (t === "assurance") { const v = await modal(`<h3>Assurance</h3><p>Prime ${P.assurancePrime} €/mois ; un aléa assurable ne te coûte plus que ${P.assuranceFranchise} € (la franchise).</p><p>Actuellement : <b>${p.assurance ? "assuré" : "non assuré"}</b>.</p><div class="btns"><button data-v="y">Être assuré</button><button data-v="n">Ne pas être assuré</button></div>`); bot._c = { assurance: v === "y" }; }
  else if (t === "epargne") { if (p.profil.aise) await humanPlacement(p); const max = Math.floor(p.billets / 100) * 100; const v = await modal(`<h3>Épargne</h3><p>Billets : ${eur(p.billets)}. Combien mettre de côté ?</p><div class="btns"><button data-v="0">Rien</button>${[100, 200, 500, 1000].filter(x => x <= max).map(x => `<button data-v="${x}">${eur(x)}</button>`).join("")}${max > 0 ? `<button data-v="${max}">Tout (${eur(max)})</button>` : ""}</div>`); bot._c = Object.assign({}, bot._c, { epargne: +v }); }
  else if (t === "logement") {
    const opts = [["stay", "Rester où je suis"]]; ["coloc", "locataire", "hlm"].forEach(k => { if (k !== p.logement.type && p.logement.type !== "proprio") opts.push([k, `${LOGT[k]} (${k === "coloc" ? 350 : k === "hlm" ? 450 : 750} €/mois, déménagement 100 €)${k === "hlm" ? " – dé 5-6" : ""}`]); });
    if (p.logement.type !== "proprio" && p.billets + p.epargne >= P.immo.apport + P.immo.notaire) opts.push(["proprio", `Acheter un T2 : ${eur(P.immo.apport + P.immo.notaire)} d'apport et de frais, prêt ${eur(P.immo.pret)}`]);
    const v = await modal(`<h3>Logement</h3><p>Actuellement : <b>${LOGT[p.logement.type]}</b>. Acheter n'est qu'une option.</p><div class="btns" style="flex-direction:column">${opts.map(([k, l]) => `<button data-v="${k}">${l}</button>`).join("")}</div>`); bot._c = { logement: v };
  }
  else if (t === "conges") await modal(`<h3>Congés</h3><p>${p.noir ? "Avec des impayés, difficile de souffler : pas de niveau de vie en plus." : "Niveau de vie +1."}</p><div class="btns"><button data-v="ok">OK</button></div>`);
  else if (t === "banquier") { const mc = G.decks.marche.peek(1)[0]; await modal(`<h3>Convocation à la banque</h3><p>${p.rouge + p.orange + p.noir >= 4 ? "Tu as 4 cubes de dette ou plus : entretien, 30 € de frais." : "Tout va bien : rien à payer."}</p><div class="cardv" style="--c:#364FC7"><div class="h">MARCHÉ (pour tous)</div><div class="t">${mc.titre}</div><div>${mc.texte}</div></div><div class="btns"><button data-v="ok">OK</button></div>`);  if (p.rouge + p.orange + p.noir >= 4 && p.billets < 30) await choixPaiement(p, 30, "Entretien à la banque"); }
  E.landing(p, G, c);
  bot._c = {};
}

async function humanPlacement(p) {
  const prod = G.decks.placement.peek(1)[0], bot = p.bot;
  const sens = ["Très faible", "Faible", "Moyen", "Élevé", "Extrême", "Arnaque ?"];
  const liquide = p.billets + p.epargne;
  const deja = p.placements.some(x => x.id === prod.id);
  const gain = prod.arnaque ? "+30 % garanti en 3 mois" : "jusqu'à " + pf(Math.max(...prod.des)) + " par mois";
  const html = `<h3>Fiche de placement</h3><div class="cardv" style="--c:#0B7285"><div class="h">${prod.emetteur.toUpperCase()}</div><div class="t">${prod.nom}</div><div class="note">« ${prod.accroche} »</div><div class="big">${gain}</div>
    <div>Mise : ${prod.mise ? eur(prod.mise) : "libre, par " + eur(prod.libre)}${prod.frais ? " + " + eur(prod.frais) + " de frais d'entrée" : ""} · ${prod.blocage ? "bloqué " + prod.blocage + " mois" : "aucun blocage"}</div>
    <details><summary class="hint">Petites lignes (à lire !)</summary><ul class="hint">${prod.petites.map(x => `<li>${x}</li>`).join("")}</ul><p class="hint">Dé du mois : ${prod.arnaque ? "1 → tout perdu ; 2 à 6 → +5 % affiché" : prod.des.map((v, i) => `${i + 1} → ${pf(v)}`).join(" · ")}. Risque : ${sens[prod.risque]}.${prod.sens ? " ◆ sensible aux cartes Marché." : ""}</p></details></div>`;
  let btns = `<div class="btns">`;
  if (deja) btns += `<p class="hint">Tu as déjà ce placement : sans effet.</p>`;
  else if (prod.libre) { const max = Math.min(Math.floor(liquide / prod.libre) * prod.libre, 4000); for (let m = prod.libre; m <= max; m += prod.libre) btns += `<button data-v="${m}">Placer ${eur(m)}</button>`; if (max < prod.libre) btns += `<p class="hint">Pas assez d'argent.</p>`; }
  else if (liquide >= prod.mise + (prod.frais || 0)) btns += `<button data-v="${prod.mise}">Souscrire (${eur(prod.mise + (prod.frais || 0))})</button>`;
  else btns += `<p class="hint">Pas assez d'argent (billets + épargne) pour la mise.</p>`;
  btns += `<button data-v="0">Refuser</button></div>`;
  const v = await modal(html + btns);
  bot._c = Object.assign({}, bot._c, { placement: +v });
}
document.addEventListener("click", ev => {
  const b = ev.target.closest && ev.target.closest("[data-vendre]"); if (!b || !G) return;
  const p = G.players[current]; if (!p || !p.bot.human) return;
  E.vendre(p, G, b.dataset.vendre); render();
});

async function botTurn(p) { await wait(450); E.tour(G, p); const l = G.logs.slice(-1)[0]; }

async function next() {
  if (busy) return; busy = true;
  while (G.players.some(p => !p.fini)) {
    const p = G.players[current];
    if (!p.fini) {
      render();
      if (p.bot.human) { await humanTurn(p); } else { $("#roll") && ($("#roll").disabled = true); await botTurn(p); G.log(p, `s'arrête case ${p.pos}`); }
      render();
    }
    current = (current + 1) % G.players.length;
  }
  busy = false; showBilan();
}

function showBilan() {
  const rows = G.players.map(p => { const b = E.bilan(p); return { n: p.nom, ouv: E.ouverture(p.profil), ...b }; });
  const app = $("#app");
  app.innerHTML = `<div class="panel" style="grid-column:1/-1"><h3>Bilan des 12 mois – pas de gagnant, des écarts à expliquer</h3>
  <table><tr><th>Famille</th><th>Ouverture</th><th>Patrimoine net</th><th>dont placements</th><th>Niveau de vie</th><th>Mois équilibrés</th><th>Coût de l'argent</th><th>dont agios et frais</th><th>Score</th><th>Progression</th></tr>
  ${rows.map(r => `<tr><td>${r.n}${r.dossier ? " ⚠" : ""}</td><td>${r.ouv}</td><td>${eur(r.patrimoine)}</td><td>${r.placements ? eur(r.placements) : "–"}</td><td>${r.niveau}</td><td>${r.moisEq}</td><td>${eur(r.cout)}</td><td>${eur(r.agios)}</td><td><b>${r.score}</b></td><td><b>${(r.score - r.ouv).toFixed(1)}</b></td></tr>`).join("")}</table>
  <h3>Trajectoire (score à chaque passage par le Départ)</h3><table><tr><th>Famille</th><th>Ouverture</th><th>Tour 1 (4 mois)</th><th>Tour 2 (8 mois)</th><th>Arrivée (12 mois)</th></tr>${G.players.map(p => `<tr><td>${p.nom}</td><td>${E.ouverture(p.profil)}</td>${[0, 1, 2].map(k => `<td>${p.bilans[k] ? p.bilans[k].score : "–"}</td>`).join("")}</tr>`).join("")}</table>
  <p class="hint">Score = patrimoine ÷ 500 + niveau de vie + mois équilibrés (−5 si dossier de surendettement). ⚠ = dossier de surendettement.</p>
  <h3>Pour réfléchir</h3><ul><li>Quel aléa a coûté le plus cher, à qui, et pourquoi pas pareil ?</li><li>Quels achats étaient des choix, lesquels des obligations ?</li><li>Quel est le crédit le moins cher ? Le plus facile à quitter ?</li><li>Un score plus haut veut-il dire une vie meilleure ?</li></ul>
  <div class="btns"><button class="primary" id="again">Rejouer</button></div></div>`;
  $("#again").onclick = setup;
}
window.addEventListener("DOMContentLoaded", setup);
window.__JEU1 = { get G() { return G; } };
})();
