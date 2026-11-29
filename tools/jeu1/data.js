// Données du Jeu 1 « Mêmes aléas, pas les mêmes vies » — source unique (PDF, simulateur, tests)
const MOIS = ["Janvier","Février","Mars","Avril","Mai","Juin","Juillet","Août","Septembre","Octobre","Novembre","Décembre"];

// 40 cases = 4 côtés de 10 cases : chaque côté = 1 mois. Un tour de plateau = 4 mois ; la partie dure 3 tours (= 12 mois).
// Dans chaque côté : case 2 = loyer/crédits, case 6 = charges, case 8 = salaire + bilan du mois.
const CASES = (() => {
  const c = new Array(40).fill(null);
  const set = (i, t, extra) => c[i] = Object.assign({ t }, extra || {});
  set(0, "depart"); set(10, "banquier"); set(20, "conges"); set(30, "soldes");
  for (let s = 0; s < 4; s++) { set(10 * s + 2, "loyer", { cote: s }); set(10 * s + 6, "charges", { cote: s }); set(10 * s + 8, "salaire", { cote: s }); }
  [1,5,11,17,21,27].forEach(i => set(i, "tentation"));
  [3,19,25,29,34,35,39].forEach(i => set(i, "alea"));
  [4,15,23,33].forEach(i => set(i, "viepro"));
  [7,31].forEach(i => set(i, "banque"));
  [13,37].forEach(i => set(i, "logement"));
  set(14, "assurance"); set(9, "epargne"); set(24, "epargne");
  return c;
})();
// mois (0..11) correspondant à une case de la partie (0..119)
const moisDeCase = i => Math.floor(i / 10);

// Paramètres économiques (taux de jeu : découvert et revolving ≈ 2,5 à 3 × le réel pour que l'effet se voie en 1 an)
const PARAM = {
  cube: 100,
  agioRouge: 5,        // € par cube rouge et par mois
  interetOrange: 4,    // € par cube orange (revolving) et par mois
  penaliteNoir: 15,    // € par cube noir (impayé) et par mois
  fraisIncident: 10,   // € par cube noir créé (plafond 80 / mois)
  plafondIncident: 80,
  plafondRevolving: 8, // cubes
  tauxConsoAnnuel: 0.12, // TAEG du crédit conso amortissable (jeu)
  creditMin: 300,
  tauxEndettementMax: 0.35,
  assurancePrime: 25, assuranceFranchise: 50,
  demenagement: 100,
  immo: { prix: 100000, apport: 10000, notaire: 7000, pret: 90000, taux: 0.038, mois: 240, charges: 150, taxeAnnuelle: 0 },
  loyerT2: 750, loyerColoc: 350, loyerHLM: 450, hlmRevenuMax: 2800,
  interetEpargne: 0.017,
  tours: 3, casesTotal: 120,   // 3 tours de plateau = 12 mois ; impôts et taxes : 1/3 à chaque passage par le Départ
  niveauResist: 2,             // niveau de vie < 2 : on ne peut pas refuser une tentation
  taxeFonciere: 250,           // par an, propriétaires
  niveauMax: 12,
  scoreDiv: 500,
  malusDossier: 5
};

