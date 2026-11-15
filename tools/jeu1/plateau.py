from pdfcommon import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, landscape

CASES = DATA["CASES"]
S = 282 * mm; C = 40 * mm; W = (S - 2 * C) / 9
PW, PH = landscape(A3); X0 = (PW - S) / 2; Y0 = (PH - S) / 2

TXT = {
 "tentation": ("TENTATION", "★", "Pioche une carte.\nEnvie ou besoin ?"),
 "alea": ("ALÉA", "⚡", "Pioche une carte.\nMême aléa pour tous."),
 "viepro": ("VIE PRO\nET FAMILLE", "☺", "Pioche : temps, travail, statut."),
 "banque": ("GUICHET", "€", "Pioche une carte Banque."),
 "logement": ("LOGEMENT", "⌂", "Louer, coloc, HLM ou acheter ?"),
 "assurance": ("ASSURANCE", "☂", "Prime 25 €/mois. Franchise 50 €."),
 "epargne": ("ÉPARGNE", "♥", "Mets des billets de côté."),
 "impots": ("IMPÔTS", "§", "Selon ton revenu."),
}

def square(c, i, cs, x, y, w, h, rot):
    t = cs["t"]; col = hx(COL[t])
    c.saveState()
    cx, cy = x + w / 2, y + h / 2
    c.translate(cx, cy); c.rotate(rot)
    if rot in (90, -90): lw, lh = h, w
    else: lw, lh = w, h
    # fond
    c.setFillColor(white); c.setStrokeColor(INK); c.setLineWidth(0.8)
    c.rect(-lw / 2, -lh / 2, lw, lh, fill=1, stroke=1)
    top = lh / 2
    if t in ("depart", "banquier", "conges", "soldes"):
        c.setFillColor(col); c.rect(-lw / 2, -lh / 2, lw, lh, fill=1, stroke=1)
        c.setFillColor(white)
        title = {"depart": "DÉPART", "banquier": "CONVOCATION\nÀ LA BANQUE", "conges": "CONGÉS", "soldes": "SOLDES !"}[t]
        sub = {"depart": "1er janvier : bilan d'ouverture.\nTu repasses ici à la fin de ton année : bilan final.",
               "banquier": "4 cubes de dette ou plus (rouge, orange, noir) : entretien, paye 30 €.",
               "conges": "Du temps pour toi : niveau de vie +1 (sauf si tu as un cube noir).",
               "soldes": "Pioche 2 Tentations : tu peux en acheter une à −20 %."}[t]
        y_ = top - 3 * mm
        for ln in title.split("\n"):
            c.setFont("FB", 10.5); c.drawCentredString(0, y_ - 10, ln); y_ -= 13
        y_ -= 3 * mm
        para(c, sub, -lw / 2 + 3 * mm, y_, lw - 6 * mm, "F", 7, 8.8, white, "c")
        ico = {"depart": "⚑", "banquier": "€", "conges": "☀", "soldes": "%"}[t]
        c.setFont("FB", 26); c.drawCentredString(0, -lh / 2 + 5 * mm, ico)
    else:
        band = 9.5 * mm
        c.setFillColor(col); c.rect(-lw / 2, top - band, lw, band, fill=1, stroke=0)
        c.setStrokeColor(INK); c.rect(-lw / 2, -lh / 2, lw, lh, fill=0, stroke=1)
        if t == "fm":
            c.setFillColor(white); c.setFont("FB", 5.2); c.drawCentredString(0, top - 4.2 * mm, "FIN DE MOIS")
            c.setFont("F", 5); c.drawCentredString(0, top - 7.6 * mm, f"{cs['m'] + 1} / 12")
            c.setFillColor(col); c.setFont("FB", 8.2); c.drawCentredString(0, top - band - 8 * mm, cs["mois"].upper() if len(cs["mois"]) < 8 else cs["mois"][:3].upper()+".")
            c.setFillColor(INK); c.setFont("F", 4.6)
            yy = top - band - 13 * mm
            for ln in ["1 Agios", "2 Revenu", "3 Dépenses", "4 Cubes", "5 Dette ?"]:
                c.drawString(-lw / 2 + 2.2 * mm, yy, ln); yy -= 3.6 * mm
            c.setFillColor(col); c.setFont("FB", 12); c.drawString(lw / 2 - 5.5 * mm, -lh / 2 + 3 * mm, "€")
        else:
            title, ico, sub = TXT[t]
            c.setFillColor(white); yy = top - 4 * mm
            for ln in title.split("\n"):
                c.setFont("FB", 5.4); c.drawCentredString(0, yy, ln); yy -= 3.1 * mm
            c.setFillColor(col); c.setFont("FB", 19); c.drawCentredString(0, top - band - 8 * mm, ico)
            para(c, sub, -lw / 2 + 1.6 * mm, top - band - 11 * mm, lw - 3.2 * mm, "F", 5, 6, INK, "c")
    c.restoreState()
    # numéro de case (coin, hors rotation) 
    c.setFillColor(GREY); c.setFont("F", 4.5)

