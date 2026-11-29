from pdfcommon import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A5

PW, PH = A5; M = 8 * mm; WW = PW - 2 * M
RISK_COL = ["#2F9E44", "#0C8599", "#F08C00", "#E8590C", "#C92A2A", "#212529"]
SRI = {"p01": "1/7", "p02": "1/7", "p03": "4/7", "p04": "4/7", "p05": "6/7", "p06": "7/7", "p07": "non évalué", "p08": "2/7"
       }
REF = {"p01": "000 1", "p02": "000 2", "p03": "000 3", "p04": "000 4", "p05": "000 5", "p06": "000 6", "p07": "000 7", "p08": "000 8"}

def pct(x):
    s = f"{x:+g}".replace("-", "−").replace(".", ",")
    return s + " %"

def fixe(pr):
    return f"{eur(pr['mise'])} (mise fixe)" if pr.get("mise") else f"à ta mesure, par tranches de {eur(pr['libre'])}"

def bloc(pr):
    return "aucun blocage" if pr["blocage"] == 0 else f"bloqué {pr['blocage']} mois"

def recto(c, pr, col):
    top = PH - M
    c.setFillColor(hx(col)); c.roundRect(M, top - 30 * mm, WW, 30 * mm, 3 * mm, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("F", 6.5); c.drawString(M + 5 * mm, top - 6.5 * mm, f"CONTRAT DE PLACEMENT n° 2026-{REF[pr['id']]}  ·  {pr['emetteur'].upper()}")
    yb = para(c, pr["nom"], M + 5 * mm, top - 9 * mm, WW - 10 * mm, "FB", 15, 17, white, "l")
    c.setFont("FI", 7); c.setFillColor(hx("#F1F3F5")); c.drawString(M + 5 * mm, top - 26 * mm, "Exemplaire à conserver (ne pas jeter, lire jusqu'au bout)")
    # accroche + gain affiché
    y = top - 36 * mm
    y = para(c, "« " + pr["accroche"] + " »", M + 4 * mm, y, WW - 8 * mm, "FBI", 11.5, 14, hx(col), "c") - 3 * mm
    if pr.get("arnaque"):
        gain = "+30 %"; sous = "garanti en 3 mois !"
    else:
        mx = max(pr["des"]); gain = f"jusqu'à {pct(mx)}"; sous = "par mois"
    c.setFillColor(hx(col)); c.setFont("FB", 25); c.drawCentredString(PW / 2, y - 9 * mm, gain)
    c.setFillColor(INK); c.setFont("F", 9); c.drawCentredString(PW / 2, y - 14.5 * mm, sous)
    y -= 20 * mm
    # en clair
    rrect(c, M, y - 25 * mm, WW, 25 * mm, 2 * mm, fill=hx("#F8F9FA"), stroke=hx(col), lw=1)
    lines = [("Ma mise", fixe(pr)), ("Mon argent est", bloc(pr)), ("Frais d'entrée", eur(pr["frais"]) if pr.get("frais") else "voir conditions")]
    yy = y - 6.5 * mm
    for k, v in lines:
        c.setFillColor(GREY); c.setFont("F", 7.5); c.drawString(M + 4 * mm, yy, k)
        c.setFillColor(INK); c.setFont("FB", 8.5); c.drawRightString(M + WW - 4 * mm, yy, v); yy -= 6.3 * mm
    y -= 31 * mm
    # signature
    c.setFillColor(INK); c.setFont("FB", 8.5); c.drawString(M + 2 * mm, y - 2 * mm, "Je souscris ?")
    for i, t in enumerate(["OUI", "NON"]):
        x0 = M + 32 * mm + i * 22 * mm
        c.setStrokeColor(INK); c.setLineWidth(0.8); c.rect(x0, y - 3.4 * mm, 4.5 * mm, 4.5 * mm, fill=0, stroke=1)
        c.setFont("FB", 8.5); c.drawString(x0 + 6.5 * mm, y - 2 * mm, t)
    c.setFont("F", 7); c.setFillColor(GREY); c.drawString(M + 82 * mm, y - 2 * mm, "Signature :")
    c.setStrokeColor(GREY); c.setLineWidth(0.4); c.line(M + 98 * mm, y - 3 * mm, M + WW - 2 * mm, y - 3 * mm)
    y -= 12 * mm
    # petites lignes
    c.setStrokeColor(hx("#CED4DA")); c.setLineWidth(0.4); c.line(M, y, M + WW, y)
    c.setFillColor(GREY); c.setFont("FB", 5.6); c.drawString(M, y - 6, "INFORMATIONS IMPORTANTES ET CONDITIONS GÉNÉRALES")
    y -= 9
    n = 1
    arts = [f"Indicateur de risque : {SRI[pr['id']]}."] + pr["petites"] + [
        "Les montants affichés sont indicatifs et non contractuels. Les performances passées ne préjugent pas des performances futures.",
        "L'émetteur peut modifier les conditions. Toute demande de retrait est traitée selon les délais prévus au contrat.",
        "Ce document est une fiche de jeu pédagogique : les produits et les chiffres sont fictifs."]
    for a in arts:
        y = para(c, f"{n}. {a}", M, y, WW, "F", 5.3, 6.6, hx("#868E96"), "l") - 1.2; n += 1
    c.setFillColor(GREY); c.setFont("FI", 5.5); c.drawRightString(M + WW, 6 * mm, "Verso : tableau de compte")

def verso(c, pr, col):
    top = PH - M
    c.setFillColor(hx(col)); c.roundRect(M, top - 13 * mm, WW, 13 * mm, 2.5 * mm, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("FB", 8); c.drawString(M + 4 * mm, top - 5 * mm, "TABLEAU DE COMPTE")
    c.setFont("FB", 9.5); c.drawString(M + 4 * mm, top - 10.4 * mm, pr["nom"][:46])
    y = top - 17 * mm
    # règle
    txt = "À chaque case Salaire (fin de mois) : lance 1 dé, lis la variation ci-dessous, calcule ta nouvelle valeur (arrondie à l'euro) et note-la dans le tableau."
    y = para(c, txt, M, y, WW, "F", 7, 8.6, INK, "l") - 2 * mm
    # table du dé
    cw = WW / 6
    c.setFont("FB", 7);
    for i in range(6):
        x0 = M + i * cw
        rrect(c, x0, y - 6 * mm, cw, 6 * mm, 0.1 * mm, fill=hx(col), stroke=white, lw=0.5)
        c.setFillColor(white); c.setFont("FB", 8); c.drawCentredString(x0 + cw / 2, y - 4.2 * mm, f"Dé {i + 1}")
        v = pr["des"][i]
        if pr.get("arnaque"):
            t1 = "−100 %" if i == 0 else "+5 %"; good = i != 0
        else:
            t1 = pct(v); good = v > 0
        cc = "#2B8A3E" if good else ("#C92A2A" if v < 0 else "#495057")
        rrect(c, x0, y - 15 * mm, cw, 9 * mm, 0.1 * mm, fill=hx("#F8F9FA"), stroke=hx("#CED4DA"), lw=0.5)
        c.setFillColor(hx(cc)); c.setFont("FB", 9.5); c.drawCentredString(x0 + cw / 2, y - 12 * mm, t1)
    y -= 17 * mm
    if pr.get("arnaque"):
        y = para(c, "Dé 1 : la plateforme disparaît, tu perds tout. Dés 2 à 6 : « gain » affiché de +5 %, mais impossible à retirer (« dépôt de déblocage » demandé).", M, y, WW, "FI", 6.6, 8, hx("#C92A2A"), "l") - 1.5 * mm
    else:
        sens = pr["sens"]
        if sens:
            sx = str(sens).replace(".", ",")
            y = para(c, f"Cartes marché : ajoute (décalage de la carte × {sx}) à la variation lue ci-dessus. Plus le produit est risqué, plus le choc est fort.", M, y, WW, "FI", 6.6, 8, hx("#495057"), "l") - 1.5 * mm
        else:
            y = para(c, "Ce produit n'est pas touché par les cartes marché.", M, y, WW, "FI", 6.6, 8, hx("#495057"), "l") - 1.5 * mm
    mise = pr.get("mise")
    if mise and not pr.get("arnaque"):
        v6 = pr["des"][5]; ex = round(mise * (1 + v6 / 100))
        y = para(c, f"Exemple : mise {eur(mise)}, dé 6 ({pct(v6)}) → {eur(ex)}.", M, y, WW, "FI", 6.6, 8, GREY, "l") - 1.5 * mm
    elif not mise:
        y = para(c, f"Exemple : mise de 1 000 €, dé 6 ({'+5 %' if pr.get('arnaque') else pct(pr['des'][5])}) → {eur(round(1000 * (1.05 if pr.get('arnaque') else 1 + pr['des'][5] / 100)))}.", M, y, WW, "FI", 6.6, 8, GREY, "l") - 1.5 * mm
    # tableau de suivi
    y -= 1.5 * mm
    heads = ["Mois", "Dé", "Variation lue", "+ marché", "Valeur (€)", "Argent"]
    cws = [0.10, 0.09, 0.20, 0.17, 0.26, 0.18]
    rh = 8.1 * mm
    x0 = M
    for j, hd in enumerate(heads):
        w = WW * cws[j]
        rrect(c, x0, y - 6 * mm, w, 6 * mm, 0.1 * mm, fill=hx("#495057"), stroke=white, lw=0.5)
        c.setFillColor(white); c.setFont("FB", 6.6); c.drawCentredString(x0 + w / 2, y - 4 * mm, hd); x0 += w
    y -= 6 * mm
    for r in range(13):
        x0 = M
        for j in range(6):
            w = WW * cws[j]
            blocked = (1 <= r <= pr["blocage"])
            fill = hx("#E9ECEF") if (blocked and j == 5) else (hx("#F1F3F5") if r == 0 else white)
            c.setFillColor(fill); c.setStrokeColor(hx("#ADB5BD")); c.setLineWidth(0.4); c.rect(x0, y - rh, w, rh, fill=1, stroke=1)
            if j == 0:
                c.setFillColor(INK); c.setFont("FB" if r == 0 else "F", 7 if r else 5.8); c.drawCentredString(x0 + w / 2, y - rh / 2 - 2, "Départ" if r == 0 else str(r))
            if j == 4 and r == 0:
                c.setFillColor(INK); c.setFont("FB", 8); c.drawCentredString(x0 + w / 2, y - rh / 2 - 2.5, f"{int(pr['mise'])}" if pr.get("mise") else "………")
            if j == 5 and blocked:
                c.setFillColor(GREY); c.setFont("FI", 5.6); c.drawCentredString(x0 + w / 2, y - rh / 2 - 2, "bloqué")
            if j == 5 and r > pr["blocage"]:
                c.setFillColor(hx("#2B8A3E")); c.setFont("FI", 5.6); c.drawCentredString(x0 + w / 2, y - rh / 2 - 2, "libre")
            x0 += w
        y -= rh
    y -= 2.5 * mm
    para(c, "Libre = tu peux vendre quand tu veux : la valeur revient en billets (tu peux aussi vendre quand tu manques d'argent, avant de passer à découvert). À la fin de la partie, la valeur du placement compte dans ton patrimoine.", M, y, WW, "F", 6.3, 7.6, hx("#495057"), "l")

def build(path):
    c = canvas.Canvas(path, pagesize=A5); c.setTitle("Fiches de placement – Mêmes aléas, pas les mêmes vies"); c.setAuthor("EDUCFI critique")
    for pr in DATA["PLACEMENTS"]:
        col = RISK_COL[pr["risque"]]
        recto(c, pr, col); c.showPage()
        verso(c, pr, col); c.showPage()
    c.save()

if __name__ == "__main__":
    import sys; build(sys.argv[1] if len(sys.argv) > 1 else "placements.pdf")
