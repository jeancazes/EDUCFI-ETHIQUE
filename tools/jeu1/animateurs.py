"""Fiche A4 recto : présentation des 4 activités + quiz commun, avec QR code vers le site portail.
Usage : python3 animateurs.py [sortie.pdf] [url]"""
import sys
import segno
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from pdfcommon import INK, GREY, LIGHT, hx, wrap  # noqa: F401  (enregistre aussi les polices)

URL = sys.argv[2] if len(sys.argv) > 2 else "https://lelaboratoirefabuleux.com/EducfiEthique/"
OUT = sys.argv[1] if len(sys.argv) > 1 else "animateurs.pdf"
W, H = A4
M = 12 * mm
LINE = hx("#495057")

ACT = [
    dict(t="Mêmes aléas, pas les mêmes vies", th="Budget",
         fmt="40 min · jeu de plateau · tables de 9 (4 familles de 2 + 1 banquier)",
         obj="Voir que les mêmes aléas (loyer, panne, tentation) pèsent différemment selon la marge de chacun. Lire un budget, comparer des scores sans gagnant.",
         q="Pourquoi un même imprévu ne coûte-t-il pas la même chose à tout le monde ?",
         mat="Plateau A3 (1 par table), cartes (5 pioches), cartes de compte, billets et cubes, fiches de placement, règles, 1 dé, pions. Option : simulateur en ligne.",
         vig="Les familles sont fictives : ne pas demander aux élèves de comparer avec la leur. Les familles aisées ont aussi des soucis, d'un autre ordre."),
    dict(t="La journée des frais", th="Banque et moyens de paiement",
         fmt="20 min · jeu web · seul ou en binôme · tablette ou ordinateur",
         obj="Comprendre frais d'incident, découvert, droit au compte, offre clientèle fragile, mobilité bancaire. Savoir quelles questions poser à sa banque.",
         q="Camille a-t-elle mal géré son argent, ou le système lui coûte-t-il plus cher parce qu'elle a peu ?",
         mat="Une tablette ou un ordinateur par élève ou binôme. Code de classe écrit au tableau (le suivi est facultatif).",
         vig="Chaque élève ne croise pas toutes les informations (messages d'amies, café) : le quiz final le signale. Ne pas donner les réponses avant le bilan."),
    dict(t="Le crédit, qui gagne ?", th="Épargne et crédit",
         fmt="40 min · jeu de plateau à 3 rôles (ménage, banquier, observateur) · groupes de 3",
         obj="Comparer acheter à crédit, attendre ou renoncer. Voir le coût réel d'un crédit et ce que la banque y gagne selon le profil.",
         q="Le crédit coûte-t-il le même prix à tout le monde, et qui y gagne ?",
         mat="PDF imprimé : plateau A3 ou A4, cartes Profil ×2, cartes Contrat, fiche Banquier recto-verso. Pions, jetons, billets du jeu 1, 1 dé par groupe.",
         vig="Le banquier est un rôle, pas un jugement : débriefer le système, pas l'élève. Il répond honnêtement mais ne propose pas « attendre » de lui-même."),
    dict(t="Arnaque ou pas ?", th="Arnaques et consommation",
         fmt="20 à 30 min · escape game web · seul ou en binôme · tablette ou ordinateur",
         obj="Repérer les indices d'une arnaque (urgence, secret, virement) et les pièges légaux. Savoir à qui signaler.",
         q="Est-ce à chacun de faire attention tout seul, ou faut-il des règles pour que les entreprises soient claires ?",
         mat="Une tablette ou un ordinateur par élève ou binôme. Option : projeter un document et faire voter la classe avant le verdict.",
         vig="Rien n'est souligné : les erreurs de repérage sont comptées dans le score d'enquêteur, à dédramatiser. Rester sur les cas du jeu, pas sur le vécu des élèves."),
]

