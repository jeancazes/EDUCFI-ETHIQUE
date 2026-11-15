// Moteur du Jeu 1 — mêmes règles que le livret ; utilisé par le simulateur web et le test d'équilibrage
(function (root) {
  const D = (typeof module !== "undefined") ? require("./data.js") : root.JEU1_DATA;
  const P = D.PARAM;

  function rng(seed) { let a = seed >>> 0; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const ceil100 = x => Math.ceil(x / 100) * 100;
  const clone = o => JSON.parse(JSON.stringify(o));

  function shuffle(arr, r) { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  function deck(cards, r) { let d = shuffle(cards, r); return { draw() { if (!d.length) d = shuffle(cards, r); return d.pop(); }, peek(n) { n = n || 1; while (d.length < n) d = shuffle(cards, r).concat(d); return d.slice(-n).reverse(); } }; }

  const NIV_LOG = { heberge: -1, coloc: -1, locataire: 0, hlm: 0, proprio: 1 };

  function newPlayer(profil, bot) {
    return { profil, nom: profil.nom, bot, pos: 0, billets: profil.solde, epargne: profil.epargne, rouge: 0, orange: 0, noir: 0, plafond: profil.plafond,
      niveau: profil.niveau, items: new Set(profil.items), mensuels: [], credits: clone(profil.credits), immo: null,
      logement: Object.assign({}, profil.logement), revenuBonus: [], durables: [], assurance: false, moisEq: 0, coutArgent: 0, dossier: false,
      newDebt: false, incidentMois: 0, fini: false, moisFaits: 0, achats: [], refus: 0, histo: [] };
  }

  function G_new(profils, bots, seed) {
    const r = rng(seed);
    const G = { r, seed, players: profils.map((p, i) => newPlayer(p, bots[i])), decks: {
      tentation: deck(D.TENTATIONS, r), alea: deck(D.ALEAS, r), viepro: deck(D.VIEPRO, r), banque: deck(D.BANQUE, r) },
      turn: 0, logs: [], log(p, msg) { this.logs.push({ p: p.nom, msg }); } };
    return G;
  }

  // --- paiements ---
  function revenu(p, G) {
    let base = p.profil.revenu;
    if (p.profil.variable) { const d = Math.floor(G.r() * 6) + 1; base = d <= 2 ? 1000 : d <= 4 ? 1400 : 1800; }
    return base + p.revenuBonus.reduce((s, x) => s + x.montant, 0);
  }
  function revenuBase(p) { return p.profil.revenu + p.revenuBonus.filter(x => x.mois >= 99).reduce((s, x) => s + x.montant, 0); }

  // règle : on paie avec les billets, puis l'épargne, puis le découvert par tranches de 100 € (on reçoit la monnaie), puis impayé (cube noir)
  function pay(p, G, amount, label, noFees) {
    if (amount <= 0) return;
    let r = amount;
    const take = Math.min(p.billets, r); p.billets -= take; r -= take;
    if (r > 0 && p.epargne > 0 && p.bot.usesSavings !== false) { const t = Math.min(p.epargne, r); p.epargne -= t; r -= t; }
    if (r > 0) {
      const n = Math.ceil(r / P.cube);
      const room = Math.max(0, p.plafond - p.rouge);
      const rouge = Math.min(n, room), noir = n - rouge;
      p.rouge += rouge; p.noir += noir; p.newDebt = true;
      p.billets += n * P.cube - r;
      G.log(p, `${label || "Paiement"} : ${rouge ? rouge + " cube(s) rouge " : ""}${noir ? noir + " cube(s) NOIR (impayé) " : ""}`.trim());
      if (noir && !noFees) {
        const f = Math.min(P.plafondIncident - p.incidentMois, P.fraisIncident * noir);
        if (f > 0) { p.incidentMois += f; p.coutArgent += f; pay(p, G, f, "Frais d'incident", true); }
      }
    }
  }

  function chargesLogement(p) {
    if (p.logement.type === "proprio") return D.mensualite(P.immo.pret, P.immo.mois, P.immo.taux) + P.immo.charges;
    return p.logement.loyer;
  }

  function processFM(p, G) {
    p.incidentMois = 0;
    const agios = p.rouge * P.agioRouge + p.orange * P.interetOrange + p.noir * P.penaliteNoir;
    p.coutArgent += agios;
    const R = revenu(p, G);
    p.billets += R;
    let D_ = agios + chargesLogement(p) + p.profil.charges + p.mensuels.reduce((s, x) => s + x.montant, 0)
      + (p.assurance ? P.assurancePrime : 0) + p.durables.reduce((s, x) => s + x.montant, 0)
      + p.credits.reduce((s, c) => s + c.mens, 0);
    p.credits.forEach(c => { p.coutArgent += Math.max(0, (c.mens * c.n - c.P) / c.n); });
    if (p.immo) p.coutArgent += Math.max(0, (D.mensualite(P.immo.pret, P.immo.mois, P.immo.taux) * P.immo.mois - P.immo.pret) / P.immo.mois);
    p.lastFM = { mois: G.moisNom ? G.moisNom : null, revenu: R, agios, logement: chargesLogement(p), charges: p.profil.charges, mensuels: p.mensuels.reduce((s, x) => s + x.montant, 0),
      assurance: p.assurance ? P.assurancePrime : 0, durables: p.durables.reduce((s, x) => s + x.montant, 0), credits: p.credits.reduce((s, c) => s + c.mens, 0), total: D_ };
    pay(p, G, D_, "Fin de mois", false);
    p.bot.finDeMois && p.bot.finDeMois(p, G);
    // remboursement volontaire : noir, rouge, orange
    const reserve = p.bot.reserve ?? 200;
    const rep = p.bot.rembourse !== false;
    while (rep && p.billets >= P.cube + reserve && (p.noir || p.rouge || p.orange)) {
      if (p.noir) p.noir--; else if (p.rouge) p.rouge--; else p.orange--;
      p.billets -= P.cube;
    }
    p.credits.forEach(c => c.k++);
    p.credits = p.credits.filter(c => c.k < c.n);
    if (p.immo) p.immo.k++;
    p.revenuBonus.forEach(x => { if (x.mois < 99) x.mois--; }); p.revenuBonus = p.revenuBonus.filter(x => x.mois > 0);
    p.durables.forEach(x => x.mois--); p.durables = p.durables.filter(x => x.mois > 0);
    if (!p.newDebt) p.moisEq++;
    p.histo.push({ eq: !p.newDebt, dette: p.rouge + p.orange + p.noir });
    p.newDebt = false;
    if (p.noir >= 5) p.dossier = true;
    p.moisFaits++;
  }

  // --- conditions des cartes ---
  function conditionOk(p, si) {
    if (!si) return true;
    if (si.possede && !p.items.has(si.possede)) return false;
    if (si.possedeTous && !si.possedeTous.every(t => p.items.has(t))) return false;
    if (si.logement && !si.logement.includes(p.logement.type)) return false;
    if (si.famille && !p.profil.famille) return false;
    if (si.revenuMax && revenuBase(p) > si.revenuMax) return false;
    return true;
  }

  function applyEffet(p, G, c, label) {
    if (!conditionOk(p, c.si)) { G.log(p, `${c.titre} : sans effet pour toi.`); return false; }
    if (c.cout) { let cout = c.cout; if (c.assurable && p.assurance) cout = Math.min(cout, P.assuranceFranchise); pay(p, G, cout, c.titre); }
    if (c.gain) p.billets += c.gain;
    if (c.niveau) p.niveau = Math.max(0, Math.min(P.niveauMax, p.niveau + c.niveau));
    if (c.durable) p.durables.push(Object.assign({}, c.durable));
    if (c.revenu) p.revenuBonus.push(Object.assign({}, c.revenu));
    return true;
  }

  // --- achats ---
  function consoAccepte(p, prix) {
    if (p.noir > 0 || p.dossier) return false;
    const mensExist = p.credits.reduce((s, c) => s + c.mens, 0) + (p.immo ? D.mensualite(P.immo.pret, P.immo.mois, P.immo.taux) : 0);
    return true && mensExist <= P.tauxEndettementMax * revenuBase(p);
  }
  function consoMens(p, prix, n) { return D.mensualite(ceil100(prix), n); }
  function consoPossible(p, prix, n) {
    if (prix < P.creditMin) return false;
    const mensExist = p.credits.reduce((s, c) => s + c.mens, 0) + (p.immo ? D.mensualite(P.immo.pret, P.immo.mois, P.immo.taux) : 0);
    return p.noir === 0 && !p.dossier && (mensExist + consoMens(p, prix, n)) <= P.tauxEndettementMax * revenuBase(p);
  }

  function acheter(p, G, t, prix, mode) {
    if (mode === "skip") return false;
    if (t.prix > 0 || prix > 0) {
      if (mode === "cash") {
        if (p.billets + p.epargne < prix) return false;
        pay(p, G, prix, t.nom);
      } else if (mode.startsWith("conso")) {
        const n = +mode.slice(5);
        if (!consoPossible(p, prix, n)) { p.refus++; G.log(p, `Crédit refusé pour ${t.nom}.`); return false; }
        const Pp = ceil100(prix), mens = D.mensualite(Pp, n);
        p.credits.push({ nom: t.nom, P: Pp, mens, n, k: 0 }); p.billets += Pp - prix; p.newDebt = true;
        G.log(p, `${t.nom} à crédit : ${mens} €/mois pendant ${n} mois.`);
      } else if (mode === "revolving") {
        const cubes = Math.ceil(prix / P.cube);
        if (p.orange + cubes > P.plafondRevolving || p.dossier) { p.refus++; return false; }
        p.orange += cubes; p.billets += cubes * P.cube - prix; p.newDebt = true;
        G.log(p, `${t.nom} en revolving : ${cubes} cube(s) orange.`);
      }
    }
    if (t.mensuel) p.mensuels.push({ nom: t.nom, montant: t.mensuel, abo: t.prix === 0 });
    if (t.pro) p.items.add(t.pro);
    p.niveau = Math.max(0, Math.min(P.niveauMax, p.niveau + (t.niveau || 0)));
    p.achats.push({ nom: t.nom, mode, prix });
    return true;
  }

  // --- cases ---
  function landing(p, G, c) {
    switch (c.t) {
      case "tentation": { const t = G.decks.tentation.draw(); const mode = p.bot.tentation(p, G, t, t.prix); acheter(p, G, t, t.prix, mode); break; }
      case "soldes": {
        const a = G.decks.tentation.draw(), b = G.decks.tentation.draw();
        for (const t of [a, b]) { const prix = Math.round(t.prix * 0.8 / 10) * 10; const mode = p.bot.tentation(p, G, t, prix); if (mode !== "skip" && acheter(p, G, t, prix, mode)) break; }
        break; }
      case "alea": applyEffet(p, G, G.decks.alea.draw()); break;
      case "viepro": applyEffet(p, G, G.decks.viepro.draw()); break;
      case "banque": {
        const c2 = G.decks.banque.draw();
        if (c2.offre) {
          if (c2.offre === "revolving") { const n = p.bot.wantRevolving ? p.bot.wantRevolving(p, c2.max) : 0; const k = Math.min(n, c2.max, P.plafondRevolving - p.orange); if (k > 0 && !p.dossier) { p.orange += k; p.billets += k * P.cube; p.newDebt = true; } }
          else if (c2.offre === "interets") p.billets += Math.floor(p.epargne / 1000) * 17;
          else if (c2.offre === "plafond") { p.plafond += 2; }
          else if (c2.offre === "geste") { if (p.noir > 0) { p.noir--; pay(p, G, 20, "Geste commercial"); p.coutArgent += 20; } }
          else if (c2.offre === "regroupement") {
            const cubes = p.rouge + p.orange + p.noir;
            if (cubes >= 3 && p.bot.regroupe && p.bot.regroupe(p) && !p.dossier) {
              const Pp = ceil100(cubes * P.cube * 1.1), mens = D.mensualite(Pp, 36);
              p.rouge = p.orange = p.noir = 0; p.credits.push({ nom: "Regroupement de crédits", P: Pp, mens, n: 36, k: 0 }); p.newDebt = true;
            }
          }
        } else if (c2.siRouge) { if (p.rouge > 0) { pay(p, G, c2.cout, c2.titre); p.coutArgent += c2.cout; } }
        else applyEffet(p, G, c2);
        break; }
      case "banquier": { if (p.rouge + p.orange + p.noir >= 4) { pay(p, G, 30, "Entretien à la banque"); p.coutArgent += 30; } break; }
      case "conges": { if (p.noir === 0) p.niveau = Math.min(P.niveauMax, p.niveau + 1); break; }
      case "assurance": { p.assurance = p.bot.assurance(p); break; }
      case "epargne": { const v = p.bot.epargne(p); if (v > 0 && v <= p.billets) { p.billets -= v; p.epargne += v; } break; }
      case "impots": {
        const rb = revenuBase(p); let imp = 0; for (const [mx, v] of P.impots) { if (rb <= mx) { imp = v; break; } }
        if (p.logement.type === "proprio") imp += 250;
        pay(p, G, imp, "Impôts et taxes"); break; }
      case "logement": { const ch = p.bot.logement(p, G); changeLogement(p, G, ch); break; }
    }
  }

  function changeLogement(p, G, ch) {
    if (!ch || ch === "stay" || ch === p.logement.type) return;
    const old = p.logement.type;
    if (ch === "proprio") {
      if (old === "proprio" || p.billets + p.epargne < P.immo.apport + P.immo.notaire) return;
      const mens = D.mensualite(P.immo.pret, P.immo.mois, P.immo.taux);
      const exist = p.credits.reduce((s, c) => s + c.mens, 0);
      if (p.noir > 0 || p.dossier || exist + mens + P.immo.charges > P.tauxEndettementMax * revenuBase(p) * 1.0) { p.refus++; return; }
      pay(p, G, P.immo.apport + P.immo.notaire, "Achat du T2");
      p.immo = { k: 0 }; p.logement = { type: "proprio", loyer: 0 }; p.niveau += NIV_LOG.proprio - NIV_LOG[old]; p.newDebt = true;
      return;
    }
    if (old === "proprio") return; // vendre : hors du jeu
    let loyer = ch === "coloc" ? P.loyerColoc : ch === "hlm" ? P.loyerHLM : P.loyerT2;
    if (ch === "hlm") { if (revenuBase(p) > P.hlmRevenuMax) return; const d = Math.floor(G.r() * 6) + 1; if (d < 5) return; }
    pay(p, G, P.demenagement, "Déménagement");
    p.logement = { type: ch, loyer }; p.niveau = Math.max(0, Math.min(P.niveauMax, p.niveau + NIV_LOG[ch] - NIV_LOG[old]));
  }

  function tour(G, p) {
    const d = Math.floor(G.r() * 6) + 1;
    const from = p.pos;
    for (let i = 1; i <= d; i++) {
      const idx = from + i;
      if (idx >= 40) { p.pos = 40; p.fini = true; return; }
      const c = D.CASES[idx];
      if (c.t === "fm") processFM(p, G);
    }
    p.pos = from + d;
    const c = D.CASES[p.pos];
    if (c.t !== "fm") landing(p, G, c);
  }

  function bilan(p) {
    const immoValeur = p.logement.type === "proprio" ? P.immo.prix : 0;
    const immoDette = p.immo ? D.capitalRestant(P.immo.pret, P.immo.mois, p.immo.k, P.immo.taux) : 0;
    const dettesCredits = p.credits.reduce((s, c) => s + D.capitalRestant(c.P, c.n, c.k), 0);
    const cubes = (p.rouge + p.orange + p.noir) * P.cube;
    const patrimoine = p.billets + p.epargne + immoValeur - immoDette - dettesCredits - cubes;
    const score = patrimoine / P.scoreDiv + p.niveau + p.moisEq - (p.dossier ? P.malusDossier : 0);
    return { patrimoine, niveau: p.niveau, moisEq: p.moisEq, cout: Math.round(p.coutArgent), dette: cubes + dettesCredits + immoDette, score: Math.round(score * 10) / 10, dossier: p.dossier };
  }
  function ouverture(profil) {
    const dette = profil.credits.reduce((s, c) => s + D.capitalRestant(c.P, c.n, c.k), 0);
    const pat = profil.solde + profil.epargne - dette;
    return Math.round((pat / P.scoreDiv + profil.niveau) * 10) / 10;
  }

  function play(G) {
    let guard = 0;
    while (G.players.some(p => !p.fini) && guard++ < 1000) for (const p of G.players) if (!p.fini) { tour(G, p); }
    return G.players.map(p => Object.assign({ nom: p.nom, ouverture: ouverture(p.profil) }, bilan(p)));
  }

  const API = { rng, G_new, tour, processFM, landing, bilan, ouverture, play, changeLogement, consoPossible, consoMens, acheter, revenu, revenuBase, chargesLogement, conditionOk, applyEffet, pay, ceil100 };
  if (typeof module !== "undefined") module.exports = API; else root.JEU1_ENGINE = API;
})(typeof window !== "undefined" ? window : globalThis);