def centre(c):
    ix, iy, iw = X0 + C, Y0 + C, S - 2 * C
    c.setFillColor(hx("#FFF9E6")); c.rect(ix, iy, iw, iw, fill=1, stroke=0)
    c.setFillColor(INK); c.setFont("FB", 22); c.drawCentredString(ix + iw / 2, iy + iw - 20 * mm, "MÊMES ALÉAS,")
    c.drawCentredString(ix + iw / 2, iy + iw - 30 * mm, "PAS LES MÊMES VIES")
    c.setFont("FI", 8.5); c.setFillColor(GREY)
    c.drawCentredString(ix + iw / 2, iy + iw - 37 * mm, "Un tour de plateau = une année. Équilibre ton budget, évite la dette qui coûte.")
    # pioches
    decks = [("ALÉAS", "alea"), ("TENTATIONS", "tentation"), ("VIE PRO\nET FAMILLE", "viepro"), ("BANQUE", "banque")]
    dw, dh = 38 * mm, 52 * mm; gap = (iw - 4 * dw) / 5
    for k, (lab, t) in enumerate(decks):
        x = ix + gap + k * (dw + gap); y = iy + iw - 40 * mm - dh - 8 * mm
        rrect(c, x, y, dw, dh, 2 * mm, fill=white, stroke=hx(COL[t]), lw=1.5, dash=(3, 2))
        c.setFillColor(hx(COL[t]))
        for n, ln in enumerate(lab.split("\n")): c.setFont("FB", 8.5); c.drawCentredString(x + dw / 2, y + dh / 2 + 4 * mm - n * 4 * mm, ln)
        c.setFillColor(GREY); c.setFont("F", 5.5); c.drawCentredString(x + dw / 2, y + 4 * mm, "pioche, face cachée")
    # fin de mois
    bx, by, bw, bh = ix + 8 * mm, iy + 8 * mm, iw / 2 - 12 * mm, 70 * mm
    rrect(c, bx, by, bw, bh, 2 * mm, fill=white, stroke=hx(COL["fm"]), lw=1.4)
    c.setFillColor(hx(COL["fm"])); c.setFont("FB", 9); c.drawString(bx + 3 * mm, by + bh - 6 * mm, "FIN DE MOIS : 5 étapes")
    steps = ["1. AGIOS : 5 € par cube rouge, 4 € par cube orange, 15 € par cube noir.",
             "2. REVENU : reçois ton revenu (Karim : lance un dé).",
             "3. DÉPENSES : logement + charges + abonnements + assurance + mensualités + agios. Paye avec billets, puis épargne.",
             "4. S'IL MANQUE DE L'ARGENT : cubes rouges (découvert, tranches de 100 €, tu rends la monnaie). Au-delà du plafond : cubes NOIRS = impayés (+10 € de frais par cube, max 80 €).",
             "5. BILAN : avance d'un cran chaque crédit. Pas de nouveau cube ni de nouveau crédit ce mois-ci ? Pose un cube vert : mois équilibré. Tu peux rembourser des cubes (100 €)."]
    y = by + bh - 10 * mm
    for s in steps: y = para(c, s, bx + 3 * mm, y, bw - 6 * mm, "F", 6.2, 7.6, INK) - 1.2 * mm
    # score
    sx = ix + iw / 2 + 4 * mm; sw = iw / 2 - 12 * mm
    rrect(c, sx, by, sw, bh, 2 * mm, fill=white, stroke=hx(COL["viepro"]), lw=1.4)
    c.setFillColor(hx(COL["viepro"])); c.setFont("FB", 9); c.drawString(sx + 3 * mm, by + bh - 6 * mm, "BILAN FINAL (pas de gagnant)")
    lines = ["Patrimoine net = billets + épargne + bien − dettes",
             "SCORE = patrimoine ÷ 500 + niveau de vie + mois équilibrés",
             "(−5 si dossier de surendettement : 5 cubes noirs)",
             "On compare les progressions : score final − score d'ouverture.",
             "Questions : pourquoi des écarts ? qu'est-ce qui était un choix, qu'est-ce qui ne l'était pas ?"]
    y = by + bh - 10 * mm
    for s in lines: y = para(c, s, sx + 3 * mm, y, sw - 6 * mm, "F", 6.4, 7.8, INK) - 1.5 * mm
    # taux du jeu
    ty = by + bh + 6 * mm
    c.setFillColor(GREY); c.setFont("FI", 6.2)
    c.drawCentredString(ix + iw / 2, ty, "Taux du jeu ≈ 2 à 3 × les taux réels pour que l'effet se voie en un an. Crédit amortissable : 12 %/an, mensualités arrondies aux 5 € supérieurs.")

