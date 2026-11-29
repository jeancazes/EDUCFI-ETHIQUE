const D = require("./data.js"), E = require("./engine.js"), B = require("./bots.js");
const N = +process.argv[2] || 1000;
function run(botName) {
  const agg = {};
  for (let s = 1; s <= N; s++) {
    const G = E.G_new(D.PROFILS, D.PROFILS.map(() => B[botName]), s * 7919);
    const res = E.play(G);
    res.forEach((r, i) => {
      const a = agg[r.nom] || (agg[r.nom] = { n: 0, score: 0, ouv: 0, dette: 0, noir: 0, dossier: 0, niv: 0, eq: 0, cout: 0, pat: 0, achetes: 0, debtAny: 0 });
      const p = G.players[i];
      a.n++; a.score += r.score; a.ouv += r.ouverture; a.dette += r.dette; a.niv += r.niveau; a.eq += r.moisEq; a.cout += r.cout; a.pat += r.patrimoine;
      a.noir += p.noir > 0 ? 1 : 0; a.dossier += r.dossier ? 1 : 0; a.achetes += p.logement.type === "proprio" ? 1 : 0;
      a.debtAny += (p.rouge + p.orange + p.noir) > 0 || p.credits.length ? 1 : 0;
    });
  }
  console.log(`\n=== Comportement « ${botName} » (${N} parties) ===`);
  console.log("profil".padEnd(18), "ouv  score  Δ    patr.   dette  niv  mois éq  coût€  %noir %doss %proprio");
  for (const [k, a] of Object.entries(agg)) {
    const f = (x, d = 1) => (x / a.n).toFixed(d);
    console.log(k.padEnd(18), f(a.ouv).padStart(4), f(a.score).padStart(6), (a.score / a.n - a.ouv / a.n).toFixed(1).padStart(5), f(a.pat, 0).padStart(7), f(a.dette, 0).padStart(7), f(a.niv).padStart(4), f(a.eq).padStart(6), f(a.cout, 0).padStart(6), (100 * a.noir / a.n).toFixed(0).padStart(5), (100 * a.dossier / a.n).toFixed(0).padStart(5), (100 * a.achetes / a.n).toFixed(0).padStart(6));
  }
}
["prudent", "moyen", "impulsif"].forEach(run);

// --- placements : usage par produit et gain moyen (profils aisés) ---
function placementsStats(botName) {
  const st = {}; let n = 0;
  for (let s = 1; s <= N; s++) {
    const G = E.G_new(D.PROFILS, D.PROFILS.map(() => B[botName]), s * 7919); E.play(G); n++;
    G.players.filter(p => p.profil.aise).forEach(p => {
      D.PLACEMENTS.forEach(pr => {
        const pl = p.placements.concat(p.placementsFinis).find(x => x.id === pr.id); const a = st[pr.id] || (st[pr.id] = { nom: pr.nom, n: 0, mise: 0, val: 0, perte: 0, tot: 0 });
        a.tot++;
        if (pl) { a.n++; a.mise += pl.mise; a.val += pl.valeur; if (pl.valeur < pl.mise) a.perte++; }
      });
    });
  }
  console.log(`\n--- Placements « ${botName} » (profils aisés, ${N} parties) ---`);
  Object.values(st).forEach(a => console.log(a.nom.padEnd(34), "souscrit", (100 * a.n / a.tot).toFixed(0).padStart(3) + " %", " gain moyen", a.n ? ((a.val - a.mise) / a.n).toFixed(0).padStart(6) + " €" : "     –", " perdants", a.n ? (100 * a.perte / a.n).toFixed(0).padStart(3) + " %" : "  –"));
}
["prudent", "moyen", "impulsif"].forEach(placementsStats);