const PROFILS = [
  { id:"ines", solde:425, nom:"Inès", age:21, titre:"Alternante en commerce", famille:false, revenu:850, logement:{type:"heberge", loyer:0}, charges:680, epargne:300, plafond:1, niveau:2, items:["telephone"], credits:[], variable:false,
    texte:"Hébergée chez ses parents. Revenu d'alternance, peu de marge." },
  { id:"samia", solde:750, nom:"Samia", age:26, titre:"Aide-soignante, CDI", famille:false, revenu:1500, logement:{type:"locataire", loyer:520}, charges:900, epargne:600, plafond:3, niveau:3, items:["telephone","tenue"], credits:[], variable:false,
    texte:"Locataire d'un studio. Salaire stable mais serré." },
  { id:"karim", solde:650, nom:"Karim", age:34, titre:"Livreur indépendant", famille:false, revenu:1300, logement:{type:"coloc", loyer:350}, charges:840, epargne:300, plafond:2, niveau:2, items:["telephone","vehicule"], credits:[], variable:true,
    texte:"En colocation. Revenu variable : on lance un dé à chaque case Salaire (1-2 : 1 000 € ; 3-4 : 1 300 € ; 5-6 : 1 600 €)." },
  { id:"durand", solde:1200, nom:"Famille Durand", age:40, titre:"2 adultes, 2 enfants", famille:true, revenu:2400, logement:{type:"hlm", loyer:480}, charges:1740, epargne:2500, plafond:3, niveau:3, items:["telephone","vehicule"],
    credits:[{ nom:"Crédit auto en cours", P:1500, mens:150, n:10, k:0, interets:0 }], variable:false,
    texte:"Logement social. Un crédit auto est déjà en cours (10 mensualités restantes)." },
  { id:"nadia", solde:1450, nom:"Nadia et Tom", age:35, titre:"Couple, 1 enfant", famille:true, revenu:2900, logement:{type:"locataire", loyer:750}, charges:1900, epargne:3000, plafond:5, niveau:4, items:["telephone","vehicule","ordinateur"], credits:[], variable:false,
    texte:"Locataires d'un T2. Un peu d'épargne, mais les enfants coûtent." },
  { id:"lefevre", solde:2250, nom:"Famille Lefèvre", age:42, titre:"Cadres, 1 enfant", famille:true, revenu:4500, logement:{type:"locataire", loyer:1000}, charges:2400, epargne:18000, plafond:10, niveau:6, items:["telephone","vehicule","ordinateur","tenue"], credits:[], variable:false,
    texte:"Locataires en ville, bons revenus et épargne : acheter est possible." }
];

// Tentations : prix en €, niveau = marqueur de niveau de vie, pro = ouvre des opportunités
const TENTATIONS = [
  { id:"t01", nom:"Smartphone dernier cri", prix:800, niveau:1, pro:"telephone", slogan:"Tout le monde l'a." },
  { id:"t02", nom:"Smartphone reconditionné", prix:300, niveau:0, pro:"telephone", slogan:"Fait la même chose." },
  { id:"t03", nom:"Télé 4K 55 pouces", prix:700, niveau:1, slogan:"Le salon devient un cinéma." },
  { id:"t04", nom:"Abonnement streaming (3 plateformes)", prix:0, mensuel:30, niveau:1, slogan:"Résiliable à tout moment…" },
  { id:"t05", nom:"Voiture d'occasion", prix:6000, mensuel:120, niveau:2, pro:"vehicule", slogan:"Assurance, carburant, entretien en plus." },
  { id:"t06", nom:"Scooter", prix:2000, mensuel:40, niveau:1, pro:"vehicule", slogan:"Pratique pour aller travailler." },
  { id:"t07", nom:"Vélo électrique", prix:1200, niveau:1, pro:"vehicule", slogan:"Économise le carburant." },
  { id:"t08", nom:"Vêtements de marque", prix:150, niveau:1, slogan:"On te remarque." },
  { id:"t09", nom:"Tenue pour entretien", prix:120, niveau:0, pro:"tenue", slogan:"Première impression." },
  { id:"t10", nom:"Console de jeux", prix:500, niveau:1, slogan:"Les jeux sortent tous les mois." },
  { id:"t11", nom:"Ordinateur portable", prix:900, niveau:1, pro:"ordinateur", slogan:"Études, travail, loisirs." },
  { id:"t12", nom:"Abonnement salle de sport", prix:0, mensuel:35, niveau:1, slogan:"Engagement 12 mois." },
  { id:"t13", nom:"Week-end à deux", prix:400, niveau:1, slogan:"Tu le mérites." },
  { id:"t14", nom:"Sneakers édition limitée", prix:220, niveau:1, slogan:"Stock presque épuisé !" },
  { id:"t15", nom:"Montre connectée", prix:300, niveau:1, slogan:"Suis ta forme et tes notifs." },
  { id:"t16", nom:"Canapé neuf", prix:900, niveau:1, slogan:"Livré chez toi demain." },
  { id:"t17", nom:"Vacances au soleil", prix:1200, niveau:2, slogan:"Une semaine, tout compris." },
  { id:"t18", nom:"Formation en ligne certifiante", prix:300, niveau:0, pro:"diplome", slogan:"Un diplôme de plus." },
  { id:"t19", nom:"Livraison de repas (abonnement)", prix:0, mensuel:20, niveau:1, slogan:"Plus le temps de cuisiner." },
  { id:"t20", nom:"Restaurant entre amis", prix:60, niveau:1, slogan:"Ça se fait." },
  { id:"t21", nom:"Robot cuiseur", prix:600, niveau:1, slogan:"Paiement en 3 fois possible." },
  { id:"t22", nom:"Casque audio premium", prix:300, niveau:1, slogan:"Le son comme au concert." },
  { id:"t23", nom:"Trottinette électrique", prix:500, niveau:1, slogan:"Dernière du magasin." },
  { id:"t24", nom:"Salon de coiffure et soins", prix:80, niveau:1, slogan:"Se sentir bien." },
  { id:"t25", nom:"Montre de luxe", prix:3500, niveau:1, slogan:"Un investissement, paraît-il.", statut:true },
  { id:"t26", nom:"Voyage en première classe", prix:3000, niveau:2, slogan:"Les enfants s'en souviendront.", statut:true },
  { id:"t27", nom:"SUV neuf", prix:14000, mensuel:180, niveau:2, pro:"vehicule", slogan:"Le plus grand de la rue.", statut:true }
];