def build(path):
    c = canvas.Canvas(path, pagesize=landscape(A3))
    c.setTitle("Plateau – Mêmes aléas, pas les mêmes vies"); c.setAuthor("EDUCFI critique")
    # fond
    centre(c)
    for i, cs in enumerate(CASES):
        if i == 0: x, y, w, h, rot = X0 + S - C, Y0, C, C, 0
        elif 1 <= i <= 9: x, y, w, h, rot = X0 + S - C - i * W, Y0, W, C, 0
        elif i == 10: x, y, w, h, rot = X0, Y0, C, C, 0
        elif 11 <= i <= 19: k = i - 10; x, y, w, h, rot = X0, Y0 + C + (k - 1) * W, C, W, -90
        elif i == 20: x, y, w, h, rot = X0, Y0 + S - C, C, C, 0
        elif 21 <= i <= 29: k = i - 20; x, y, w, h, rot = X0 + C + (k - 1) * W, Y0 + S - C, W, C, 180
        elif i == 30: x, y, w, h, rot = X0 + S - C, Y0 + S - C, C, C, 0
        else: k = i - 30; x, y, w, h, rot = X0 + S - C, Y0 + S - C - k * W, C, W, 90
        square(c, i, cs, x, y, w, h, rot)
    # sens de circulation
    c.setFillColor(GREY); c.setFont("FI", 7)
    c.drawString(X0 + S - C - 9 * W, Y0 - 4 * mm, "◀ sens du tour")
    # marges latérales : légende cubes
    lx = 6 * mm; c.setFillColor(INK); c.setFont("FB", 9); c.drawString(lx, PH - 20 * mm, "Les cubes")
    y = PH - 28 * mm
    for name, lab in [("rouge", "Découvert (100 €)"), ("orange", "Revolving (100 €)"), ("noir", "Impayé (100 €)"), ("bleu", "Compte à rebours d'un crédit"), ("vert", "Mois équilibré")]:
        cube(c, lx, y - 3 * mm, 4 * mm, CUBE[name]); c.setFillColor(INK); c.setFont("F", 6.4); c.drawString(lx + 6 * mm, y - 2.2 * mm, lab); y -= 7 * mm
    c.showPage(); c.save()

if __name__ == "__main__":
    import sys; build(sys.argv[1] if len(sys.argv) > 1 else "plateau.pdf")
