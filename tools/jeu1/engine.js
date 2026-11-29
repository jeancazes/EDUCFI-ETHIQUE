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
      newDebt: false, incidentMois: 0, fini: false, moisFaits: 0, achats: [], refus: 0, histo: [], bilans: [], forces: 0, cubesDebut: 0, agioBase: 0, moisRec: {}, manque: 0 };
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
    if (p.profil.variable) { const d = Math.floor(G.r() * 6) + 1; base = d <= 2 ? 1000 : d <= 4 ? 1300 : 1600; }
    return base + p.revenuBonus.reduce((s, x) => s + x.montant, 0);
  }
  function revenuBase(p) { return p.profil.revenu + p.revenuBonus.filter(x => x.mois >= 99).reduce((s, x) => s + x.montant, 0); }

  // L'épargne ne se dépense que par retrait volontaire (le joueur humain retire avant de jouer ; les automates « retirent » en payant)
  const dispo = p => p.billets + (p.bot.usesSavings !== false ? p.epargne : 0);
  function retirer(p, m) { m = Math.max(0, Math.min(m, p.epargne)); p.epargne -= m; p.billets += m; return m; }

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
      p.rouge += rouge; p.noir += noir; if (noir) p.newDebt = true;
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

  // Un mois = 3 cases : loyer/crédits (2), charges (6), salaire + bilan (8)
  function phaseLoyer(p, G, m) {
    p.incidentMois = 0;
    p.cubesDebut = p.rouge + p.orange + p.noir;
    p.agioBase = p.rouge * P.agioRouge + p.orange * P.interetOrange + p.noir * P.penaliteNoir;
    const lg = chargesLogement(p), cr = p.credits.reduce((s, c) => s + c.mens, 0);
    p.credits.forEach(c => { p.coutArgent += Math.max(0, (c.mens * c.n - c.P) / c.n); });
    if (p.immo) p.coutArgent += Math.max(0, (D.mensualite(P.immo.pret, P.immo.mois, P.immo.taux) * P.immo.mois - P.immo.pret) / P.immo.mois);
    p.moisRec = { mois: D.MOIS[m], logement: lg, credits: cr };
    devoir(p, lg + cr);
  }
  // avant le salaire : on paie avec les billets ; ce qui manque est noté « à régler au salaire »
  function devoir(p, montant) { const t = Math.min(p.billets, montant); p.billets -= t; p.manque += montant - t; }
  function phaseCharges(p, G, m) {
    const ch = p.profil.charges, me = p.mensuels.reduce((s, x) => s + x.montant, 0), as = p.assurance ? P.assurancePrime : 0, du = p.durables.reduce((s, x) => s + x.montant, 0);
    Object.assign(p.moisRec, { charges: ch, mensuels: me, assurance: as, durables: du });
    devoir(p, ch + me + as + du);
  }
  function phaseSalaire(p, G, m) {
    const R = revenu(p, G); p.billets += R;
    const agios = p.agioBase; p.coutArgent += agios;
    Object.assign(p.moisRec, { revenu: R, agios, manque: p.manque });
    const du = p.manque + agios; p.manque = 0;
    pay(p, G, du, "Dépenses du mois et agios", false);
    p.bot.finDeMois && p.bot.finDeMois(p, G);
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
    equilibre(p);
    p.moisFaits++;
  }
  // mois équilibré : la dette (cubes) n'a pas augmenté sur le mois et aucun nouveau crédit / impayé
  function equilibre(p) {
    const fin = p.rouge + p.orange + p.noir;
    const eq = !p.newDebt && fin <= p.cubesDebut;
    if (eq) p.moisEq++;
    p.histo.push({ eq, dette: fin });
    p.newDebt = false;
    if (p.noir >= 5) p.dossier = true;
  }
  function processCase(p, G, c, idx) {
    const m = D.moisDeCase(idx);
    if (c.t === "loyer") phaseLoyer(p, G, m); else if (c.t === "charges") phaseCharges(p, G, m); else if (c.t === "salaire") phaseSalaire(p, G, m);
  }
  // impôts et taxes : 1/3 de l'annuel à chaque passage par le Départ (le 3e à l'arrivée)
  function impotsTiers(p) {
    let a = p.profil.impots; if (p.logement.type === "proprio") a += P.taxeFonciere;
    return Math.round(a / 3 / 10) * 10;
  }
  function passeDepart(p, G, idx) {
    const imp = impotsTiers(p); p.dernierImpot = imp;
    pay(p, G, imp, "Impôts et taxes");
    const b = bilan(p); b.tour = Math.round(idx / 40); b.impot = imp; p.bilans.push(b);
  }

  // --- conditions des cartes ---
  function conditionOk(p, si) {
    if (!si) return true;
    if (si.possede && !p.items.has(si.possede)) return false;
    if (si.possedeTous && !si.possedeTous.every(t => p.items.has(t))) return false;
    if (si.logement && !si.logement.includes(p.logement.type)) return false;
    if (si.famille && !p.profil.famille) return false;
    if (si.variable && !p.profil.variable) return false;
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
        if (dispo(p) < prix) return false;
        pay(p, G, prix, t.nom);
      } else if (mode === "epargne") {
        if (p.billets + p.epargne < prix) return false;
        if (p.billets < prix) retirer(p, prix - p.billets);
        pay(p, G, prix, t.nom);
      } else if (mode.startsWith("conso")) {
        const n = +mode.slice(5);
        if (!consoPossible(p, prix, n)) { p.refus++; G.log(p, `Crédit refusé pour ${t.nom}.`); return false; }
        const Pp = ceil100(prix), mens = D.mensualite(Pp, n);
        p.credits.push({ nom: t.nom, P: Pp, mens, n, k: 0 }); p.billets += Pp - prix; p.newDebt = true;
        G.log(p, `${t.nom} à crédit : ${mens} €/mois pendant ${n} mois.`);
      } else if (mode === "decouvert") {
        pay(p, G, prix, t.nom);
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

  // niveau de vie < 2 : on ne peut pas refuser l'achat compulsif (on choisit seulement comment payer)
  function peutRefuser(p) { return p.niveau >= P.niveauResist; }
  function modeForce(p, prix) {
    if (prix <= 0 || dispo(p) >= prix) return "cash";
    if (consoPossible(p, prix, 36)) return "conso36";
    if (!p.dossier && p.orange + Math.ceil(prix / P.cube) <= P.plafondRevolving) return "revolving";
    return "decouvert";
  }
  function tenter(p, G, t, prix) {
    let mode = p.bot.tentation(p, G, t, prix);
    if (mode === "skip" && !peutRefuser(p)) { p.forces++; mode = modeForce(p, prix); G.log(p, `${t.nom} : impossible de résister (niveau de vie < ${P.niveauResist}).`); }
    if (!acheter(p, G, t, prix, mode) && !peutRefuser(p)) acheter(p, G, t, prix, modeForce(p, prix));
  }

  // --- cases ---
  function landing(p, G, c) {
    switch (c.t) {
      case "tentation": { const t = G.decks.tentation.draw(); tenter(p, G, t, t.prix); break; }
      case "soldes": {
        const a = G.decks.tentation.draw(), b = G.decks.tentation.draw(); let done = false;
        for (const t of [a, b]) { const prix = Math.round(t.prix * 0.8 / 10) * 10; const mode = p.bot.tentation(p, G, t, prix); if (mode !== "skip" && acheter(p, G, t, prix, mode)) { done = true; break; } }
        if (!done && p.niveau < P.niveauResist) { const t = a.prix <= b.prix ? a : b; const prix = Math.round(t.prix * 0.8 / 10) * 10; p.forces++; acheter(p, G, t, prix, modeForce(p, prix)); }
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
      case "logement": { const ch = p.bot.logement(p, G); changeLogement(p, G, ch); break; }
    }
  }

  function changeLogement(p, G, ch) {
    if (!ch || ch === "stay" || ch === p.logement.type) return;
    const old = p.logement.type;
    if (ch === "proprio") {
      if (old === "proprio" || p.billets + p.epargne < P.immo.apport + P.immo.notaire) return;
      if (p.billets < P.immo.apport + P.immo.notaire) retirer(p, P.immo.apport + P.immo.notaire - p.billets);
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
      const c = D.CASES[idx % 40];
      if (idx % 40 === 0) { passeDepart(p, G, idx); if (idx >= P.casesTotal) { p.pos = P.casesTotal; p.fini = true; return; } }
      else if (idx >= P.casesTotal) { p.pos = P.casesTotal; p.fini = true; return; }
      processCase(p, G, c, idx);
    }
    p.pos = from + d;
    const c = D.CASES[p.pos % 40];
    if (!["loyer", "charges", "salaire", "depart"].includes(c.t)) landing(p, G, c);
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
    while (G.players.some(p => !p.fini) && guard++ < 2000) for (const p of G.players) if (!p.fini) { tour(G, p); }
    return G.players.map(p => Object.assign({ nom: p.nom, ouverture: ouverture(p.profil) }, bilan(p)));
  }

  const API = { rng, G_new, tour, processCase, passeDepart, impotsTiers, peutRefuser, modeForce, tenter, landing, bilan, ouverture, play, changeLogement, consoPossible, consoMens, acheter, revenu, revenuBase, chargesLogement, conditionOk, applyEffet, pay, ceil100, dispo, retirer };
  if (typeof module !== "undefined") module.exports = API; else root.JEU1_ENGINE = API;
})(typeof window !== "undefined" ? window : globalThis);
