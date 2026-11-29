from pdfcommon import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

PW, PH = A4; M = 14 * mm; WW = PW - 2 * M
NAVY = hx("#1F3A5F")

QCM = [
 ("Quel moyen de s'endetter coûte généralement le plus cher et n'a pas de date de fin programmée ?",
  ["A. Le crédit amortissable sur 12 mois", "B. Le crédit renouvelable (revolving)", "C. Le prêt entre amis"], "B",
  "Le revolving a un taux élevé et une durée non fixée : tant qu'on ne rembourse pas le capital, les intérêts continuent."),
 ("Revenu : 2 000 € par mois. Taux d'endettement maximal : 35 %. Mensualités de crédit possibles au total ?",
  ["A. 350 €", "B. 700 €", "C. 1 400 €"], "B", "2 000 × 0,35 = 700 €."),
 ("Une franchise d'assurance, c'est…",
  ["A. la somme qu'on paie chaque mois", "B. la part qui reste à la charge de l'assuré après un sinistre", "C. un bonus quand on n'a pas de sinistre"], "B",
  "La prime est ce qu'on paie régulièrement ; la franchise est la part non remboursée."),
 ("Un prêt de 1 000 € se rembourse 35 € par mois pendant 36 mois. Quel est le coût total du crédit ?",
  ["A. 1 000 €", "B. 260 €", "C. 1 260 €"], "B", "35 × 36 = 1 260 ; le coût (intérêts) est 1 260 − 1 000 = 260 €."),
 ("Une offre promet « +30 % garanti en 3 mois ». Quelle est la bonne réaction ?",
  ["A. Foncer : c'est garanti", "B. Se méfier : un gain très élevé et garanti n'existe pas", "C. Investir tout son argent pour gagner plus"], "B",
  "Plus le gain promis est élevé, plus le risque l'est aussi. Un rendement « garanti » très élevé est le signe d'une arnaque."),
]
DEBRIEF = [
 "Quel aléa a coûté le plus cher à ta famille ? Et à une autre famille de la table ? Pourquoi l'effet n'est-il pas le même ?",
 "Cite un achat qui était un choix et un achat (ou une dépense) qui était une obligation. Où est la limite ?",
 "Classe le découvert, le revolving et le crédit amortissable du moins cher au plus cher, puis du plus facile au plus difficile à quitter.",
 "Un score plus élevé veut-il dire une vie meilleure ? Compare niveau de vie, temps libre et dettes.",
 "Si on ajoutait une règle à ce jeu (plafonner les agios, une aide, une épargne de départ pour tous), laquelle et pourquoi ?",
 "Familles aisées : quels soucis ont-elles eus (placements, frais, burn-out, charges fixes) ? En quoi sont-ils d'un autre ordre que ceux des familles modestes ?",
]

def lines(c, x, y, w, n, gap=6.2 * mm):
    c.setStrokeColor(hx("#CED4DA")); c.setLineWidth(0.4)
    for i in range(n): c.line(x, y - i * gap, x + w, y - i * gap)