QUIZ = [
    ("Deux familles reçoivent le même imprévu de 150 €. Pourquoi ne s'en sortent-elles pas pareil ?",
     ["l'une est plus malchanceuse", "elles n'ont pas la même marge (reste à vivre, épargne)", "l'une a mal joué"], 1),
    ("Qui paie le plus souvent le plus de frais d'incident bancaire ?",
     ["ceux qui ont peu d'argent et un compte souvent à découvert", "ceux qui ont beaucoup d'argent", "tout le monde pareil"], 0),
    ("Le crédit coûte-t-il le même prix à tout le monde ?",
     ["oui, le taux est fixé par la loi", "oui, seul le montant compte", "non : le coût dépend du profil et du contrat choisi"], 2),
    ("Un SMS promet « +30 % garanti en 1 mois ». Que fais-tu ?",
     ["je donne mon code de carte pour vérifier", "je ne réponds pas et je transfère le SMS au 33700", "je vire 100 € pour tester"], 1),
]


def para(c, x, y, text, font, size, width, lead=None, color=INK):
    lead = lead or size * 1.28
    c.setFillColor(color); c.setFont(font, size)
    for ln in wrap(text, font, size, width):
        c.drawString(x, y, ln); y -= lead
    return y


def label_para(c, x, y, label, text, width, size=7.3):
    c.setFont("FB", size); c.setFillColor(INK); c.drawString(x, y, label)
    lw = c.stringWidth(label + " ", "FB", size)
    # première ligne après l'étiquette, suite sous l'étiquette
    words = text.split(" "); first = ""; rest = list(words)
    while rest and c.stringWidth((first + " " + rest[0]).strip(), "F", size) <= width - lw:
        first = (first + " " + rest.pop(0)).strip()
    c.setFont("F", size); c.drawString(x + lw, y, first)
    y -= size * 1.28
    if rest:
        y = para(c, x, y, " ".join(rest), "F", size, width, size * 1.28)
    return y


def qr(c, x, y, size, url):
    q = segno.make(url, error="m", micro=False)
    n = len(q.matrix) + 2 * 2           # 2 modules de marge blanche
    u = size / n
    c.setFillColor(hx("#FFFFFF")); c.rect(x, y, size, size, stroke=0, fill=1)
    c.setFillColor(hx("#000000"))
    for r, row in enumerate(q.matrix):
        for k, v in enumerate(row):
            if v: c.rect(x + (k + 2) * u, y + size - (r + 3) * u, u + 0.15, u + 0.15, stroke=0, fill=1)


def _lw(c, w=0.9):
    c.setStrokeColor(INK); c.setFillColor(INK); c.setLineWidth(w)


def _glyph(c, cx, cy, txt, size, font="FB"):
    c.setFont(font, size); c.setFillColor(INK); c.drawCentredString(cx, cy - size * 0.35, txt)


