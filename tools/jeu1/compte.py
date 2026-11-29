from pdfcommon import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

PW, PH = A4; M = 10 * mm; WW = PW - 2 * M
P = DATA["PARAM"]
LOG = {"heberge": "Hébergé(e)", "coloc": "Colocation", "locataire": "Locataire", "hlm": "Logement social", "proprio": "Propriétaire"}
TAGS = [("telephone", "Téléphone"), ("vehicule", "Véhicule"), ("ordinateur", "Ordinateur"), ("tenue", "Tenue"), ("diplome", "Diplôme")]

def titled(c, x, ytop, w, h, title, col):
    rrect(c, x, ytop - h, w, h, 2 * mm, fill=white, stroke=hx(col), lw=1.2)
    c.setFillColor(hx(col)); c.roundRect(x, ytop - 6 * mm, w, 6 * mm, 2 * mm, fill=1, stroke=0); c.rect(x, ytop - 6 * mm, w, 3 * mm, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("FB", 7.6); c.drawString(x + 2.5 * mm, ytop - 4.2 * mm, title)

def slots(c, x, y, n, s, gap, col=None, grey_from=None, fill_n=0, cubecol=None):
    for i in range(n):
        xx = x + i * (s + gap)
        g = grey_from is not None and i >= grey_from
        c.setStrokeColor(hx(col or "#495057")); c.setLineWidth(0.7); c.setFillColor(hx("#E9ECEF") if g else white)
        c.rect(xx, y, s, s, fill=1, stroke=1)
        if g:
            c.setStrokeColor(hx("#ADB5BD")); c.setLineWidth(0.4); c.line(xx, y, xx + s, y + s)
        if i < fill_n and cubecol: cube(c, xx + 1.5, y + 1.5, s - 3, cubecol)

def page(c, pr):
    ouv_pat = pr["solde"] + pr["epargne"] - sum(round(cr["P"] * (cr["n"] - cr["k"]) / cr["n"]) for cr in pr["credits"])
    ouv = round((ouv_pat / P["scoreDiv"] + pr["niveau"]) * 10) / 10
    top = PH - M
    # En-tête
    c.setFillColor(hx("#1F3A5F")); c.roundRect(M, top - 22 * mm, WW, 22 * mm, 3 * mm, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("FB", 15); c.drawString(M + 5 * mm, top - 10 * mm, pr["nom"].upper())
    c.setFont("F", 8.5); c.drawString(M + 5 * mm, top - 16 * mm, f"{pr['titre']} · {pr['age']} ans")
    c.setFont("FB", 8); c.drawRightString(M + WW - 5 * mm, top - 9 * mm, "CARTE DE COMPTE")
    c.setFont("F", 6.5); c.drawRightString(M + WW - 5 * mm, top - 14 * mm, "Mêmes aléas, pas les mêmes vies")
    para(c, pr["texte"], M + 90 * mm, top - 5 * mm, 70 * mm, "FI", 6.6, 8, hx("#DEE2E6"), "l") if False else None
    y = top - 26 * mm
    # Bloc 1 : chaque fin de mois
    h1 = 73 * mm; w1 = 100 * mm
    titled(c, M, y, w1, h1, "MON BUDGET D'UN MOIS (cases 2, 6 et 8)", "#1F3A5F")
    rows = [("Revenu", (f"{pr['revenu']}" + (" (variable : dé)" if pr['variable'] else "")) + " €", "+"),
            (f"Logement ({LOG[pr['logement']['type']]})", f"{pr['logement']['loyer']} €", "−"),
            ("Charges courantes", f"{pr['charges']} €", "−"),
            ("Mensualités de crédit", (f"{sum(cr['mens'] for cr in pr['credits'])} €" if pr['credits'] else "0 €"), "−"),
            ("Abonnements et véhicule achetés", "____ €", "−"), ("Assurance (25 € si souscrite)", "____ €", "−"),
            ("Aléas durables (cartes à cubes bleus)", "____ €", "±"), ("Agios et pénalités (case 8)", "____ €", "−"),
            ("Manque noté (réglé au salaire)", "____ €", "·")]
    yy = y - 11 * mm
    for lab, val, sg in rows:
        c.setFillColor(INK); c.setFont("F", 7.4); c.drawString(M + 3 * mm, yy, f"{sg}  {lab}"); c.setFont("FB", 7.4); c.drawRightString(M + w1 - 3 * mm, yy, val); yy -= 5.4 * mm
        c.setStrokeColor(hx("#DEE2E6")); c.setLineWidth(0.3); c.line(M + 3 * mm, yy + 3.6 * mm, M + w1 - 3 * mm, yy + 3.6 * mm)
    c.setFont("FB", 8); c.setFillColor(hx("#1F3A5F")); c.drawString(M + 3 * mm, yy - 1 * mm, "= Reste à vivre du mois :"); c.drawRightString(M + w1 - 3 * mm, yy - 1 * mm, "________ €")
    reste = pr["revenu"] - pr["logement"]["loyer"] - pr["charges"] - sum(cr["mens"] for cr in pr["credits"])
    c.setFont("FI", 6.2); c.setFillColor(GREY); c.drawString(M + 3 * mm, yy - 5 * mm, f"Au départ : environ {reste} € par mois, avant achats, assurance et aléas.")
    tiers = round(pr["impots"] / 3 / 10) * 10
    c.setFont("FB", 6.4); c.setFillColor(hx("#C92A2A")); c.drawString(M + 3 * mm, yy - 9.6 * mm, f"À chaque DÉPART : impôts et taxes {tiers} € (+ 80 € si proprio)")
    # Bloc 2 : niveau de vie + statut
    x2 = M + w1 + 4 * mm; w2 = WW - w1 - 4 * mm
    titled(c, x2, y, w2, h1, "NIVEAU DE VIE ET STATUT PRO", "#7048E8")
    c.setFillColor(INK); c.setFont("F", 6.6); c.drawString(x2 + 3 * mm, y - 11 * mm, "Pose un cube sur ton niveau (0 à 12). Il monte avec les achats,")
    c.drawString(x2 + 3 * mm, y - 14.6 * mm, "le temps libre ; il baisse avec les heures supp', la fatigue.")
    s = 6.2 * mm; g = 0.6 * mm; tx = x2 + 3 * mm
    for i in range(13):
        xx = tx + i * (s + g) if i < 7 else tx + (i - 7) * (s + g)
        yy2 = y - 24 * mm if i < 7 else y - 31.5 * mm
        c.setStrokeColor(hx("#7048E8")); c.setLineWidth(0.8); c.setFillColor(hx("#F3F0FF")); c.rect(xx, yy2, s, s, fill=1, stroke=1)
        c.setFillColor(hx("#7048E8")); c.setFont("FB", 7); c.drawCentredString(xx + s / 2, yy2 + 1.8 * mm, str(i))
        if i == pr["niveau"]: cube(c, xx + 0.9 * mm, yy2 + 0.9 * mm, s - 1.8 * mm, CUBE["vert"]); c.setFillColor(white); c.setFont("FB", 7); c.drawCentredString(xx + s / 2, yy2 + 1.8 * mm, str(i))
    c.setFillColor(INK); c.setFont("FB", 7); c.drawString(x2 + 3 * mm, y - 41 * mm, "Statut pro (objets utiles pour décrocher un travail)")
    xx = x2 + 3 * mm
    for k, lab in TAGS:
        c.setStrokeColor(hx("#0C8599")); c.setLineWidth(0.8); c.setFillColor(hx("#E3FAFC") if k in pr["items"] else white); c.rect(xx, y - 51 * mm, 4 * mm, 4 * mm, fill=1, stroke=1)
        if k in pr["items"]: c.setFillColor(hx("#0C8599")); c.setFont("FB", 8); c.drawString(xx + 0.5 * mm, y - 50.4 * mm, "✓")
        c.setFillColor(INK); c.setFont("F", 5.2); c.drawString(xx + 5 * mm, y - 50.2 * mm, lab); xx += 16 * mm
    c.setFont("FI", 5.8); c.setFillColor(GREY); c.drawString(x2 + 3 * mm, y - 58 * mm, "Coche un objet quand tu l'achètes. Il reste à toi jusqu'à la fin.")
    # Dettes
    y2 = y - h1 - 4 * mm; h2 = 44 * mm
    titled(c, M, y2, WW, h2, "MES DETTES : un cube = 100 €", "#C92A2A")
    s = 7 * mm; g = 1.1 * mm
    c.setFillColor(INK); c.setFont("FB", 7); c.drawString(M + 3 * mm, y2 - 10.5 * mm, f"DÉCOUVERT (cubes rouges) – plafond autorisé : {pr['plafond']} cubes – agios 5 € par cube et par mois")
    slots(c, M + 3 * mm, y2 - 19 * mm, 12, s, g, "#E03131", grey_from=pr["plafond"])
    c.setFont("FI", 5.8); c.setFillColor(GREY); c.drawString(M + 3 * mm + 12 * (s + g) + 1 * mm, y2 - 14.6 * mm, "cases grisées : au-delà de ton plafond,")
    c.drawString(M + 3 * mm + 12 * (s + g) + 1 * mm, y2 - 17.8 * mm, "la banque refuse : le manque devient un IMPAYÉ.")
    c.setFillColor(INK); c.setFont("FB", 7); c.drawString(M + 3 * mm, y2 - 27 * mm, "IMPAYÉS (noirs) : 15 €/cube/mois + 10 € frais")
    slots(c, M + 3 * mm, y2 - 36 * mm, 10, s, g, "#212529")
    c.setFillColor(INK); c.setFont("FB", 7); c.drawString(M + 100 * mm, y2 - 27 * mm, "REVOLVING (orange) : 4 €/cube/mois")
    slots(c, M + 100 * mm, y2 - 36 * mm, 8, s, g, "#F08C00")
    c.setFillColor(GREY); c.setFont("FI", 5.8); c.drawString(M + 100 * mm, y2 - 38.8 * mm, "Jamais de fin programmée : rembourser un cube = 100 € d'un coup.")
    # Crédits
    y3 = y2 - h2 - 4 * mm; h3 = 46 * mm; wc = (WW - 2 * 3 * mm) / 3
    for i in range(3):
        cr = pr["credits"][i] if i < len(pr["credits"]) else None
        x = M + i * (wc + 3 * mm)
        titled(c, x, y3, wc, h3, f"CRÉDIT {i + 1} (amortissable)", "#1C7ED6")
        c.setFillColor(INK); c.setFont("F", 6.2)
        c.drawString(x + 2.5 * mm, y3 - 10.5 * mm, "Objet : " + (cr["nom"] if cr else "________________"))
        c.drawString(x + 2.5 * mm, y3 - 15 * mm, "Montant : " + (f"{cr['P']} €" if cr else "______ €") + "   Mensualité : " + (f"{cr['mens']} €" if cr else "____ €"))
        c.drawString(x + 2.5 * mm, y3 - 19.5 * mm, "Durée : " + (f"{cr['n']} mois (reste {cr['n'] - cr['k']})" if cr else "____ mois"))
        para(c, "1 cube bleu sur le mois en cours ; avance-le d'1 à chaque case Salaire.", x + 2.5 * mm, y3 - 21.5 * mm, wc - 5 * mm, "FI", 5.6, 6.6, GREY)
        s2 = 4.2 * mm
        for j in range(36):
            r, k = j // 12, j % 12
            xx = x + 2.5 * mm + k * (s2 + 0.35 * mm); yy2 = y3 - 29.5 * mm - r * (s2 + 0.9 * mm) - s2 * 0.2
            c.setStrokeColor(hx("#1C7ED6")); c.setLineWidth(0.5); c.setFillColor(white); c.rect(xx, yy2, s2, s2, fill=1, stroke=1)
            c.setFillColor(GREY); c.setFont("F", 4); c.drawCentredString(xx + s2 / 2, yy2 + 1.3 * mm, str(j + 1))
            if cr and j == cr["k"]: cube(c, xx + 0.6, yy2 + 0.6, s2 - 1.2, CUBE["bleu"])
    # Bas : logement / assurance / argent / mois / bilan
    y4 = y3 - h3 - 4 * mm; h4 = y4 - M
    wl = 62 * mm
    titled(c, M, y4, wl, h4, "LOGEMENT ET ASSURANCE", "#8D5524")
    ly = y4 - 12 * mm
    for k, lab in [("heberge", "Hébergé (−1 niveau) 0 €"), ("coloc", "Colocation (−1 niveau) 350 €"), ("locataire", "Locataire T2 750 €"), ("hlm", "Logement social 450 € (dé 5-6)"), ("proprio", "Propriétaire : 540 € + 150 €")]:
        chk = pr["logement"]["type"] == k
        c.setStrokeColor(hx("#8D5524")); c.setLineWidth(0.8); c.setFillColor(white); c.circle(M + 5 * mm, ly + 1 * mm, 1.8 * mm, fill=1, stroke=1)
        if chk: c.setFillColor(hx("#8D5524")); c.circle(M + 5 * mm, ly + 1 * mm, 1 * mm, fill=1, stroke=0)
        c.setFillColor(INK); c.setFont("F", 6.6); c.drawString(M + 9 * mm, ly, lab); ly -= 5.2 * mm
    c.setFont("FI", 5.4); c.setFillColor(GREY)
    c.drawString(M + 3 * mm, ly - 0.5 * mm, "Changer : 100 € de déménagement (sauf acheter).")
    c.drawString(M + 3 * mm, ly - 3.6 * mm, "Acheter : apport 10 000 € + notaire 7 000 €, prêt 90 000 €.")
    c.setStrokeColor(hx("#0C8599")); c.setLineWidth(0.8); c.setFillColor(white); c.rect(M + 3 * mm, ly - 11.5 * mm, 4 * mm, 4 * mm, fill=1, stroke=1)
    c.setFillColor(INK); c.setFont("FB", 6.6); c.drawString(M + 9 * mm, ly - 10.4 * mm, "Assurance : 25 €/mois, franchise 50 €")
    c.setFont("FI", 5.4); c.setFillColor(GREY); c.drawString(M + 9 * mm, ly - 13.6 * mm, "Coche à la case Assurance (tu peux aussi décocher).")
    xm = M + wl + 4 * mm; wm = WW - wl - 4 * mm
    titled(c, xm, y4, wm, 33 * mm, "MON ARGENT", "#2F9E44")
    hb = 17 * mm
    items = [("BILLETS", f"{pr['solde']} € au départ (½ salaire)"), ("ÉPARGNE", f"{pr['epargne']} € (retrait volontaire)"), ("COÛT DE L'ARGENT", "agios, pénalités, frais")]
    if pr.get("aise"): items.append(("PLACEMENTS", "fiches posées ici"))
    wb = (wm - 6 * mm - 1.5 * mm * (len(items) - 1)) / len(items)
    for i, (lab, val) in enumerate(items):
        bx = xm + 3 * mm + i * (wb + 1.5 * mm)
        rrect(c, bx, y4 - 11 * mm - hb, wb, hb, 1.6 * mm, fill=None, stroke=hx("#2F9E44"), lw=0.8, dash=(2, 1.5))
        c.setFillColor(hx("#2F9E44")); c.setFont("FB", 6.6 if len(items) == 3 else 5.6); c.drawCentredString(bx + wb / 2, y4 - 15 * mm, lab)
        c.setFillColor(GREY); c.setFont("FI", 5.8 if len(items) == 3 else 4.9)
        if len(items) == 3: c.drawCentredString(bx + wb / 2, y4 - 19.5 * mm, val)
        else:
            for k, ln in enumerate(wrap(val, "FI", 4.9, wb - 2 * mm)): c.drawCentredString(bx + wb / 2, y4 - 19.2 * mm - k * 2.4 * mm, ln)
    y5 = y4 - 36 * mm; h5 = y5 - M
    titled(c, xm, y5, wm, h5, f"MOIS ÉQUILIBRÉS ET BILAN – score d'ouverture : {ouv}", "#E8590C")
    c.setFillColor(INK); c.setFont("F", 5.8); c.drawString(xm + 3 * mm, y5 - 10.2 * mm, "Mois sans hausse de dette (cubes) ni nouveau crédit : cube vert.")
    mm_ = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    for i in range(12):
        cx = xm + 6 * mm + i * ((wm - 12 * mm) / 11)
        c.setStrokeColor(hx("#2F9E44")); c.setLineWidth(0.8); c.setFillColor(white); c.circle(cx, y5 - 16 * mm, 2.9 * mm, fill=1, stroke=1)
        c.setFillColor(GREY); c.setFont("F", 5.2); c.drawCentredString(cx, y5 - 15.4 * mm, mm_[i])
    c.setFillColor(INK); c.setFont("FB", 6.6); yb = y5 - 23 * mm
    lines = ["BILANS : à chaque passage par DÉPART (impôts payés d'abord)",
             "1er passage : patrimoine ______ €   niveau ____   coût de l'argent ______ €",
             "2e passage : patrimoine ______ €   niveau ____   coût de l'argent ______ €",
             "ARRIVÉE (3e passage) : patrimoine ______ €  niveau ____  mois équilibrés ____  coût ______ €",
             "SCORE = patrimoine ÷ 500 + niveau + mois équilibrés (−5 si dossier) : ______",
             "PROGRESSION = score final − score d'ouverture : ______"]
    for i, t in enumerate(lines):
        c.setFont("FB" if i in (0, 5) else "F", 6.0); c.drawString(xm + 3 * mm, yb, t); yb -= 4.2 * mm
    c.showPage()

def build(path):
    c = canvas.Canvas(path, pagesize=A4); c.setTitle("Cartes de compte – profils"); c.setAuthor("EDUCFI critique")
    for pr in DATA["PROFILS"]: page(c, pr)
    c.save()

if __name__ == "__main__":
    import sys; build(sys.argv[1] if len(sys.argv) > 1 else "compte.pdf")
