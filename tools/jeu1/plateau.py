from pdfcommon import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, A4, landscape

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
 "epargne": ("ÉPARGNE", "♥", "Mets de côté. Retrait : quand tu veux."),
}

MOIS = DATA["MOIS"]
ABR = ["JANV.", "FÉVR.", "MARS", "AVRIL", "MAI", "JUIN", "JUIL.", "AOÛT", "SEPT.", "OCT.", "NOV.", "DÉC."]
def cote_mois(side): return " · ".join(ABR[4 * tour + side] for tour in range(3))
FMTXT = {
 "loyer": ("1 · LOYER\nET CRÉDITS", "⌂", ["Paye ton logement et tes mensualités de crédit.", "Pas assez de billets ? Note le manque sur ta carte : il sera réglé au salaire."]),
 "charges": ("2 · CHARGES", "€", ["Paye charges, abonnements, assurance et aléas durables.", "Pas assez ? Note le manque (réglé au salaire)."]),
 "salaire": ("3 · SALAIRE\nET BILAN", "€", ["Reçois ton revenu. Règle les manques et les agios. Reste un manque : cubes rouges, puis noirs.", "Bilan : pas plus de dette ? Cube vert."]),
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
        sub = {"depart": "Impôts et taxes : paie 1/3 (voir ta carte) à chaque passage, puis mini-bilan. 3e passage = arrivée : bilan final.",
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
        if t in FMTXT:
            title, ico, parts = FMTXT[t]
            c.setFillColor(white); yy = top - 4 * mm
            for ln in title.split("\n"):
                c.setFont("FB", 5.4); c.drawCentredString(0, yy, ln); yy -= 3.1 * mm
            c.setFillColor(col); c.setFont("FB", 5.2); c.drawCentredString(0, top - band - 4.2 * mm, cote_mois(cs["cote"]))
            c.setFillColor(INK); yy = top - band - 8 * mm
            for ptxt in parts: yy = para(c, ptxt, -lw / 2 + 1.5 * mm, yy, lw - 3 * mm, "F", 4.5, 5.4, INK) - 1 * mm
            c.setFillColor(col); c.setFont("FB", 12); c.drawString(lw / 2 - 5.5 * mm, -lh / 2 + 3 * mm, ico)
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
    c.drawCentredString(ix + iw / 2, iy + iw - 37 * mm, "4 côtés = 4 mois. La partie dure 3 tours de plateau = 1 année. Équilibre ton budget, évite la dette qui coûte.")
    # pioches
    decks = [("ALÉAS", "alea"), ("TENTATIONS", "tentation"), ("VIE PRO\nET FAMILLE", "viepro"), ("BANQUE", "banque")]
    dw, dh = 38 * mm, 52 * mm; gap = (iw - 4 * dw) / 5
    for k, (lab, t) in enumerate(decks):
        x = ix + gap + k * (dw + gap); y = iy + iw - 40 * mm - dh - 8 * mm
        rrect(c, x, y, dw, dh, 2 * mm, fill=white, stroke=hx(COL[t]), lw=1.5, dash=(3, 2))
        c.setFillColor(hx(COL[t]))
        for n, ln in enumerate(lab.split("\n")): c.setFont("FB", 8.5); c.drawCentredString(x + dw / 2, y + dh / 2 + 4 * mm - n * 4 * mm, ln)
        c.setFillColor(GREY); c.setFont("F", 5.5); c.drawCentredString(x + dw / 2, y + 4 * mm, "pioche, face cachée")
    # un mois = 3 cases
    bx, by, bw, bh = ix + 8 * mm, iy + 8 * mm, iw / 2 - 12 * mm, 70 * mm
    rrect(c, bx, by, bw, bh, 2 * mm, fill=white, stroke=hx(COL["fm"]), lw=1.4)
    c.setFillColor(hx(COL["fm"])); c.setFont("FB", 9); c.drawString(bx + 3 * mm, by + bh - 6 * mm, "UN MOIS = UN CÔTÉ = 3 CASES")
    steps = ["CASE 2 · LOYER ET CRÉDITS : paye logement + mensualités avec tes billets. Il manque ? Note le manque sur ta carte.",
             "CASE 6 · CHARGES : charges courantes, abonnements, assurance, aléas durables. Même règle pour les manques.",
             "CASE 8 · SALAIRE ET BILAN : reçois ton revenu (Karim : un dé). Règle les manques, puis les agios (5 € / cube rouge, 4 € / orange, 15 € / noir). Reste un manque ? Cubes rouges (tranches de 100 €, plafond de ta carte), au-delà cubes NOIRS = impayés (+10 € de frais par cube, max 80 €). Avance les crédits d'un cran.",
             "MOIS ÉQUILIBRÉ : ta dette n'a pas augmenté sur le mois et aucun nouveau crédit ni impayé ? Pose un cube vert. Tu peux rembourser des cubes (100 €) avec tes billets.",
             "NIVEAU DE VIE < 2 : tu ne peux plus refuser une Tentation (tu choisis seulement comment payer).",
             "ÉPARGNE : jamais dépensée toute seule. Tu choisis de la retirer (sinon : découvert)."]
    y = by + bh - 10 * mm
    for s in steps: y = para(c, s, bx + 3 * mm, y, bw - 6 * mm, "F", 5.8, 7.0, INK) - 1 * mm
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
    c.drawCentredString(ix + iw / 2, ty, "Taux du jeu ≈ 2 à 3 × les taux réels. Crédit amortissable : 12 %/an, mensualités arrondies aux 5 € supérieurs. À chaque Départ : 1/3 des impôts et taxes + mini-bilan.")

def draw_board(c):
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
    c.setFillColor(GREY); c.setFont("FI", 7)
    c.drawString(X0 + S - C - 9 * W, Y0 - 4 * mm, "◀ sens du tour")

def build_a4(path):
    """Plateau en 4 feuilles A4 portrait (2 x 2) : chaque feuille porte un quart de 190 x 190 mm."""
    Q = 190 * mm; Sh = S / 2; K = Q / Sh
    PWa, PHa = A4; qx0, qy0 = 10 * mm, PHa - 10 * mm - Q
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle("Plateau en 4 feuilles A4 – Mêmes aléas, pas les mêmes vies"); c.setAuthor("EDUCFI critique")
    noms = {(0, 1): ("A", "haut gauche"), (1, 1): ("B", "haut droite"), (0, 0): ("C", "bas gauche"), (1, 0): ("D", "bas droite")}
    for (qx, qy) in [(0, 1), (1, 1), (0, 0), (1, 0)]:
        L, nom = noms[(qx, qy)]
        c.saveState()
        p = c.beginPath(); p.rect(qx0, qy0, Q, Q); c.clipPath(p, stroke=0, fill=0)
        c.translate(qx0 - K * (X0 + qx * Sh), qy0 - K * (Y0 + qy * Sh)); c.scale(K, K)
        draw_board(c)
        c.restoreState()
        # traits de coupe (aux 4 coins du quart)
        c.setStrokeColor(hx("#868E96")); c.setLineWidth(0.4)
        for (x, y) in [(qx0, qy0), (qx0 + Q, qy0), (qx0, qy0 + Q), (qx0 + Q, qy0 + Q)]:
            dx = -1 if x == qx0 else 1; dy = -1 if y == qy0 else 1
            c.line(x, y, x + dx * 5 * mm, y); c.line(x, y, x, y + dy * 5 * mm)
        # repère de la feuille + assemblage
        c.setFillColor(INK); c.setFont("FB", 22); c.drawString(qx0, qy0 - 14 * mm, f"Feuille {L}")
        c.setFont("F", 9); c.setFillColor(GREY); c.drawString(qx0 + 38 * mm, qy0 - 14 * mm, f"({nom} du plateau)")
        gx, gy, gs = PWa - 10 * mm - 34 * mm, qy0 - 6 * mm - 34 * mm, 17 * mm
        for (ax, ay), lab in [((0, 1), "A"), ((1, 1), "B"), ((0, 0), "C"), ((1, 0), "D")]:
            cur = (ax, ay) == (qx, qy)
            c.setFillColor(hx("#FFD43B") if cur else hx("#F1F3F5")); c.setStrokeColor(hx("#868E96")); c.setLineWidth(0.6)
            c.rect(gx + ax * gs, gy + ay * gs, gs, gs, fill=1, stroke=1)
            c.setFillColor(INK); c.setFont("FB", 12); c.drawCentredString(gx + ax * gs + gs / 2, gy + ay * gs + gs / 2 - 2 * mm, lab)
        yy = qy0 - 22 * mm
        for t in ["1. Imprime en A4 portrait, taille réelle (100 %, pas « ajuster à la page »).",
                  "2. Découpe chaque feuille exactement sur les traits des coins (carré de 19 cm).",
                  "3. Dispose A B / C D comme sur le schéma, bords contre bords, sans chevauchement.",
                  "4. Colle au dos sur un carton (plateau final : 38 × 38 cm) ou fixe au ruban adhésif.",
                  "Les cases à cheval sur deux feuilles se lisent une fois assemblées."]:
            c.setFillColor(INK); c.setFont("F", 8.6); c.drawString(qx0, yy, t); yy -= 5.6 * mm
        # légende des cubes
        yy -= 3 * mm; c.setFillColor(INK); c.setFont("FB", 9); c.drawString(qx0, yy, "Les cubes"); yy -= 6 * mm
        for name, lab in [("rouge", "Découvert (100 €)"), ("orange", "Revolving (100 €)"), ("noir", "Impayé (100 €)"), ("bleu", "Compte à rebours d'un crédit"), ("vert", "Mois équilibré")]:
            cube(c, qx0, yy - 3 * mm, 4 * mm, CUBE[name]); c.setFillColor(INK); c.setFont("F", 7.6); c.drawString(qx0 + 6 * mm, yy - 2.2 * mm, lab); yy -= 6.4 * mm
        c.showPage()
    c.save()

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
    if len(sys.argv) > 2: build_a4(sys.argv[2])