// Aléas : cout (assurable = réduit à la franchise), gain, niveau, durable {nom, montant (+ = charge, − = économie), mois}, revenu {montant, mois}, si {possede, logement, famille, revenuMax}
const ALEAS = [
  { id:"a01", titre:"Panne de lave-linge", texte:"Réparation ou rachat.", cout:490, assurable:true, note:"Avoir 500 € de côté, ça change quoi ?" },
  { id:"a02", titre:"Rage de dents", texte:"Soins dentaires.", cout:250, assurable:true, note:"Certains soins sont reportés." },
  { id:"a03", titre:"Amende de stationnement", texte:"Tu as oublié de payer.", cout:90 },
  { id:"a04", titre:"Panne de voiture", texte:"Si tu as un véhicule : garage.", si:{possede:"vehicule"}, cout:630, assurable:true, note:"Et sans voiture, comment on va travailler ?" },
  { id:"a05", titre:"Facture d'énergie rectificative", texte:"Régularisation annuelle.", cout:170 },
  { id:"a06", titre:"Hausse du prix de l'énergie", texte:"Chaque mois (case Charges), +30 € pendant 6 mois.", durable:{nom:"Hausse énergie", montant:30, mois:6}, note:"Tous les ménages ne la ressentent pas pareil." },
  { id:"a07", titre:"Loyer révisé", texte:"Si tu es locataire : +20 € par mois, 12 mois.", si:{logement:["locataire","hlm","coloc"]}, durable:{nom:"Loyer révisé", montant:20, mois:12} },
  { id:"a08", titre:"Cadeau de la famille", texte:"Un coup de pouce.", gain:100 },
  { id:"a09", titre:"Remboursement de mutuelle", texte:"Dossier traité.", gain:60 },
  { id:"a10", titre:"Vente d'occasion", texte:"Tu revends des objets.", gain:120, note:"Revendre : encore faut-il avoir de quoi vendre." },
  { id:"a11", titre:"Écran de téléphone cassé", texte:"Si tu as un téléphone.", si:{possede:"telephone"}, cout:350, assurable:true },
  { id:"a12", titre:"Rentrée scolaire", texte:"Si tu as des enfants : fournitures et cantine.", si:{famille:true}, cout:350 },
  { id:"a13", titre:"Anniversaire d'un ami", texte:"Cadeau et sortie : +1 niveau de vie.", cout:50, niveau:1, note:"Dire non, c'est aussi un coût social." },
  { id:"a14", titre:"Contrôle technique et assurance", texte:"Si tu as un véhicule.", si:{possede:"vehicule"}, cout:420 },
  { id:"a15", titre:"Travaux imprévus", texte:"Si tu es propriétaire.", si:{logement:["proprio"]}, cout:1680, assurable:true },
  { id:"a16", titre:"Aide au logement à réclamer", texte:"Si ton revenu est ≤ 2 000 € : tu touches 150 €, mais les démarches pèsent : niveau de vie −1.", si:{revenuMax:2000}, gain:150, niveau:-1, note:"Encore faut-il connaître ses droits… et avoir le temps." },
  { id:"a17", titre:"Trop-perçu remboursé", texte:"Une erreur en ta faveur.", gain:80 },
  { id:"a18", titre:"Portefeuille perdu", texte:"Refaire les papiers, carte bloquée.", cout:140 },
  { id:"a19", titre:"Faux conseiller bancaire", texte:"Tu valides un virement frauduleux.", cout:560, note:"Rembourse-t-on toujours ? Qui doit prouver quoi ?" },
  { id:"a20", titre:"Mariage d'un cousin", texte:"Tenue, cadeau, trajet : +1 niveau de vie.", cout:210, niveau:1 },
  { id:"a21", titre:"Panne du chauffe-eau", texte:"Si tu es propriétaire.", si:{logement:["proprio"]}, cout:840, assurable:true },
  { id:"a22", titre:"Vélo ou trottinette volé", texte:"Si tu as un véhicule : tu en rachètes un petit.", si:{possede:"vehicule"}, cout:170, assurable:true },
  { id:"a23", titre:"Héritage d'une grand-tante", texte:"Un coup de chance.", gain:1000, note:"Une chance qui ne tombe pas sur tout le monde." },
  { id:"a24", titre:"Cadeaux de Noël des enfants", texte:"Si tu as des enfants.", si:{famille:true}, cout:280, note:"La pression sociale aussi coûte." },
  { id:"a25", titre:"Hausse du prix des courses", texte:"Chaque mois (case Charges), +30 € pendant 12 mois.", durable:{nom:"Hausse des courses", montant:30, mois:12}, note:"Les prix montent-ils au même rythme que les revenus ?" },
  { id:"a26", titre:"Mutuelle plus chère", texte:"Chaque mois (case Charges), +25 € pendant 12 mois.", durable:{nom:"Mutuelle", montant:25, mois:12} },
  { id:"a27", titre:"Client qui ne paie pas", texte:"Si ton revenu est variable : −400 €.", si:{variable:true}, cout:400, note:"Qui supporte le risque quand on est indépendant ?" },
  { id:"a28", titre:"Séparation : frais de garde", texte:"Si tu as des enfants : +120 € par mois pendant 6 mois.", si:{famille:true}, durable:{nom:"Frais de garde", montant:120, mois:6} },
  { id:"a29", titre:"Frais d'huissier", texte:"Une facture oubliée a été relancée : −220 €.", cout:220, note:"Une petite dette peut grossir vite." },
  { id:"a30", titre:"Lunettes et dentiste mal remboursés", texte:"Le reste à charge.", cout:380, assurable:true },
  { id:"a31", titre:"Hospitalisation : reste à charge", texte:"Forfaits et dépassements.", cout:260, assurable:true },
  { id:"a32", titre:"Paperasse administrative", texte:"Dossier à refaire, pièces manquantes, attente : niveau de vie −1.", niveau:-1, note:"Le temps est aussi une ressource." },
  { id:"a33", titre:"Prime d'activité à demander", texte:"Si ton revenu est ≤ 2 200 € : tu touches 200 €, mais le dossier est long : niveau de vie −1.", si:{revenuMax:2200}, gain:200, niveau:-1, note:"Beaucoup de personnes n'y recourent pas." },
  { id:"a34", titre:"Loyer qui augmente", texte:"Si tu es locataire : +40 € par mois pendant 12 mois.", si:{logement:["locataire"]}, durable:{nom:"Loyer augmenté", montant:40, mois:12} },
  { id:"a35", titre:"École privée pour les enfants", texte:"+150 € par mois pendant 12 mois. Niveau de vie +1.", si:{statut:true}, durable:{nom:"École privée", montant:150, mois:12}, niveau:1, note:"Une charge qu'on ne peut pas arrêter en cours d'année." },
  { id:"a36", titre:"Deuxième voiture en leasing", texte:"+200 € par mois pendant 12 mois. Niveau de vie +1.", si:{statut:true}, durable:{nom:"Leasing", montant:200, mois:12}, niveau:1, note:"Quand les charges fixes montent, la marge se réduit." },
  { id:"a37", titre:"Soirée entre voisins", texte:"Tenue, cadeau, restaurant : −300 €. Niveau de vie +1.", si:{statut:true}, cout:300, niveau:1, note:"Il faut « tenir son rang »." },
  { id:"a38", titre:"Redressement fiscal", texte:"Déclaration incomplète, régularisation de −600 €.", si:{aise:true}, cout:600, note:"Plus on a de revenus et de biens, plus la déclaration se complique." }
];

