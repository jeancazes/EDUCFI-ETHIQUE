from pdfcommon import *
import re
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER

P = DATA["PARAM"]
B = ParagraphStyle("b", fontName="F", fontSize=9, leading=12.2, textColor=INK)
H1 = ParagraphStyle("h1", parent=B, fontName="FB", fontSize=20, leading=24, textColor=hx("#1F3A5F"), spaceAfter=2)
H2 = ParagraphStyle("h2", parent=B, fontName="FB", fontSize=12, leading=15, textColor=hx("#C92A2A"), spaceBefore=9, spaceAfter=3)
H3 = ParagraphStyle("h3", parent=B, fontName="FB", fontSize=9.5, leading=12, spaceBefore=4, spaceAfter=1, textColor=hx("#1F3A5F"))
SM = ParagraphStyle("sm", parent=B, fontSize=7.6, leading=9.6, textColor=GREY, fontName="FI")
BL = ParagraphStyle("bl", parent=B, leftIndent=11, bulletIndent=2, spaceAfter=1.2)

def bl(items): return [Paragraph(t, BL, bulletText="•") for t in items]
def tbl(data, widths, head=True, size=7.8, zebra=True):
    cells = [[Paragraph(str(x), ParagraphStyle("c", parent=B, fontSize=size, leading=size * 1.25, fontName="FB" if (head and i == 0) else "F", textColor=white if (head and i == 0) else INK)) for x in row] for i, row in enumerate(data)]
    t = Table(cells, colWidths=widths, repeatRows=1 if head else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.3, hx("#CED4DA")), ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2)]
    if head: st.append(("BACKGROUND", (0, 0), (-1, 0), hx("#1F3A5F")))
    if zebra:
        for r in range(1, len(data)):
            if r % 2 == 0: st.append(("BACKGROUND", (0, r), (-1, r), hx("#F8F9FA")))
    t.setStyle(TableStyle(st)); return t

def eq_table():
    rows = [["Profil", "Score d'ouverture", "Progression moyenne", "Part avec impayés"]]
    txt = open(os.path.join(HERE, "rapport_equilibrage.txt"), encoding="utf-8").read()
    sec = txt.split("=== Comportement « moyen »")[1].split("===")[0]
    for ln in sec.strip().splitlines()[2:]:
        m = re.match(r"(.+?)\s+(-?\d+\.\d)\s+(-?\d+\.\d)\s+(-?\d+\.\d)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+\.\d)\s+(-?\d+\.\d)\s+(-?\d+)\s+(\d+)\s+(\d+)", ln)
        if m: rows.append([m.group(1), m.group(2), m.group(4), m.group(10) + " %"])
    return tbl(rows, [55 * mm, 35 * mm, 40 * mm, 40 * mm])

def footer(c, d):
    c.saveState(); c.setFont("F", 7); c.setFillColor(GREY)
    c.drawString(18 * mm, 10 * mm, "Jeu 1 – Mêmes aléas, pas les mêmes vies · EDUCFI critique · CC BY-NC-SA")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, f"page {d.page}"); c.restoreState()

