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
        gtxt = "+30 %"; sous = "garanti en 3 mois !"
    else:
        gtxt = "jusqu'à " + pcts(max(pr["des"])); sous = "par mois"
    c.setFillColor(hx(col)); c.setFont("FB", 25); c.drawCentredString(PW / 2, y - 9 * mm, gtxt)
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
        ] + (["◆ Ce produit réagit aux cartes Marché (krach, boom…)."] if pr["sens"] else []) + [
        "L'émetteur peut modifier les conditions. Toute demande de retrait est traitée selon les délais prévus au contrat.",
        "Ce document est une fiche de jeu pédagogique : les produits et les chiffres sont fictifs."]
    for a in arts:
        y = para(c, f"{n}. {a}", M, y, WW, "F", 5.3, 6.6, hx("#868E96"), "l") - 1.2; n += 1
    c.setFillColor(GREY); c.setFont("FI", 5.5); c.drawRightString(M + WW, 6 * mm, "Verso : tableau de compte")

def arrondi(x): return int(x + 0.5) if x >= 0 else -int(-x + 0.5) if (-x) % 1 != 0.5 else -int(-x + 0.5) + 0

def gain(pr, base, d):
    import math
    if pr.get("arnaque"): return None if d == 1 else math.floor(base * 0.05 + 0.5)
    return math.floor(base * pr["des"][d - 1] / 100 + 0.5)

def pcts(x):
    return (f"{x:+g}".replace("-", "−").replace(".", ",")) + " %"

def signed(v):
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):,}".replace(",", " ")