// Vie pro et famille : les cartes de temps, de travail, de statut
const VIEPRO = [
  { id:"v01", titre:"RTT : du temps à la maison", texte:"Tu souffles. Niveau de vie +1.", niveau:1 },
  { id:"v02", titre:"Passage à mi-temps : plus de temps en famille", texte:"Niveau +2, mais revenu −300 € pendant 4 mois.", niveau:2, revenu:{montant:-300, mois:4} },
  { id:"v03", titre:"Encore des heures supp'", texte:"+400 € mais tu rentres tard. Niveau −1.", gain:400, niveau:-1, note:"Gagner plus ou vivre mieux ?" },
  { id:"v04", titre:"Week-end travaillé", texte:"+250 €. Niveau −1.", gain:250, niveau:-1 },
  { id:"v05", titre:"Entretien d'embauche", texte:"Il faut un téléphone ET une tenue : sinon, c'est raté. Si oui : revenu +250 € par mois (définitif).", si:{possedeTous:["telephone","tenue"]}, revenu:{montant:250, mois:99}, note:"Pour avoir le travail, il fallait d'abord dépenser." },
  { id:"v06", titre:"Promotion", texte:"Il faut un ordinateur. Si oui : revenu +200 € par mois et niveau +1.", si:{possede:"ordinateur"}, revenu:{montant:200, mois:99}, niveau:1 },
  { id:"v07", titre:"Mission loin du domicile", texte:"Il faut un véhicule. Si oui : +300 € d'indemnités.", si:{possede:"vehicule"}, gain:300, note:"Sans véhicule, la mission est donnée à un autre." },
  { id:"v08", titre:"Évolution grâce au diplôme", texte:"Il faut une formation certifiante. Si oui : revenu +150 € par mois.", si:{possede:"diplome"}, revenu:{montant:150, mois:99} },
  { id:"v09", titre:"Arrêt maladie", texte:"Revenu −400 € pendant 2 mois. Niveau −1.", niveau:-1, revenu:{montant:-400, mois:2} },
  { id:"v10", titre:"Chômage partiel", texte:"Revenu −300 € pendant 3 mois.", revenu:{montant:-300, mois:3}, note:"Qui a de l'épargne pour amortir ?" },
  { id:"v11", titre:"Prime exceptionnelle", texte:"+300 €.", gain:300 },
  { id:"v12", titre:"Télétravail", texte:"Moins de transports : tes charges baissent de 50 € par mois pendant 4 mois.", durable:{nom:"Télétravail", montant:-50, mois:4} },
  { id:"v13", titre:"Fatigue accumulée", texte:"Niveau de vie −1.", niveau:-1 },
  { id:"v14", titre:"Journée avec les enfants et les amis", texte:"Gratuit et précieux. Niveau +1.", niveau:1 },
  { id:"v15", titre:"Congé parental ou temps libre", texte:"Niveau +1. Revenu −150 € pendant 3 mois.", niveau:1, revenu:{montant:-150, mois:3} },
  { id:"v16", titre:"Contrat non renouvelé", texte:"Revenu −400 € pendant 3 mois. Niveau −1.", niveau:-1, revenu:{montant:-400, mois:3}, note:"Qui a de l'épargne pour attendre ?" },
  { id:"v17", titre:"Temps partiel subi", texte:"Ton employeur réduit tes heures : revenu −500 € pendant 3 mois.", revenu:{montant:-500, mois:3}, note:"Du temps libre… qu'on n'a pas choisi." },
  { id:"v18", titre:"Burn-out", texte:"Arrêt de travail. Revenu −600 € pendant 2 mois. Niveau de vie −2.", si:{aise:true}, niveau:-2, revenu:{montant:-600, mois:2}, note:"L'argent n'achète pas la santé." },
  { id:"v19", titre:"Charge mentale", texte:"École, impôts, placements, travaux… tout gérer. Niveau de vie −1.", si:{aise:true}, niveau:-1, note:"Gérer beaucoup, c'est aussi une fatigue." },
  { id:"v20", titre:"Prime pour des responsabilités en plus", texte:"+500 €, mais tu rentres tard. Niveau de vie −2.", si:{aise:true}, gain:500, niveau:-2, note:"Le temps contre l'argent." },
  { id:"v21", titre:"Licenciement économique", texte:"Revenu −1 000 € pendant 3 mois. Niveau de vie −1.", si:{aise:true}, niveau:-1, revenu:{montant:-1000, mois:3}, note:"Plus les charges fixes sont élevées, plus la chute est rude." }
];

