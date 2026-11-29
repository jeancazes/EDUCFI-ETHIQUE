from pdfcommon import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

CW, CH = 63 * mm, 88 * mm
PAGE_W, PAGE_H = A4
MX = (PAGE_W - 3 * CW) / 2; MY = (PAGE_H - 3 * CH) / 2
P = DATA["PARAM"]
TAGS = {"telephone": "téléphone", "vehicule": "véhicule", "ordinateur": "ordinateur", "tenue": "tenue", "diplome": "diplôme"}
LOGT = {"locataire": "locataire", "hlm": "logement social", "coloc": "colocation", "proprio": "propriétaire", "heberge": "hébergé"}

def conds(si):
    if not si: return None
    parts = []
    if "possede" in si: parts.append(TAGS[si["possede"]])
    if "possedeTous" in si: parts.append(" ET ".join(TAGS[t] for t in si["possedeTous"]))
    s = "Si tu as : " + ", ".join(parts) if parts else ""
    if "logement" in si: s = "Si tu es : " + " / ".join(LOGT[l] for l in si["logement"])
    if si.get("famille"): s = "Si tu as des enfants"
    if "revenuMax" in si: s = f"Si ton revenu ≤ {eur(si['revenuMax'])}"
    if si.get("aise"): s = "★ Réservé aux familles aisées (Durand, Nadia, Lefèvre) : sinon remets la carte sous la pioche et pioche-en une autre"
    if si.get("statut"): s = "★ Réservé : Nadia et Lefèvre. Sinon remets la carte sous la pioche et pioche-en une autre"
    if si.get("aise") or si.get("statut"): return s
    return s + " – sinon, sans effet."

def effects(card, deck):
    L = []
    if card.get("cout"):
        L.append((f"−{eur(card['cout'])}", "#C92A2A", 16))
        if card.get("assurable"): L.append((f"Assuré : tu paies {eur(P['assuranceFranchise'])}", "#0C8599", 7))
    if card.get("gain"): L.append((f"+{eur(card['gain'])}", "#2B8A3E", 16))
    if card.get("niveau"): L.append((f"Niveau de vie {card['niveau']:+d}".replace("-", "−"), "#7048E8", 9))
    if card.get("durable"):
        d = card["durable"]; sg = "+" if d["montant"] > 0 else "−"
        L.append((f"{sg}{eur(abs(d['montant']))} chaque mois (case Charges)", "#C92A2A" if d["montant"] > 0 else "#2B8A3E", 8))
        L.append((f"pendant {d['mois']} mois : pose {d['mois']} cubes bleus, retires-en un à chaque case Salaire", "#495057", 6.2))
    if card.get("revenu"):
        r = card["revenu"]; sg = "+" if r["montant"] > 0 else "−"
        dur = "définitif" if r["mois"] >= 99 else f"pendant {r['mois']} mois (cubes bleus)"
        L.append((f"Revenu {sg}{eur(abs(r['montant']))} par mois, {dur}", "#2B8A3E" if r["montant"] > 0 else "#C92A2A", 8))
    return L