def build(path):
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=18 * mm, title="Règles – Mêmes aléas, pas les mêmes vies", author="EDUCFI critique")
    S = []
    S += [Paragraph("Mêmes aléas, pas les mêmes vies", H1), Paragraph("Jeu de plateau en circuit sur le budget, la dette et les placements · 4e · 3 à 6 joueurs · 45 min à 1 h", SM), Spacer(1, 6)]
    S += [Paragraph("Le principe", H2)] + bl([
        "Chaque joueur incarne <b>une famille différente</b> (revenus, charges, épargne, plafond de découvert).",
        "Le plateau a 4 côtés de 10 cases : <b>un côté = un mois</b>. Un tour de plateau = 4 mois ; la partie dure <b>3 tours = 12 mois</b>. Dans chaque côté : case 2 = loyer et crédits, case 6 = charges, case 8 = salaire et bilan du mois.",
        "<b>Les aléas sont les mêmes pour tous. Les vies ne le sont pas</b> : une panne coûte pareil, mais pas avec le même matelas.",
        "On équilibre son budget, on résiste (ou pas) aux <b>tentations</b>, et on découvre le coût du <b>découvert</b>, du <b>revolving</b> et du <b>crédit</b>. Acheter un logement n'est qu'une option parmi d'autres.",
        "<b>Il n'y a pas de gagnant.</b> À la fin, on compare des scores et on se demande pourquoi."])
    S += [Paragraph("Matériel", H2)] + bl([
        "1 plateau A3 (Plateau_A3.pdf), 1 dé, 1 pion par joueur (pion_famille.scad à imprimer en 3D, ou un pion de jeu).",
        "6 cartes de compte (une par profil) à imprimer, idéalement plastifiées ; crayon effaçable.",
        "5 pioches : <b>Tentations</b> (27), <b>Aléas</b> (38), <b>Vie pro et famille</b> (21), <b>Banque</b> (8) et <b>Marché</b> (6). Certaines cartes portent la mention ★ : elles ne concernent que les familles aisées (voir plus loin).",
        "8 <b>fiches de placement</b> recto-verso (faux contrat au recto, tableau de compte au verso) : photocopier en 3 exemplaires si 3 familles aisées jouent.",
        "Billets factices (5, 10, 20, 50, 100, 500 €) et <b>cubes</b> : rouges (découvert), noirs (impayés), oranges (revolving), bleus (compte à rebours), verts (mois équilibrés, niveau de vie)."])
    S += [Paragraph("Mise en place", H2)] + bl([
        "Chaque joueur tire (ou choisit) un profil et prend sa <b>carte de compte</b>, ses billets (<b>un demi-salaire</b>) et son <b>épargne de départ</b>, variable selon le profil (de 300 € à 18 000 €), rangée en billets de 500 € à côté.",
        "Place un cube vert sur ton niveau de vie de départ. Coche tes objets de départ. Tous les pions sont sur DÉPART.",
        "Mélange les 4 pioches. Note ton <b>score d'ouverture</b> (en haut de la carte de compte). Repère ton <b>tiers d'impôts et taxes</b> (sur ta carte)."])
    S += [Paragraph("Un tour de jeu", H2)] + bl([
        "Lance le dé et avance. Chaque case « Loyer », « Charges » ou « Salaire » <b>franchie ou atteinte</b> se joue (voir « Un mois, 3 cases »). Applique ensuite la case où tu t'arrêtes.",
        "Chaque passage par <b>DÉPART</b> : tu paies <b>1/3 de tes impôts et taxes</b> (montant sur ta carte) et tu fais un <b>mini-bilan</b>. Tu passes 3 fois : le 3e passage est l'arrivée, avec ton bilan final.",
        "Une partie dure en moyenne 34 lancers par joueur (≈ 3 par mois). Tout le monde joue exactement 12 mois."])
    S += [PageBreak()]
    S += [Paragraph("Les cases", H2)]
    cases = [["Case", "Effet"],
        ["Loyer et crédits (case 2 de chaque côté)", "Paye ton logement et tes mensualités de crédit avec tes billets. Il manque de l'argent ? Note le manque sur ta carte (« à régler au salaire »)."],
        ["Charges (case 6)", "Paye charges courantes, abonnements et véhicules, assurance, cartes durables. Même règle pour les manques."],
        ["Salaire et bilan (case 8)", "Reçois ton revenu, règle les manques puis les agios, passe aux cubes si besoin, fais avancer les crédits, cube vert si mois équilibré."],
        ["Tentation (×6)", "Pioche une carte : tu peux l'acheter (comptant, crédit conso, revolving) ou passer, <b>sauf si ton niveau de vie est inférieur à 2</b> : tu ne peux plus résister, tu choisis seulement comment payer. Elle donne du niveau de vie, parfois un statut pro. Les abonnements te coûtent chaque mois (case Charges) jusqu'à ce que tu les rendes."],
        ["Aléa (×7)", "Pioche et applique. Certaines cartes ne concernent que ceux qui ont un véhicule, des enfants, un logement… Si tu es assuré, un aléa assurable ne te coûte que la franchise (50 €)."],
        ["Vie pro et famille (×4)", "Temps libre (RTT, mi-temps) = niveau de vie en plus ; heures supp' = argent en plus mais niveau en moins ; opportunités qui exigent un objet (téléphone, tenue, ordinateur, véhicule, diplôme)."],
        ["Guichet banque (×2)", "Pioche une carte Banque : frais, offre de réserve d'argent, intérêts de l'épargne, regroupement de crédits… <b>Familles aisées</b> : le conseiller te présente à la place une <b>fiche de placement</b> (voir plus loin)."],
        ["Logement (×2)", "Tu peux changer de logement (voir plus loin)."],
        ["Assurance (×1)", "Souscris ou résilie l'assurance : 25 €/mois, franchise 50 €."],
        ["Épargne (×2)", "Mets de côté autant de billets que tu veux (ils sortent de ton compte courant). L'épargne n'est jamais dépensée automatiquement : pour l'utiliser, tu choisis de la retirer. <b>Familles aisées</b> : tu tires d'abord une <b>fiche de placement</b>."],
        ["Départ", "Début de partie : bilan d'ouverture. À chaque passage : 1/3 des impôts et taxes (30 € à 500 € selon le profil ; propriétaire : + taxe foncière) et mini-bilan. 3e passage : arrivée."],
        ["Convocation à la banque", "Si tu as 4 cubes de dette ou plus (rouge, orange, noir) : entretien, paye 30 €. <b>Tout le monde</b> tire ensuite une carte <b>Marché</b> : elle décale les dés des placements pendant 1 ou 2 mois (pour tous les joueurs)."],
        ["Congés", "Niveau de vie +1 à chaque fois, sauf si tu as au moins un cube noir (difficile de souffler avec des impayés)."],
        ["Soldes", "Pioche 2 Tentations : tu peux en acheter une avec −20 % (obligatoire si ton niveau de vie est inférieur à 2)."]]
    S += [tbl(cases, [38 * mm, 136 * mm])]
    S += [Paragraph("Un mois, 3 cases", H2)]
    S += bl([
        "<b>Case 2 · Loyer et crédits.</b> Logement + mensualités de crédit. Paye avec tes billets. Ce qui manque est <b>noté sur ta carte</b> (« à régler au salaire ») : pas encore de cube.",
        "<b>Case 6 · Charges.</b> Charges courantes + abonnements et véhicules + assurance + cartes durables. Même règle : les billets d'abord, le manque est noté.",
        "<b>Case 8 · Salaire et bilan.</b> (1) Reçois ton revenu, avec les bonus ou pertes des cartes durables (Karim lance un dé : 1-2 → 1 000 € · 3-4 → 1 300 € · 5-6 → 1 600 €). (2) Règle les manques notés avec tes billets ; tu peux d'abord retirer de l'épargne si tu le décides. (3) Paye les agios et pénalités : 5 € par cube rouge, 4 € par cube orange, 15 € par cube noir <i>présents depuis le début du mois</i>. (4) S'il manque encore de l'argent : cubes rouges (découvert) par tranches de 100 € (la banque rend la monnaie) dans la limite de ton plafond ; au-delà : <b>cubes noirs = impayés</b> (+10 € de frais par cube noir créé, 80 € maximum par mois). (5) Bilan : avance d'un cran chaque crédit, retire les cartes durables arrivées au bout, rembourse si tu veux des cubes (100 € chacun, noirs d'abord). <b>Mois équilibré</b> (cube vert) : ta dette (cubes) n'a pas augmenté depuis la case 2 et tu n'as eu ni nouveau crédit ni impayé."])
    S += [Paragraph("L'épargne : un choix, pas un automatisme. À tout moment de ton tour (avant le dé, avant de payer un achat, au salaire), tu peux retirer de l'épargne vers tes billets. Si tu ne le fais pas, ce qui manque part en découvert (cubes rouges) : à toi de comparer.", SM)]
    S += [Paragraph("Quand tu ne peux pas payer (aléa, impôts, manque au salaire, frais), tu <b>choisis comment</b> et tu compares le coût : (1) <b>retirer de l'épargne</b> : gratuit, mais l'épargne baisse ; (2) un <b>crédit</b> 12, 24 ou 36 mois : on rembourse tout, intérêts compris ; (3) le <b>revolving</b> : 1 cube orange par 100 €, 4 € d'intérêts par cube et par mois ; (4) le <b>découvert</b> : 1 cube rouge par 100 €, 5 € d'agios par cube et par mois, puis cube noir (impayé) au-delà du plafond, avec 15 € de pénalités par mois et 10 € de frais d'incident. Tu peux combiner (par exemple épargne puis crédit pour le reste). Crédit et revolving ne sont pas toujours accordés (impayé en cours, dossier de surendettement, endettement trop élevé).", SM)]
    S += [Paragraph("Les agios et les frais d'incident se notent à chaque fin de mois et s'additionnent : on compare leur total au bilan final.", SM)]
    S += [Paragraph("Dossier de surendettement : dès 5 cubes noirs, tu es en dossier de surendettement : −5 points au score et plus aucun crédit ni revolving possible.", SM)]
    S += [PageBreak()]
    S += [Paragraph("Les trois façons de s'endetter", H2)]
    S += [Paragraph("1. Le découvert (cubes rouges)", H3)] + bl([
        "Automatique quand il manque de l'argent. Plafond inscrit sur ta carte (la banque peut le relever, mais c'est une tentation de plus).",
        "Coût : <b>5 € par cube et par mois</b>, sans fin programmée. Au-delà du plafond : impayé."])
    S += [Paragraph("2. Le revolving ou « réserve d'argent » (cubes oranges)", H3)] + bl([
        "Disponible à une Tentation ou grâce à une carte Banque. Maximum 8 cubes. Refusé si tu es en dossier de surendettement.",
        "Coût : <b>4 € par cube et par mois</b> ; <b>pas de date de fin</b> ; tu rembourses quand tu veux, par 100 €."])
    S += [Paragraph("3. Le crédit amortissable (cubes bleus)", H3)] + bl([
        "Pour un achat d'au moins 300 € (durée 12, 24 ou 36 mois). Tu empruntes le prix arrondi à la centaine supérieure et tu reçois la monnaie.",
        "Tu paies la <b>mensualité</b> (tableau ci-dessous) à chaque case Loyer et crédits, jusqu'à la fin de la durée. Pose 1 cube bleu sur ta carte et avance-le à chaque case Salaire.",
        "<b>Le banquier refuse</b> si tu as au moins un impayé, si tu es en dossier, ou si tes mensualités après ce crédit dépassent <b>35 % de ton revenu</b> (taux d'endettement)."])
    bar = [["Montant emprunté", "12 mois", "24 mois", "36 mois", "Coût total (36 mois)"]]
    for r in DATA["bareme"]: bar.append([eur(r["P"]), eur(r["m12"]) + "/mois", eur(r["m24"]) + "/mois", eur(r["m36"]) + "/mois", eur(r["m36"] * 36 - r["P"])])
    S += [Spacer(1, 3), tbl(bar, [38 * mm, 28 * mm, 28 * mm, 28 * mm, 40 * mm], size=7.4)]
    S += [Paragraph("Taux du jeu : crédit amortissable 12 %/an (mensualités arrondies aux 5 € supérieurs) ; découvert et revolving ≈ 2,5 à 3 × le réel, pour que l'effet se voie en une année de jeu. L'ordre est conservé : le crédit amortissable coûte moins cher que le découvert ou le revolving.", SM)]
    S += [Paragraph("Regroupement de crédits (carte Banque)", H3)] + bl(["Transforme tes cubes rouges, oranges et noirs (au moins 3) en un seul crédit sur 36 mois avec 10 % de frais. La mensualité devient régulière… mais le coût total augmente."])
    S += [Paragraph("Logement : une option parmi d'autres", H2)]
    S += [tbl([["Choix", "Coût par mois", "Niveau de vie", "Conditions"],
        ["Hébergé", "0 €", "−1", "Départ d'Inès uniquement"],
        ["Colocation", "350 €", "−1", "Déménagement 100 €"],
        ["Locataire (T2)", "750 €", "0", "Déménagement 100 €"],
        ["Logement social", "450 €", "0", "Revenu ≤ 2 800 € et dé de 5 ou 6 (liste d'attente) ; déménagement 100 €"],
        ["Propriétaire (T2 à 100 000 €)", f"{DATA['immo']['mens']} € de prêt + 150 € de charges", "+1", "Apport 10 000 € + notaire 7 000 € ; prêt 90 000 € sur 20 ans à 3,8 % ; mensualités ≤ 35 % du revenu ; pas d'impayé"]], [38 * mm, 42 * mm, 24 * mm, 70 * mm], size=7.4)]
    S += [Paragraph(f"Le bien vaut 100 000 € à la fin du jeu. Capital restant dû au bilan : 90 000 € au départ, {eur(DATA['immo']['restant'][4])} après 4 mois, {eur(DATA['immo']['restant'][8])} après 8 mois, {eur(DATA['immo']['restant'][12])} après 12 mois. Les 17 000 € payés à l'achat (dont 7 000 € de frais de notaire) ne sont pas dans la valeur du bien : acheter n'est pas forcément gagnant sur un an. Sur 20 ans ?", SM)]
    S += [Paragraph("Les placements (familles aisées : Durand, Nadia, Lefèvre)", H2)]
    S += bl([
        "<b>Autres soucis, pas moins de soucis</b> : avec de l'épargne, on choisit où la placer, on se fait solliciter (conseiller, arnaques), on subit la charge mentale et des charges fixes élevées.",
        "Tu tires une fiche à la case Épargne ou Guichet banque. <b>Lis le recto jusqu'aux petites lignes</b>, puis décide : <b>souscrire</b> (tu prends la fiche, tu paies la mise et les frais d'entrée) ou <b>refuser</b> (la fiche retourne sous la pioche). Une seule fiche par produit et par joueur.",
        "<b>Mise</b> : fixe pour les produits sûrs (plus c'est sûr, plus la somme bloquée est importante), libre par tranches de 500 € pour la crypto et les arnaques. Tu peux la payer avec tes billets, en retirant de l'épargne si tu le décides.",
        "<b>Chaque fois que tu passes ou t'arrêtes sur une case Salaire</b>, tire un dé par placement. Au verso de la fiche, la <b>calculette</b> donne le pourcentage de chaque dé et, pour chaque ligne, le gain ou la perte en euros : trouve la ligne de ta valeur (la plus proche), lis le résultat sous ton dé, ajoute-le et note la nouvelle valeur. Un encadré de repères (10 % de 1 000 € = 100 €…) aide à comprendre. <b>Si la valeur d'un placement tombe à 0 €, il prend fin immédiatement</b> (la fiche est rendue). Une carte <b>Marché</b> active décale ton dé de −2 à +2 (entre 1 et 6) pour les produits ◆ sensibles (immobilier papier, ETF, actions, crypto). <b>Bloqué</b> : tu ne peux pas vendre pendant la durée indiquée ; ensuite, tu peux vendre quand tu veux (valeur en billets), y compris pour éviter un découvert.",
        "À la fin, la valeur des placements compte dans le patrimoine. Une mise perdue est une perte réelle."])
    pl = [["Produit", "Mise", "Argent bloqué", "Variation par mois (% du dé)", "Risque"]]
    for pr in DATA["PLACEMENTS"]:
        mise = eur(pr["mise"]) if pr.get("mise") else "libre, par " + eur(pr["libre"])
        pf = lambda x: (f"{x:+g}".replace("-", "−").replace(".", ",")) + " %"
        d = pr["des"]
        de = ("−100 % ou +5 % affiché" if pr.get("arnaque") else (pf(d[0]) if min(d) == max(d) else pf(min(d)) + " à " + pf(max(d)))) + (" ◆" if pr["sens"] else "")
        pl.append([pr["nom"], mise + (f" (+ {eur(pr['frais'])} de frais)" if pr.get("frais") else ""), "non" if pr["blocage"] == 0 else f"{pr['blocage']} mois", de, ["très faible", "faible", "moyen", "élevé", "extrême", "arnaque"][pr["risque"]]])
    S += [Spacer(1, 3), tbl(pl, [52 * mm, 38 * mm, 22 * mm, 38 * mm, 24 * mm], size=7.2)]
    S += [Paragraph("◆ = sensible aux cartes Marché. Les rendements, durées et frais sont fictifs : ils illustrent l'ordre de grandeur et les mécanismes (inflation, diversification, frais cachés, blocage, arnaques) sans valoir conseil en placement.", SM)]
    S += [Paragraph("Cartes ★ réservées : <b>charge mentale</b> (burn-out, surcharge, licenciement) pour Durand, Nadia et Lefèvre ; <b>standing</b> (école privée, leasing, soirées, SUV, montre de luxe) pour Nadia et Lefèvre. Si tu n'es pas concerné, remets la carte sous la pioche et pioche-en une autre.", SM)]
    S += [PageBreak()]
    S += [Paragraph("Niveau de vie et statut pro", H2)] + bl([
        "<b>Niveau de vie</b> (0 à 12) : monte avec les achats (carte Tentation), le temps libre (RTT, mi-temps, congés), baisse avec les heures supp', la fatigue, la colocation ou l'hébergement. Il compte dans le score.",
        "<b>Statut pro</b> : un téléphone, un véhicule, un ordinateur, une tenue, un diplôme. Certaines cartes Vie pro n'ont d'effet que si tu possèdes l'objet : le travail ou la promotion peuvent être pour celui qui a déjà dépensé.",
        "Un abonnement (streaming, sport, repas) se paie à la case Charges. Tu peux le rendre quand tu veux : la facture s'arrête, le niveau de vie gagné reste. Est-ce réaliste ? À discuter au débrief."])
    S += [Paragraph("Fin de partie et score", H2)] + bl([
        "Quand tu atteins ou dépasses DÉPART pour la 3e fois, tu paies le dernier tiers d'impôts et tu remplis ton bilan final. Les autres finissent leur tour.",
        "<b>Patrimoine net</b> = billets + épargne + valeur du bien − (cubes de dette × 100) − crédits restants (capital restant ≈ montant × mois restants ÷ durée).",
        "<b>Score</b> = patrimoine ÷ 500 + niveau de vie + mois équilibrés (−5 si dossier de surendettement).",
        "<b>Progression</b> = score final − score d'ouverture. Compare les progressions, pas les totaux : les points de départ sont très inégaux.",
        "Aucun gagnant : on lit les écarts et on cherche leurs causes."])
    S += [Paragraph("Pour le débrief (10 à 15 min)", H2)] + bl([
        "Qui a payé le plus cher pour <b>le même</b> aléa ? Pourquoi ?",
        "Quels achats étaient des <b>choix</b>, lesquels étaient des <b>obligations</b> (travail, logement, famille) ?",
        "Combien chacun a-t-il payé en <b>agios, intérêts, pénalités</b> (boîte « coût de l'argent » de la carte) ?",
        "Le découvert, le revolving et le crédit amortissable : quel est le moins cher ? Le plus facile à obtenir ? Le plus facile à quitter ?",
        "Un score plus haut veut-il dire une vie meilleure ? Comparer niveau de vie, temps libre et dettes.",
        "Qu'est-ce qui aurait changé avec 500 € d'épargne ? Avec une aide qu'on réclame ? Avec une règle collective différente ?"])
    S += [Paragraph("Variantes", H2)] + bl([
        "<b>Version courte (30 min)</b> : 2 tours de plateau seulement (8 mois), impôts par moitié.",
        "<b>Version coopérative</b> : tous les joueurs partagent une même cagnotte de solidarité (10 % de chaque revenu) pour aider ceux qui passent en impayé.",
        "<b>Version règle commune</b> : après une première partie, la classe propose une règle (plafonner les agios, aide au logement…) et rejoue pour voir l'effet."])
    S += [Paragraph("Note pour l'enseignant : équilibrage", H2)]
    S += [Paragraph("Simulation de 1 000 parties avec des joueurs automatiques (comportement « moyen » : achète les objets utiles, parfois à crédit ; les familles aisées placent une partie de leur épargne) :", B), Spacer(1, 3), eq_table(),
          Paragraph("Les parties réelles varient avec les dés. Rapport complet et outils : tools/jeu1 du dépôt (sim_test.js).", SM)]
    doc.build(S, onFirstPage=footer, onLaterPages=footer)

if __name__ == "__main__":
    import sys; build(sys.argv[1] if len(sys.argv) > 1 else "regles.pdf")