// Guichet de la banque
const BANQUE = [
  { id:"b01", titre:"Frais de tenue de compte", texte:"Paye 30 €.", cout:30 },
  { id:"b02", titre:"Réserve d'argent proposée", texte:"Ton conseiller propose jusqu'à 5 cubes orange (500 €) tout de suite. Tu acceptes ?", offre:"revolving", max:5, note:"« Sans dossier, sans justificatif ». Quel est le coût ?" },
  { id:"b03", titre:"Découvert : frais de dossier", texte:"Si tu as au moins 1 cube rouge : paye 20 €.", siRouge:true, cout:20 },
  { id:"b04", titre:"Intérêts de l'épargne", texte:"Livret à 1,7 % par an : reçois 17 € par tranche de 1 000 € d'épargne.", offre:"interets" },
  { id:"b05", titre:"Regroupement de crédits", texte:"Tu peux transformer tes cubes rouge, orange et noir en un seul crédit sur 36 mois (+10 % de frais).", offre:"regroupement", note:"Mensualité plus basse, mais coût total ?" },
  { id:"b06", titre:"Plafond de découvert relevé", texte:"Ton plafond de découvert augmente de 2 cubes.", offre:"plafond", note:"Plus de marge… ou plus de tentation ?" },
  { id:"b07", titre:"Prime de fidélité", texte:"Tu reçois 50 €.", gain:50 },
  { id:"b08", titre:"Geste commercial", texte:"Si tu as des cubes noirs : retire-en 1 (la banque patiente) mais paye 20 €.", offre:"geste", note:"La banque patiente… contre des frais." }
];