def header(c, title, sub):
    c.setFillColor(NAVY); c.roundRect(M, PH - M - 18 * mm, WW, 18 * mm, 2.5 * mm, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("FB", 13); c.drawString(M + 4 * mm, PH - M - 8 * mm, title)
    c.setFont("F", 7.4); c.drawString(M + 4 * mm, PH - M - 13.5 * mm, sub)
    c.setFont("F", 8); c.drawRightString(M + WW - 4 * mm, PH - M - 8 * mm, "Pseudo : ____________  Classe : ______")

def recto(c):
    header(c, "Jeu 1 · Mêmes aléas, pas les mêmes vies", "Fiche élève A4 – mon bilan de famille (à remplir après la partie)")
    y = PH - M - 24 * mm
    c.setFillColor(INK); c.setFont("FB", 9.5); c.drawString(M, y, "1. Ma famille et mon bilan final"); y -= 4 * mm
    rows = [("Ma famille (profil)", ""), ("Score d'ouverture (début)", ""), ("Patrimoine net (billets + épargne + bien − dettes)", "€"),
            ("Niveau de vie (0 à 12)", ""), ("Mois équilibrés (sur 12)", ""), ("Coût de l'argent (agios, intérêts, pénalités)", "€"),
            ("Score final", ""), ("Progression = score final − score d'ouverture", "")]
    for lab, u in rows:
        c.setStrokeColor(hx("#ADB5BD")); c.setLineWidth(0.5); c.rect(M, y - 6.6 * mm, WW, 6.6 * mm, fill=0, stroke=1)
        c.setFillColor(INK); c.setFont("F", 8.4); c.drawString(M + 3 * mm, y - 4.6 * mm, lab)
        c.line(M + 112 * mm, y, M + 112 * mm, y - 6.6 * mm); c.setFont("F", 8); c.setFillColor(GREY); c.drawRightString(M + WW - 3 * mm, y - 4.6 * mm, u)
        y -= 6.6 * mm
    y -= 5 * mm
    c.setFillColor(INK); c.setFont("FB", 9.5); c.drawString(M, y, "1 bis. Mes trois passages par le Départ"); y -= 3 * mm
    heads = ["Passage", "Impôts payés", "Patrimoine net", "Niveau de vie", "Coût de l'argent (cumulé)"]; cw = [30 * mm, 30 * mm, 38 * mm, 32 * mm, WW - 130 * mm]
    x = M; c.setFillColor(NAVY); c.rect(M, y - 6 * mm, WW, 6 * mm, fill=1, stroke=0); c.setFillColor(white); c.setFont("FB", 7.2)
    for h, w in zip(heads, cw): c.drawString(x + 2 * mm, y - 4 * mm, h); x += w
    y -= 6 * mm
    for lab in ["1er (mois 4)", "2e (mois 8)", "3e (arrivée)"]:
        c.setStrokeColor(hx("#ADB5BD")); c.setLineWidth(0.4); c.rect(M, y - 6.4 * mm, WW, 6.4 * mm, fill=0, stroke=1); x = M
        c.setFillColor(INK); c.setFont("F", 7.6); c.drawString(M + 2 * mm, y - 4.4 * mm, lab)
        for w in cw[:-1]: x += w; c.line(x, y, x, y - 6.4 * mm)
        y -= 6.4 * mm
    y -= 5 * mm
    c.setFillColor(INK); c.setFont("FB", 9.5); c.drawString(M, y, "2. Les familles de la table"); y -= 3 * mm
    heads = ["Famille", "Score d'ouverture", "Progression", "Coût de l'argent", "Dette finale"]; cw = [58 * mm, 31 * mm, 31 * mm, 31 * mm, WW - 151 * mm]
    x = M
    c.setFillColor(NAVY); c.rect(M, y - 6.5 * mm, WW, 6.5 * mm, fill=1, stroke=0); c.setFillColor(white); c.setFont("FB", 7.4)
    for h, w in zip(heads, cw): c.drawString(x + 2 * mm, y - 4.4 * mm, h); x += w
    y -= 6.5 * mm
    for i in range(6):
        c.setStrokeColor(hx("#ADB5BD")); c.setLineWidth(0.4); c.rect(M, y - 6 * mm, WW, 6 * mm, fill=0, stroke=1); x = M
        for w in cw[:-1]: x += w; c.line(x, y, x, y - 6 * mm)
        y -= 6 * mm
    y -= 5 * mm
    c.setFillColor(INK); c.setFont("FB", 9.5); c.drawString(M, y, "3. Mes trois décisions les plus importantes"); y -= 3 * mm
    c.setFont("F", 7.6); c.setFillColor(GREY); c.drawString(M, y - 3 * mm, "Pour chacune : ce que j'ai décidé, ce que ça a coûté, et si c'était un choix libre ou une obligation (L / O).")
    y -= 10 * mm
    for i in range(3):
        c.setFillColor(INK); c.setFont("FB", 8.6); c.drawString(M, y, f"{i + 1}.")
        lines(c, M + 5 * mm, y - 0.8 * mm, WW - 22 * mm, 2, 6 * mm)
        c.setStrokeColor(INK); c.setLineWidth(0.7); c.rect(M + WW - 12 * mm, y - 6.5 * mm, 12 * mm, 9 * mm, fill=0, stroke=1)
        c.setFont("F", 6); c.setFillColor(GREY); c.drawCentredString(M + WW - 6 * mm, y + 3.5 * mm, "L ou O")
        y -= 13.5 * mm
    c.setFillColor(INK); c.setFont("FB", 9.5); c.drawString(M, y, "4. Mon cube le plus coûteux"); y -= 5 * mm
    c.setFont("F", 8); c.drawString(M, y, "Cube rouge (découvert)  /  orange (revolving)  /  noir (impayé)  /  bleu (crédit) :  ______________________")
    y -= 7 * mm; c.drawString(M, y, "Il m'a coûté en tout environ : __________ €  de frais et d'intérêts.")
    c.setFont("FI", 6.5); c.setFillColor(GREY); c.drawString(M, M - 2 * mm, "Recto – Mêmes aléas, pas les mêmes vies – EDUCFI critique")
    c.showPage()

def verso(c):
    header(c, "Jeu 1 · Débrief et entraînement", "Verso : je réfléchis, puis je m'entraîne type Passeport EDUCFI")
    y = PH - M - 24 * mm
    c.setFillColor(INK); c.setFont("FB", 9.5); c.drawString(M, y, "A. Débrief (en groupe puis seul(e))"); y -= 4 * mm
    for i, q in enumerate(DEBRIEF):
        y = para(c, f"{i + 1}. {q}", M, y, WW, "F", 8.2, 10, INK) - 1 * mm
        lines(c, M, y - 3 * mm, WW, 2, 5.6 * mm); y -= 14 * mm
    y -= 1 * mm
    c.setFillColor(INK); c.setFont("FB", 9.5); c.drawString(M, y, "B. Entraînement type Passeport (1 seule réponse juste)"); y -= 4 * mm
    for i, (q, opts, ans, ex) in enumerate(QCM):
        y = para(c, f"{i + 1}. {q}", M, y, WW, "FB", 8, 9.8, INK) - 1 * mm
        for o in opts:
            c.setStrokeColor(INK); c.setLineWidth(0.6); c.circle(M + 3 * mm, y - 3.2 * mm, 1.6 * mm, fill=0, stroke=1)
            c.setFillColor(INK); c.setFont("F", 8); c.drawString(M + 7 * mm, y - 4.4 * mm, o); y -= 5.2 * mm
        y -= 1.5 * mm
    c.setFont("FI", 6.5); c.setFillColor(GREY); c.drawString(M, M - 2 * mm, "Verso – Mêmes aléas, pas les mêmes vies – EDUCFI critique")
    c.showPage()

def corrige(c):
    header(c, "Jeu 1 · Corrigé enseignant", "Réponses, pistes de débrief et repères d'équilibrage")
    y = PH - M - 24 * mm
    c.setFillColor(INK); c.setFont("FB", 9.5); c.drawString(M, y, "Entraînement type Passeport"); y -= 5 * mm
    for i, (q, opts, ans, ex) in enumerate(QCM):
        y = para(c, f"{i + 1}. Réponse {ans}. {ex}", M, y, WW, "F", 8.4, 10.4, INK) - 2 * mm
    y -= 3 * mm
    c.setFont("FB", 9.5); c.drawString(M, y, "Pistes pour le débrief (à faire émerger, pas à imposer)"); y -= 5 * mm
    pistes = [
     "Même aléa, effets inégaux : le coût d'une panne dépend du matelas (épargne, plafond de découvert), pas seulement de son montant. Les cartes avec « ? » donnent des pistes : non-recours aux aides, charge de la preuve en cas de fraude, pression sociale.",
     "Niveau de vie < 2 : le joueur ne peut plus refuser une Tentation ; une vie pauvre en temps libre rend plus vulnérable à l'envie d'acheter. Qui est protégé de cette pression ?",
     "Choix et obligations : le statut pro (téléphone, véhicule, tenue, ordinateur) ouvre des opportunités ; celui qui n'a pas dépensé n'a pas la promotion. Une obligation déguisée en choix ?",
     "Coût de l'argent : le découvert et le revolving sont faciles à obtenir mais coûteux et sans fin ; le crédit amortissable est moins cher mais soumis au taux d'endettement : l'accès au crédit « bon marché » est inégal.",
     "Logement : acheter n'est qu'un choix parmi d'autres, avec 17 000 € de mise de départ et 7 000 € de frais de notaire ; sur un an le bilan est souvent défavorable, sur 20 ans ? Seule une famille du jeu peut acheter.",
     "Score : il additionne patrimoine, niveau de vie et mois équilibrés. Les poids sont des choix : modifier la formule change le classement. Une vie « réussie » se mesure-t-elle ainsi ?",
     "Placements : plus le rendement possible est élevé, plus le risque l'est (livret 0 % de perte, ETF et immobilier papier environ 3 à 4 parties sur 10 perdantes, crypto 6 sur 10, arnaque la plupart du temps). Les frais d'entrée du « Contrat Horizon » (250 €) absorbent presque tout le gain. L'argent bloqué ne peut pas servir en cas de coup dur : liquidité et sécurité s'opposent.",
     "Familles aisées : autres soucis, pas moins de soucis. Charges fixes élevées (école, leasing), burn-out, licenciement, déclarations fiscales, sollicitations commerciales. Elles ont plus de marge pour encaisser, mais aussi plus à perdre et plus de décisions à prendre.",
     "Repères d'équilibrage (1 000 parties simulées, 3 tours, joueurs « moyens ») : départ : un demi-salaire en billets + une épargne variable selon le profil (de 300 € à 18 000 €). Inès, Samia et Karim ont des impayés dans 4 à 5 parties sur 10 (dossier de surendettement : 34 à 40 %) ; Durand dans environ 4 sur 10 (dossier : 3 sur 10) ; Nadia et Tom dans 2 sur 10 ; Lefèvre presque jamais. Détails : règles, dernière page."]
    for p in pistes: y = para(c, "• " + p, M + 2 * mm, y, WW - 4 * mm, "F", 8.2, 10.2, INK) - 2.2 * mm
    c.showPage()

def build(path, mode):
    c = canvas.Canvas(path, pagesize=A4); c.setTitle("Jeu 1 – fiche élève" + (" corrigé" if mode == "corrige" else "")); c.setAuthor("EDUCFI critique")
    if mode == "eleve": recto(c); verso(c)
    else: corrige(c)
    c.save()

if __name__ == "__main__":
    build("_fiche.pdf", "eleve"); build("_fiche_corrige.pdf", "corrige")