def face(c, x, y, deck, card, idx):
    col = hx(COL[deck]); 
    rrect(c, x, y, CW, CH, 3 * mm, fill=white, stroke=INK, lw=0.5)
    rrect(c, x + 1.5 * mm, y + 1.5 * mm, CW - 3 * mm, CH - 3 * mm, 2.4 * mm, fill=None, stroke=col, lw=1.2)
    c.setFillColor(col); c.roundRect(x + 1.5 * mm, y + CH - 11 * mm, CW - 3 * mm, 9.5 * mm, 2.4 * mm, fill=1, stroke=0)
    c.rect(x + 1.5 * mm, y + CH - 11 * mm, CW - 3 * mm, 4 * mm, fill=1, stroke=0)
    label = {"tentation": "TENTATION", "alea": "ALÉA", "viepro": "VIE PRO ET FAMILLE", "banque": "BANQUE", "marche": "MARCHÉ"}[deck]
    c.setFillColor(white); c.setFont("FB", 7.5); c.drawString(x + 4.5 * mm, y + CH - 7.8 * mm, label)
    c.setFont("F", 6); c.drawRightString(x + CW - 4.5 * mm, y + CH - 7.6 * mm, f"{idx:02d}")
    ty = y + CH - 14 * mm
    tw = CW - 9 * mm
    if deck == "tentation":
        yb = para(c, card["nom"], x + 4.5 * mm, ty, tw, "FB", 9.5, 11.5, INK, "c")
        if card["prix"] > 0: c.setFillColor(col); c.setFont("FB", 24); c.drawCentredString(x + CW / 2, yb - 22, eur(card["prix"]))
        else: c.setFillColor(col); c.setFont("FB", 22); c.drawCentredString(x + CW / 2, yb - 22, f"{card['mensuel']} €/mois")
        yy = yb - 30
        para(c, "« " + card["slogan"] + " »", x + 4.5 * mm, yy, tw, "FI", 7.5, 9, GREY, "c"); yy -= 22
        badges = []
        if card.get("niveau"): badges.append((f"Niveau de vie +{card['niveau']}", "#7048E8"))
        if card.get("pro"): badges.append((f"Statut pro : {TAGS[card['pro']]}", "#0C8599"))
        if card.get("mensuel") and card["prix"] > 0: badges.append((f"+ {card['mensuel']} €/mois à payer", "#C92A2A"))
        if card["prix"] == 0: badges.append(("Résiliable : rends la carte", "#495057"))
        if card.get("statut"): badges.append(("★ Réservé à Nadia et Lefèvre", "#495057"))
        for t, cc in badges:
            rrect(c, x + 5 * mm, yy - 4.5 * mm, CW - 10 * mm, 5.6 * mm, 1.6 * mm, fill=hx(cc)); c.setFillColor(white); c.setFont("FB", 7); c.drawCentredString(x + CW / 2, yy - 2.6 * mm, t); yy -= 7.4 * mm
        pay = ("Payer : comptant" + (" · crédit 12/24/36 mois" if card["prix"] >= 300 else "") + " · revolving") if card["prix"] > 0 else "Abonnement : tu le paies dès la prochaine case Charges."
        para(c, pay, x + 4 * mm, y + 9 * mm, CW - 8 * mm, "FI", 6.2, 7.4, INK, "c")
    else:
        yb = para(c, card["titre"], x + 4.5 * mm, ty, tw, "FB", 9.2, 11, INK, "c")
        yb -= 3
        yb = para(c, card.get("texte", ""), x + 4.5 * mm, yb, tw, "F", 7.6, 9.2, INK, "c") - 3
        cd = conds(card.get("si"))
        if cd and deck != "viepro_x": yb = para(c, cd, x + 4.5 * mm, yb, tw, "FI", 6.6, 8, "#0C8599" and hx("#0C8599"), "c") - 2
        for t, cc, sz in effects(card, deck):
            if sz >= 14 and (card.get("cout") or card.get("gain")):
                c.setFillColor(hx(cc)); c.setFont("FB", sz); c.drawCentredString(x + CW / 2, yb - sz - 2, t); yb -= sz + 8
            else: yb = para(c, t, x + 4.5 * mm, yb, tw, "FB" if sz >= 8 else "F", sz, sz * 1.2, hx(cc), "c") - 2
    if card.get("note"):
        c.setFillColor(col); c.setFont("FB", 9); c.drawString(x + 4.5 * mm, y + 17.5 * mm if deck != "tentation" else y + 17 * mm, "?")
        para(c, card["note"], x + 9 * mm, y + 20 * mm if deck != "tentation" else y + 19.5 * mm, CW - 14 * mm, "FI", 6.3, 7.5, GREY)

def back(c, x, y, deck):
    col = hx(COL[deck]); rrect(c, x, y, CW, CH, 3 * mm, fill=col, stroke=INK, lw=0.5)
    rrect(c, x + 3 * mm, y + 3 * mm, CW - 6 * mm, CH - 6 * mm, 2 * mm, fill=None, stroke=white, lw=1)
    lab = {"tentation": ["TENTATION", "★"], "alea": ["ALÉA", "⚡"], "viepro": ["VIE PRO", "ET FAMILLE"], "banque": ["BANQUE", "€"], "marche": ["MARCHÉ", "↕"]}[deck]
    c.setFillColor(white); c.setFont("FB", 13); c.drawCentredString(x + CW / 2, y + CH / 2 + 6 * mm, lab[0])
    c.setFont("FB", 13 if deck == "viepro" else 30); c.drawCentredString(x + CW / 2, y + CH / 2 - 8 * mm if deck != "viepro" else y + CH / 2 - 3 * mm, lab[1])
    c.setFont("FI", 6); c.drawCentredString(x + CW / 2, y + 7 * mm, "Mêmes aléas, pas les mêmes vies")

def crop(c, x, y):
    c.setStrokeColor(hx("#ADB5BD")); c.setLineWidth(0.3); c.setDash(1.5, 2); c.rect(x, y, CW, CH, fill=0, stroke=1); c.setDash()

def build(path):
    c = canvas.Canvas(path, pagesize=A4); c.setTitle("Cartes – Mêmes aléas, pas les mêmes vies"); c.setAuthor("EDUCFI critique")
    decks = [("tentation", DATA["TENTATIONS"]), ("alea", DATA["ALEAS"]), ("viepro", DATA["VIEPRO"]), ("banque", DATA["BANQUE"]), ("marche", DATA["MARCHE"])]
    for deck, cards in decks:
        for p0 in range(0, len(cards), 9):
            chunk = cards[p0:p0 + 9]
            for i, card in enumerate(chunk):
                col, row = i % 3, i // 3
                x = MX + col * CW; y = PAGE_H - MY - (row + 1) * CH
                face(c, x, y, deck, card, p0 + i + 1); crop(c, x, y)
            c.setFillColor(GREY); c.setFont("F", 6); c.drawString(MX, 8 * mm, f"RECTO – {deck} – à imprimer en recto-verso (bord long), découper sur les pointillés")
            c.showPage()
            for i in range(len(chunk)):
                col, row = 2 - (i % 3), i // 3
                x = MX + col * CW; y = PAGE_H - MY - (row + 1) * CH
                back(c, x, y, deck); crop(c, x, y)
            c.setFillColor(GREY); c.setFont("F", 6); c.drawString(MX, 8 * mm, "VERSO")
            c.showPage()
    c.save()

if __name__ == "__main__":
    import sys; build(sys.argv[1] if len(sys.argv) > 1 else "cartes.pdf")