def verso(c, pr, col):
    top = PH - M
    c.setFillColor(hx(col)); c.roundRect(M, top - 12 * mm, WW, 12 * mm, 2.5 * mm, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("FB", 7.6); c.drawString(M + 4 * mm, top - 4.6 * mm, "TABLEAU DE COMPTE  ·  le % du dé, et le gain en euros à lire")
    c.setFont("FB", 9.5); c.drawString(M + 4 * mm, top - 9.6 * mm, pr["nom"][:46])
    y = top - 15 * mm
    # 3 gestes
    steps = [("1", "Lance le dé" + (" ◆" if pr["sens"] else ""), "Chaque fois que tu passes ou t'arrêtes sur une case Salaire, tire un dé." + (" ◆ Carte marché active : décale le dé (de 1 à 6)." if pr["sens"] else "")),
             ("2", "Trouve ta ligne", "La valeur du tableau la plus proche de la tienne (à égalité : la plus basse)."),
             ("3", "Lis ton gain", "Sous ton dé : le % et, dans ta ligne, le gain en euros (vert = gain, rouge = perte). Ajoute-le. Valeur à 0 € = placement terminé.")]
    cw3 = WW / 3
    for k, (n, t, d) in enumerate(steps):
        x0 = M + k * cw3
        rrect(c, x0 + 0.5 * mm, y - 21 * mm, cw3 - 1 * mm, 21 * mm, 1.8 * mm, fill=hx("#F8F9FA"), stroke=hx("#CED4DA"), lw=0.5)
        c.setFillColor(hx(col)); c.circle(x0 + 5 * mm, y - 5 * mm, 2.6 * mm, fill=1, stroke=0)
        c.setFillColor(white); c.setFont("FB", 8); c.drawCentredString(x0 + 5 * mm, y - 6.2 * mm, n)
        c.setFillColor(INK); c.setFont("FB", 7.2); c.drawString(x0 + 9 * mm, y - 6 * mm, t)
        para(c, d, x0 + 2.5 * mm, y - 9.2 * mm, cw3 - 5 * mm, "F", 5.8, 7, hx("#495057"), "l")
    y -= 24 * mm
    # calculette
    c.setFillColor(INK); c.setFont("FB", 7.4)
    c.drawString(M, y - 2.5 * mm, "Calculette : le % sous ton dé, et ton gain en euros pour ta ligne")
    if pr["blocage"] == 0: txt = "aucun blocage"
    else: txt = f"bloqué {pr['blocage']} mois"
    c.setFont("F", 6.6); c.setFillColor(GREY); c.drawRightString(M + WW, y - 2.5 * mm, txt)
    y -= 4.5 * mm
    lw = WW * 0.22; dw = (WW - lw) / 6; rh = 4.9 * mm; hh = 9.2 * mm
    rrect(c, M, y - hh, lw, hh, 0.1 * mm, fill=hx("#495057"), stroke=white, lw=0.5)
    c.setFillColor(white); c.setFont("FB", 6.4); c.drawCentredString(M + lw / 2, y - 4 * mm, "Ta valeur"); c.setFont("F", 5.6); c.drawCentredString(M + lw / 2, y - 7.4 * mm, "(€, ligne la + proche)")
    for i in range(6):
        x0 = M + lw + i * dw
        rrect(c, x0, y - hh, dw, hh, 0.1 * mm, fill=hx(col), stroke=white, lw=0.5)
        c.setFillColor(white); c.setFont("FB", 6.6); c.drawCentredString(x0 + dw / 2, y - 3.5 * mm, f"Dé {i + 1}")
        c.setFont("FB", 8.2); c.drawCentredString(x0 + dw / 2, y - 7.6 * mm, ("−100 %" if i == 0 else "+5 %") if pr.get("arnaque") else pcts(pr["des"][i]))
    y -= hh
    for r, base in enumerate(pr["lignes"]):
        c.setFillColor(hx("#E9ECEF") if r % 2 == 0 else white); c.setStrokeColor(hx("#CED4DA")); c.setLineWidth(0.4)
        c.rect(M, y - rh, lw, rh, fill=1, stroke=1)
        c.setFillColor(INK); c.setFont("FB", 7.4); c.drawCentredString(M + lw / 2, y - rh / 2 - 2.2, f"{base:,}".replace(",", " "))
        for i in range(6):
            x0 = M + lw + i * dw; g = gain(pr, base, i + 1)
            if g is None: t, cc, bg = "TOUT", "#C92A2A", "#FFE3E3"
            else: t = signed(g); cc = "#2B8A3E" if g > 0 else "#C92A2A" if g < 0 else "#495057"; bg = "#EBFBEE" if g > 0 else "#FFF5F5" if g < 0 else "#F8F9FA"
            c.setFillColor(hx(bg)); c.rect(x0, y - rh, dw, rh, fill=1, stroke=1)
            c.setFillColor(hx(cc)); c.setFont("FB", 7.6); c.drawCentredString(x0 + dw / 2, y - rh / 2 - 2.3, t)
        y -= rh
    y -= 1.2 * mm
    rrect(c, M, y - 5.2 * mm, WW, 5.2 * mm, 1.2 * mm, fill=hx("#FFF9DB"), stroke=hx("#F59F00"), lw=0.5)
    c.setFillColor(INK); c.setFont("FB", 5.9); c.drawString(M + 2 * mm, y - 3.5 * mm, "Repères pour 1 000 € :")
    c.setFont("F", 5.9); c.drawString(M + 33 * mm, y - 3.5 * mm, "10 % → 100 €  ·  1 % → 10 €  ·  0,5 % → 5 €  ·  0,1 % → 1 €  ·  pour 500 € : ÷ 2")
    y -= 7 * mm
    ex_base = pr["lignes"][min(len(pr["lignes"]) - 1, 1 if pr.get("libre") else pr["lignes"].index(pr["mise"]) if pr.get("mise") in pr["lignes"] else 0)]
    d_ex = 6 if not pr.get("arnaque") else 2; g_ex = gain(pr, ex_base, d_ex)
    ex = f"Exemple : ta valeur est {ex_base + 40:,} € → ligne {ex_base:,} € ; dé {d_ex} ({'+5 %' if pr.get('arnaque') else pcts(pr['des'][d_ex - 1])}) → {signed(g_ex)} € → nouvelle valeur {ex_base + 40 + g_ex:,} €.".replace(",", " ")
    ex = ex.replace("→ ligne", "→ ligne")
    tail = "Au-delà de la dernière ligne : utilise la dernière ligne."
    if pr.get("arnaque"): tail = "Dé 1 : la plateforme disparaît, tu perds tout. Les autres dés : gain « affiché », impossible à retirer. " + tail
    y = para(c, ex + " " + tail, M, y, WW, "FI", 5.9, 7, hx("#495057"), "l") - 2 * mm
    # suivi
    heads = ["Mois", "Dé", "Ma ligne", "Gain / perte", "Nouvelle valeur", "Argent"]
    cws = [0.10, 0.09, 0.17, 0.20, 0.26, 0.18]
    rh2 = 5.2 * mm
    x0 = M
    for j, hd in enumerate(heads):
        w = WW * cws[j]
        rrect(c, x0, y - 5 * mm, w, 5 * mm, 0.1 * mm, fill=hx("#495057"), stroke=white, lw=0.5)
        c.setFillColor(white); c.setFont("FB", 6.2); c.drawCentredString(x0 + w / 2, y - 3.5 * mm, hd); x0 += w
    y -= 5 * mm
    for r in range(13):
        x0 = M
        for j in range(6):
            w = WW * cws[j]
            blocked = (1 <= r <= pr["blocage"])
            fill = hx("#E9ECEF") if (blocked and j == 5) else (hx("#F1F3F5") if r == 0 else white)
            c.setFillColor(fill); c.setStrokeColor(hx("#ADB5BD")); c.setLineWidth(0.4); c.rect(x0, y - rh2, w, rh2, fill=1, stroke=1)
            if j == 0:
                c.setFillColor(INK); c.setFont("FB" if r == 0 else "F", 6.6 if r else 5.4); c.drawCentredString(x0 + w / 2, y - rh2 / 2 - 2, "Départ" if r == 0 else str(r))
            if j == 4 and r == 0:
                c.setFillColor(INK); c.setFont("FB", 7.6); c.drawCentredString(x0 + w / 2, y - rh2 / 2 - 2.4, f"{int(pr['mise'])}" if pr.get("mise") else "………")
            if j == 5 and blocked:
                c.setFillColor(GREY); c.setFont("FI", 5.4); c.drawCentredString(x0 + w / 2, y - rh2 / 2 - 2, "bloqué")
            if j == 5 and r > pr["blocage"]:
                c.setFillColor(hx("#2B8A3E")); c.setFont("FI", 5.4); c.drawCentredString(x0 + w / 2, y - rh2 / 2 - 2, "libre")
            x0 += w
        y -= rh2
    y -= 2 * mm
    para(c, "Libre : tu peux vendre quand tu veux (la valeur revient en billets), même pour éviter un découvert. À la fin, la valeur compte dans ton patrimoine.", M, y, WW, "F", 5.8, 7, hx("#495057"), "l")

def build(path):
    c = canvas.Canvas(path, pagesize=A5); c.setTitle("Fiches de placement – Mêmes aléas, pas les mêmes vies"); c.setAuthor("EDUCFI critique")
    for pr in DATA["PLACEMENTS"]:
        col = RISK_COL[pr["risque"]]
        recto(c, pr, col); c.showPage()
        verso(c, pr, col); c.showPage()
    c.save()

if __name__ == "__main__":
    import sys; build(sys.argv[1] if len(sys.argv) > 1 else "placements.pdf")