def icon(c, kind, cx, cy, r, w=0.9):
    """Petits pictogrammes vectoriels noir et blanc (r = demi-taille)."""
    _lw(c, w)
    if kind == "die":
        c.roundRect(cx - r, cy - r, 2 * r, 2 * r, r * 0.32, stroke=1, fill=0)
        for dx, dy in [(-.5, -.5), (.5, -.5), (0, 0), (-.5, .5), (.5, .5)]:
            c.circle(cx + dx * r, cy + dy * r, r * 0.14, stroke=0, fill=1)
    elif kind == "card":
        c.roundRect(cx - 1.15 * r, cy - 0.78 * r, 2.3 * r, 1.56 * r, r * 0.22, stroke=1, fill=0)
        c.rect(cx - 1.15 * r, cy + 0.12 * r, 2.3 * r, 0.3 * r, stroke=0, fill=1)
        c.rect(cx - 0.9 * r, cy - 0.5 * r, 0.55 * r, 0.38 * r, stroke=1, fill=0)
    elif kind == "pct":
        c.circle(cx, cy, r, stroke=1, fill=0)
        c.circle(cx, cy, r * 0.8, stroke=1, fill=0)
        _glyph(c, cx, cy, "%", r * 1.15)
    elif kind == "loupe":
        c.circle(cx - 0.2 * r, cy + 0.2 * r, 0.72 * r, stroke=1, fill=0)
        c.setLineWidth(w * 2.2); c.setLineCap(1)
        c.line(cx + 0.32 * r, cy - 0.32 * r, cx + 0.95 * r, cy - 0.95 * r)
        c.setLineCap(0); _lw(c, w)
        _glyph(c, cx - 0.2 * r, cy + 0.2 * r, "?", r * 0.95)
    elif kind == "clock":
        c.circle(cx, cy, r, stroke=1, fill=0)
        c.line(cx, cy, cx, cy + 0.65 * r); c.line(cx, cy, cx + 0.45 * r, cy - 0.2 * r)
    elif kind == "target":
        c.circle(cx, cy, r, stroke=1, fill=0); c.circle(cx, cy, r * 0.6, stroke=1, fill=0)
        c.circle(cx, cy, r * 0.22, stroke=0, fill=1)
    elif kind == "bubble":
        c.roundRect(cx - r, cy - 0.5 * r, 2 * r, 1.4 * r, r * 0.35, stroke=1, fill=0)
        p = c.beginPath(); p.moveTo(cx - 0.5 * r, cy - 0.5 * r); p.lineTo(cx - 0.7 * r, cy - 1.0 * r); p.lineTo(cx - 0.05 * r, cy - 0.5 * r)
        c.setFillColor(hx("#FFFFFF")); c.drawPath(p, stroke=1, fill=1)
        c.setStrokeColor(hx("#FFFFFF")); c.setLineWidth(w * 1.6); c.line(cx - 0.62 * r, cy - 0.5 * r, cx - 0.12 * r, cy - 0.5 * r)
        _lw(c, w); _glyph(c, cx, cy + 0.2 * r, "?", r * 1.05)
    elif kind == "box":
        c.rect(cx - r, cy - 0.75 * r, 2 * r, 1.05 * r, stroke=1, fill=0)
        c.rect(cx - 1.1 * r, cy + 0.3 * r, 2.2 * r, 0.42 * r, stroke=1, fill=0)
        c.rect(cx - 0.3 * r, cy - 0.2 * r, 0.6 * r, 0.25 * r, stroke=1, fill=0)
    elif kind == "warn":
        p = c.beginPath(); p.moveTo(cx, cy + r); p.lineTo(cx + 1.12 * r, cy - 0.8 * r); p.lineTo(cx - 1.12 * r, cy - 0.8 * r); p.close()
        c.setLineJoin(1); c.drawPath(p, stroke=1, fill=0); c.setLineJoin(0)
        _glyph(c, cx, cy - 0.18 * r, "!", r * 1.05)
    elif kind == "quiz":
        c.circle(cx, cy, r, stroke=1, fill=0); _glyph(c, cx, cy, "?", r * 1.3)
    elif kind == "qr":
        for dx, dy in [(-.6, .6), (.6, .6), (-.6, -.6)]:
            c.rect(cx + dx * r - 0.4 * r, cy + dy * r - 0.4 * r, 0.8 * r, 0.8 * r, stroke=1, fill=0)
            c.rect(cx + dx * r - 0.15 * r, cy + dy * r - 0.15 * r, 0.3 * r, 0.3 * r, stroke=0, fill=1)
        c.rect(cx + 0.35 * r, cy - 0.85 * r, 0.3 * r, 0.3 * r, stroke=0, fill=1)
        c.rect(cx + 0.8 * r, cy - 0.5 * r, 0.3 * r, 0.3 * r, stroke=0, fill=1)


