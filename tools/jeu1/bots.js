// Joueurs automatiques (3 comportements) pour tester l'équilibrage et jouer seul dans le simulateur
(function (root) {
  const D = (typeof module !== "undefined") ? require("./data.js") : root.JEU1_DATA;
  const E = (typeof module !== "undefined") ? require("./engine.js") : root.JEU1_ENGINE;
  const P = D.PARAM;
  const reste = p => E.revenuBase(p) - p.profil.charges - E.chargesLogement(p) - p.mensuels.reduce((s, x) => s + x.montant, 0) - p.credits.reduce((s, c) => s + c.mens, 0);
  const liquide = p => p.billets + p.epargne;
  const utile = (p, t) => (t.pro && !p.items.has(t.pro)) ? 2 : (t.niveau > 0 ? 1 : 0);

  // placement : retourne la mise (0 = refuse). marge = liquidités à garder après le placement
  const placer = (marge, accepte) => (p, G, prod) => {
    const mise = prod.libre ? accepte(prod, G) : (accepte(prod, G) ? prod.mise : 0);
    if (!mise) return 0;
    return (liquide(p) - mise - (prod.frais || 0) >= marge) ? mise : 0;
  };
  const prudent = {
    nom: "prudent", reserve: 400, usesSavings: true,
    tentation(p, G, t, prix) {
      if (!(t.pro && !p.items.has(t.pro))) { if (t.mensuel || prix > 200) return "skip"; }
      if (t.pro && p.items.has(t.pro)) return "skip";
      if (liquide(p) - prix >= Math.max(600, 2 * Math.max(reste(p), 0))) return "cash";
      return "skip";
    },
    assurance: p => p.billets + p.epargne > 300,
    epargne: p => Math.max(0, Math.floor((p.billets - 300) / 100) * 100),
    placement: placer(1500, (prod, G) => prod.libre ? 0 : prod.risque <= 1 && (!prod.frais || G.r() < 0.5)),
    logement: p => "stay", wantRevolving: () => 0, regroupe: p => true,
    paiement: () => null,
    finDeMois(p) { if (p.rouge + p.noir + p.orange > 0) p.mensuels = p.mensuels.filter(m => !m.abo); }
  };
  const moyen = {
    nom: "moyen", reserve: 200, usesSavings: true,
    tentation(p, G, t, prix) {
      const u = utile(p, t); if (!u) return "skip";
      if (t.pro && p.items.has(t.pro)) return "skip";
      if (liquide(p) - prix >= 200) return "cash";
      const n = prix >= 1500 ? 36 : 24;
      if (prix >= 500 && E.consoPossible(p, prix, n) && (u === 2 || G.r() < 0.35)) return "conso" + n;
      if (prix <= 400 && G.r() < 0.25) return "revolving";
      return "skip";
    },
    placement: placer(800, (prod, G) => prod.arnaque ? (G.r() < 0.1 ? 500 : 0) : prod.libre ? (G.r() < 0.15 ? 500 : 0) : prod.risque <= 2 || (prod.risque === 3 && G.r() < 0.4) || (prod.frais && G.r() < 0.7)),
    assurance: p => p.billets + p.epargne > 150,
    epargne: p => Math.max(0, Math.floor((p.billets - 500) / 100) * 100),
    logement(p, G) { if (p.logement.type === "locataire" && p.profil.revenu <= 2800 && G.r() < 0.3) return "hlm"; if (p.profil.id === "lefevre" && p.logement.type !== "proprio" && G.r() < 0.5) return "proprio"; return "stay"; },
    wantRevolving: (p, max) => (p.rouge >= p.plafond ? 2 : 0), regroupe: p => p.rouge + p.orange + p.noir >= 4,
    paiement: (p, r) => (r >= 500 && E.consoPossible(p, r, 24)) ? "conso24" : null
  };
  const impulsif = {
    nom: "impulsif", reserve: 100, usesSavings: false, rembourse: true,
    tentation(p, G, t, prix) {
      if (t.pro && p.items.has(t.pro) && t.niveau === 0) return "skip";
      if (p.billets >= prix) return "cash";
      if (prix >= 300 && E.consoPossible(p, prix, 36)) return "conso36";
      if (E.consoPossible(p, prix, 24)) return "conso24";
      if (prix <= 900) return "revolving";
      return "skip";
    },
    placement: placer(300, prod => prod.libre ? 1000 : true),
    assurance: p => false, epargne: p => 0, logement: p => "stay",
    wantRevolving: (p, max) => max, regroupe: p => false,
    paiement: (p, r) => (r <= 800 && p.orange < P.plafondRevolving) ? "revolving" : (E.consoPossible(p, r, 24) ? "conso24" : null)
  };
  const BOTS = { prudent, moyen, impulsif };
  if (typeof module !== "undefined") module.exports = BOTS; else root.JEU1_BOTS = BOTS;
})(typeof window !== "undefined" ? window : globalThis);