// Placements (réservés aux familles aisées) : une fiche recto (faux contrat avec petites lignes) et verso (tableau de compte).
// des = variation mensuelle en % selon le dé (1 à 6) ; sens = sensibilité aux cartes « marché » ; blocage en mois ; mise fixe ou libre (par tranches)
const PLACEMENTS = [
  { id:"p01", nom:"Livret réglementé (type LDDS)", emetteur:"Banque du Coin", risque:0, mise:2000, blocage:0, sens:0, lignes:[2000,2500], des:[0.2,0.2,0.2,0.2,0.2,0.2],
    accroche:"Sans risque, sans souci.", petites:["Capital garanti. Taux fixé par l'État, révisable.","Plafond de dépôt limité.","Le taux peut être inférieur à la hausse des prix : le pouvoir d'achat de ton épargne peut baisser."],
    risqueTxt:"Aucune perte de capital. Gain faible mais sûr." },
  { id:"p02", nom:"Assurance-vie (fonds en euros)", emetteur:"AssurPlus", risque:1, mise:5000, blocage:6, sens:0, lignes:[5000,5500,6000], des:[0.1,0.2,0.2,0.3,0.3,0.4],
    accroche:"Le capital garanti pour les projets de demain.", petites:["Capital garanti par l'assureur, net de frais de gestion.","Rachat possible après un délai de traitement (6 mois dans le jeu).","Le rendement du fonds en euros varie chaque année."],
    risqueTxt:"Faible risque. Argent bloqué 6 mois." },
  { id:"p03", nom:"Immobilier papier (SCPI)", emetteur:"PierreVie", risque:2, mise:8000, blocage:12, sens:1, lignes:[6000,6500,7000,7500,8000,8500,9000,9500,10000], des:[-3,-1,0.5,1,2,4],
    accroche:"Des loyers sans les tracas du propriétaire.", petites:["Revenus non garantis : dépendent des loyers encaissés.","Valeur des parts variable. Frais de souscription inclus dans le prix.","Revente possible, sans garantie de trouver un acheteur rapidement."],
    risqueTxt:"Risque moyen. Argent bloqué 12 mois." },
  { id:"p04", nom:"Fonds indiciel mondial (ETF)", emetteur:"Indice+ Monde", risque:2, mise:3000, blocage:6, sens:1, lignes:[1500,2000,2500,3000,3500,4000,4500,5000], des:[-8,-3,0,3,4,8],
    accroche:"Toute l'économie mondiale en un seul produit.", petites:["Suit un indice : la valeur monte et descend avec les marchés.","Les performances passées ne préjugent pas des performances futures.","Il vaut mieux durer pour lisser les baisses."],
    risqueTxt:"Risque moyen. Argent bloqué 6 mois." },
  { id:"p05", nom:"Actions « Pépite Tech »", emetteur:"Pépite Tech SA", risque:3, mise:1500, blocage:3, sens:1, lignes:[500,1000,1500,2000,2500,3000,4000], des:[-25,-12,-3,5,10,30],
    accroche:"La prochaine licorne, c'est maintenant.", petites:["Une seule entreprise : aucune diversification.","En cas de faillite, tu peux perdre la totalité de ta mise.","Les cours peuvent varier fortement d'un mois à l'autre."],
    risqueTxt:"Risque élevé. Argent bloqué 3 mois." },
  { id:"p06", nom:"Crypto à haut gain", emetteur:"CryptoMoon", risque:4, libre:500, blocage:0, sens:1, lignes:[500,1000,1500,2000,3000,4000,5000,6000,8000,10000], des:[-60,-30,-10,5,25,100],
    accroche:"×10 en un an, disent-ils.", petites:["Crypto-actif : non garanti, non protégé en cas de piratage de la plateforme.","Volatilité extrême : −60 % ou +100 % en un mois est possible.","Tu choisis ta mise, par tranches de 500 €. Tu peux tout perdre."],
    risqueTxt:"Risque extrême. Mise libre par 500 €." },
  { id:"p07", nom:"« +30 % garanti en 3 mois »", emetteur:"GainMax Invest", risque:5, libre:500, blocage:12, sens:0, lignes:[500,1000,1500,2000,3000,4000], arnaque:true, des:[-100,5,5,5,5,5],
    accroche:"Rendement garanti ! Places limitées !", petites:["Société située à l'étranger, agrément non vérifiable.","Gains « affichés » sur ton espace en ligne : retrait soumis à un « dépôt de déblocage ».","Aucun recours en cas de disparition de la plateforme."],
    risqueTxt:"Arnaque. 1 chance sur 6 par mois que tout disparaisse." },
  { id:"p08", nom:"Contrat Horizon Patrimoine", emetteur:"Conseiller de ta banque", risque:1, mise:5000, frais:250, blocage:12, sens:0, lignes:[5000,5500], des:[0,0,0.1,0.1,0.2,0.2],
    accroche:"Sélectionné pour toi par ton conseiller.", petites:["Frais d'entrée de 5 % prélevés sur ta mise (250 €).","Frais de gestion annuels élevés, déjà déduits du rendement.","Rendement affiché « jusqu'à 4 % par an » : hors frais, avant inflation."],
    risqueTxt:"Faible risque, mais frais cachés. Argent bloqué 12 mois." }
];