def rrect(c, x, y, w, h, r, fill=None, stroke=None, lw=1):
    if fill: c.setFillColor(hx(fill) if isinstance(fill, str) else fill)
    if stroke: c.setStrokeColor(hx(stroke) if isinstance(stroke, str) else stroke); c.setLineWidth(lw)
    c.roundRect(x, y, w, h, r, stroke=1 if stroke else 0, fill=1 if fill else 0)


ICO = ["die", "card", "pct", "loupe"]
IND = 5 * mm     # retrait du texte à droite du petit logo de rubrique


def build(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle("EDUCFI critique – fiche animateurs"); c.setAuthor("EDUCFI critique")
    c.setStrokeColor(INK); c.setLineWidth(2.2); c.line(M, H - 7 * mm, W - M, H - 7 * mm)
    y = H - M - 5 * mm
    c.setFillColor(INK); c.setFont("FB", 20); c.drawString(M, y, "EDUCFI, avec un regard critique")
    y -= 7 * mm
    c.setFont("F", 10); c.drawString(M, y, "Fiche pour les animateurs et les personnes qui encadrent le projet · classe de 4e")
    y -= 6.5 * mm
    xx = M
    for t in ["Qui décide ?", "Qui gagne ?", "Qu'est-ce qui dépend de chacun ?"]:
        w = c.stringWidth(t, "FB", 8.4) + 6 * mm
        rrect(c, xx, y - 1.6 * mm, w, 6.2 * mm, 3.1 * mm, fill="#FFFFFF", stroke=INK, lw=1.1)
        c.setFillColor(INK); c.setFont("FB", 8.4); c.drawString(xx + 3 * mm, y + 0.4 * mm, t); xx += w + 2.2 * mm
    y -= 9 * mm
    y = para(c, M, y, "Quatre activités où l'on joue d'abord, puis où l'on débat. Montants, banques et personnages sont fictifs. "
                      "Chaque séance se termine par une question à débattre, jamais par une leçon de morale.",
             "F", 8.6, W - 2 * M - 46 * mm, 11.5)
    qs = 33 * mm; qx = W - M - qs - 1.5 * mm; qy = H - 4 * mm - 6 * mm - qs
    rrect(c, qx + 1.6 * mm, qy - 1.6 * mm, qs, qs, 3 * mm, fill="#D5D5D5")
    rrect(c, qx, qy, qs, qs, 3 * mm, fill="#FFFFFF", stroke=INK, lw=1.2)
    qr(c, qx + 1.5 * mm, qy + 1.5 * mm, qs - 3 * mm, URL)
    c.setFont("FB", 7.6); c.setFillColor(INK); c.drawCentredString(qx + qs / 2, qy - 5.4 * mm, "Site portail : jeux, PDF, suivi")
    c.setFont("F", 6.8); c.drawCentredString(qx + qs / 2, qy - 9 * mm, URL.replace("https://", ""))
    top = qy - 14 * mm

    gap = 5 * mm; gw = (W - 2 * M - gap) / 2; gh = 86 * mm; pad = 3.4 * mm; tw = gw - 2 * pad; fs = 8.3
    ir = 1.7 * mm                       # demi-taille des logos de rubrique
    for i, a in enumerate(ACT):
        col, row = i % 2, i // 2
        x = M + col * (gw + gap); top_i = top - row * (gh + gap)
        rrect(c, x, top_i - gh, gw, gh, 3.5 * mm, fill="#FFFFFF", stroke=INK, lw=1.3)
        yy = top_i - 7.2 * mm
        cx0 = x + pad + 3.7 * mm
        c.setFillColor(hx("#FFFFFF")); c.setStrokeColor(INK); c.setLineWidth(1.1); c.circle(cx0, yy + 1.0 * mm, 4.0 * mm, stroke=1, fill=1)
        icon(c, ICO[i], cx0, yy + 1.0 * mm, 2.35 * mm, 1.0)
        c.setFillColor(INK); c.setFont("FB", 10.6); c.drawString(x + pad + 9.6 * mm, yy + 1.4 * mm, a["t"])
        c.setFont("FI", 7.6); c.setFillColor(hx("#495057")); c.drawString(x + pad + 9.6 * mm, yy - 2.9 * mm, f"Activité {i + 1} · {a['th']}")
        yy -= 8.4 * mm
        fl = wrap(a["fmt"], "FB", 7.4, tw - 4 * mm - IND - 0.4 * mm); hh = len(fl) * 9.3 + 2.8 * mm
        rrect(c, x + pad, yy - hh + 3.6 * mm, tw, hh, 2 * mm, fill="#F1F1F1", stroke=INK, lw=0.8)
        icon(c, "clock", x + pad + 3.2 * mm, yy + 3.6 * mm - hh / 2, ir, 0.8)
        c.setFillColor(INK); c.setFont("FB", 7.4); ty = yy + 0.5 * mm
        for ln in fl: c.drawString(x + pad + 2 * mm + IND + 0.2 * mm, ty, ln); ty -= 9.3
        yy = yy - hh - 0.2 * mm
        tx = x + pad + IND; tww = tw - IND
        yb = yy; icon(c, "target", x + pad + ir, yb + 0.9 * mm, ir)
        yy = label_para(c, tx, yy, "Objectif.", a["obj"], tww, fs); yy -= 1.4 * mm
        lines = wrap("Question à débattre : " + a["q"], "FBI", fs, tw - 4 * mm - IND - 0.4 * mm); hbox = len(lines) * fs * 1.28 + 2.6 * mm
        rrect(c, x + pad, yy - hbox + 3.6 * mm, tw, hbox, 2 * mm, fill="#FFFFFF", stroke=INK, lw=1.2)
        icon(c, "bubble", x + pad + 3.2 * mm, yy + 3.6 * mm - hbox / 2, ir, 0.8)
        ty = yy + 0.3 * mm; c.setFont("FBI", fs); c.setFillColor(INK)
        for ln in lines: c.drawString(x + pad + 2 * mm + IND + 0.2 * mm, ty, ln); ty -= fs * 1.28
        yy = yy - hbox - 0.4 * mm
        icon(c, "box", x + pad + ir, yy + 0.9 * mm, ir)
        yy = label_para(c, tx, yy, "Matériel.", a["mat"], tww, fs); yy -= 1.4 * mm
        icon(c, "warn", x + pad + ir, yy + 0.9 * mm, ir)
        label_para(c, tx, yy, "Vigilance.", a["vig"], tww, fs)

    qt = top - 2 * gh - gap - 6 * mm
    bh = 25 * mm
    rrect(c, M, qt - bh, W - 2 * M, bh, 3.5 * mm, fill="#F1F1F1", stroke=INK, lw=1.2)
    icon(c, "quiz", M + 8 * mm, qt - bh / 2, 4.2 * mm, 1.2)
    qx0 = M + 16 * mm
    c.setFillColor(INK); c.setFont("FB", 10); c.drawString(qx0, qt - 6.3 * mm, "Quiz commun aux 4 activités")
    para(c, qx0, qt - 11.2 * mm,
         "Quatre questions à choix, une par activité, à poser à l'oral ou à projeter à la fin de la séquence : "
         "la marge de chaque famille face à un imprévu, qui paie le plus de frais d'incident, le coût d'un crédit selon le profil, "
         "et le bon réflexe face à un SMS « +30 % garanti ». On discute le « pourquoi » avant de valider chaque réponse.",
         "F", 8.6, W - M - qx0 - 4 * mm, 11.2)
    c.setFont("FI", 6.6); c.setFillColor(GREY)
    c.drawCentredString(W / 2, 7 * mm, "Licence CC BY-NC-SA 4.0 · Les jeux numériques n'enregistrent, si l'élève le souhaite, qu'un pseudo et un code de classe, jamais de nom.")
    c.showPage(); c.save()


if __name__ == "__main__":
    build(OUT)