// Cartes « marché » (tirées à la case Convocation à la banque) : décalent les dés de tous les placements sensibles
const MARCHE = [
  { id:"m01", titre:"Krach boursier", texte:"Pendant 2 mois, les placements ◆ sensibles (immobilier papier, ETF, actions, crypto) : décale ton dé de −2 (minimum 1).", shift:-2, mois:2 },
  { id:"m02", titre:"Correction", texte:"Pendant 1 mois, placements ◆ sensibles : décale ton dé de −1 (minimum 1).", shift:-1, mois:1 },
  { id:"m03", titre:"Marchés calmes", texte:"Rien à signaler. Les journaux parlent d'autre chose.", shift:0, mois:1 },
  { id:"m04", titre:"Marchés calmes", texte:"Rien à signaler. Les journaux parlent d'autre chose.", shift:0, mois:1 },
  { id:"m05", titre:"Reprise", texte:"Pendant 2 mois, placements ◆ sensibles : décale ton dé de +1 (maximum 6).", shift:1, mois:2 },
  { id:"m06", titre:"Boom", texte:"Euphorie ! Pendant 2 mois, placements ◆ sensibles : décale ton dé de +2 (maximum 6). Attention aux bulles.", shift:2, mois:2 }
];

// Calcul d'un placement SANS pourcentage pour l'élève : on lit sa ligne (la valeur la plus proche, à égalité la plus basse) et sa colonne (le dé)
function lignePlacement(prod, valeur) {
  let best = prod.lignes[0];
  for (const l of prod.lignes) if (Math.abs(l - valeur) < Math.abs(best - valeur)) best = l;
  return best;
}
const arrondi = x => Math.floor(x + 0.5);
function gainPlacement(prod, base, d) {
  if (prod.arnaque) return d === 1 ? -base : arrondi(base * 0.05);
  return arrondi(base * prod.des[d - 1] / 100);
}

// Mensualité d'un crédit amortissable (par pas de 5 €), taux annuel du jeu
function mensualite(P, n, taux) {
  const r = (taux ?? PARAM.tauxConsoAnnuel) / 12;
  const m = P * r / (1 - Math.pow(1 + r, -n));
  return Math.ceil(m / 5) * 5;
}
function capitalRestant(P, n, k, taux) { // approximation linéaire pour le conso, exacte pour l'immo si taux fourni
  if (k >= n) return 0;
  if (taux == null) return Math.round(P * (n - k) / n);
  const r = taux / 12, m = P * r / (1 - Math.pow(1 + r, -n));
  return Math.round(P * Math.pow(1 + r, k) - m * (Math.pow(1 + r, k) - 1) / r);
}

// Profils « aisés » : accès aux placements et cartes de charge mentale ; « statut » (Nadia, Lefèvre) : cartes de standing
["durand", "nadia", "lefevre"].forEach(id => { PROFILS.find(p => p.id === id).aise = true; });
["nadia", "lefevre"].forEach(id => { PROFILS.find(p => p.id === id).statut = true; });

// Impôts et taxes annuels par profil (payés par tiers à chaque Départ)
const IMPOTS = { ines: 30, samia: 150, karim: 60, durand: 300, nadia: 600, lefevre: 1500 };
PROFILS.forEach(p => { p.impots = IMPOTS[p.id]; });

const DATA = { MOIS, CASES, moisDeCase, PARAM, PROFILS, TENTATIONS, ALEAS, VIEPRO, BANQUE, PLACEMENTS, MARCHE, lignePlacement, gainPlacement, mensualite, capitalRestant };
if (typeof module !== "undefined") module.exports = DATA;
