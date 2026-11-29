"""Fiche A4 recto : présentation des 4 activités + quiz commun, avec QR code vers le site portail.
Usage : python3 animateurs.py [sortie.pdf] [url]"""
import sys
import segno
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from pdfcommon import INK, GREY, LIGHT, hx, wrap  # noqa: F401  (enregistre aussi les polices)

URL = sys.argv[2] if len(sys.argv) > 2 else "https://laboratoirefabuleux.com/educfi/"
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


TINT = ["#FFF0E8", "#EAF0FF", "#E6F7EF", "#F1E9FF"]
ACC = ["#FF6B2C", "#2B59FF", "#0EA66A", "#8B3DFF"]


def rrect(c, x, y, w, h, r, fill=None, stroke=None, lw=1):
    if fill: c.setFillColor(hx(fill) if isinstance(fill, str) else fill)
    if stroke: c.setStrokeColor(hx(stroke) if isinstance(stroke, str) else stroke); c.setLineWidth(lw)
    c.roundRect(x, y, w, h, r, stroke=1 if stroke else 0, fill=1 if fill else 0)


def build(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle("EDUCFI critique – fiche animateurs"); c.setAuthor("EDUCFI critique")
    # bandeau des 4 couleurs (comme la barre du site)
    bw = W / 4
    for k, col in enumerate(ACC):
        c.setFillColor(hx(col)); c.rect(k * bw, H - 4 * mm, bw, 4 * mm, stroke=0, fill=1)
    y = H - M - 5 * mm
    c.setFillColor(INK); c.setFont("FB", 20); c.drawString(M, y, "EDUCFI, avec un regard critique")
    y -= 7 * mm
    c.setFont("F", 10); c.drawString(M, y, "Fiche pour les animateurs et les personnes qui encadrent le projet · classe de 4e")
    y -= 6.5 * mm
    # étiquettes des 3 questions (tampons)
    xx = M
    for t, col, tc in [("Qui décide ?", "#FFD23F", INK), ("Qui gagne ?", "#FF6B2C", INK), ("Qu'est-ce qui dépend de chacun ?", "#2B59FF", hx("#FFFFFF"))]:
        w = c.stringWidth(t, "FB", 8.4) + 6 * mm
        rrect(c, xx, y - 1.6 * mm, w, 6.2 * mm, 2.2 * mm, fill=col, stroke=INK, lw=1.1)
        c.setFillColor(tc); c.setFont("FB", 8.4); c.drawString(xx + 3 * mm, y + 0.4 * mm, t); xx += w + 2.2 * mm
    y -= 9 * mm
    y = para(c, M, y, "Quatre activités où l'on joue d'abord, puis où l'on débat. Montants, banques et personnages sont fictifs. "
                      "Chaque séance se termine par une question à débattre, jamais par une leçon de morale.",
             "F", 8.6, W - 2 * M - 46 * mm, 11.5)
    qs = 33 * mm; qx = W - M - qs - 1.5 * mm; qy = H - 4 * mm - 6 * mm - qs
    rrect(c, qx + 1.6 * mm, qy - 1.6 * mm, qs, qs, 3 * mm, fill="#FFD23F")
    rrect(c, qx, qy, qs, qs, 3 * mm, fill="#FFFFFF", stroke=INK, lw=1.2)
    qr(c, qx + 1.5 * mm, qy + 1.5 * mm, qs - 3 * mm, URL)
    c.setFont("FB", 7.6); c.setFillColor(INK); c.drawCentredString(qx + qs / 2, qy - 5.4 * mm, "Site portail : jeux, PDF, suivi")
    c.setFont("F", 6.8); c.drawCentredString(qx + qs / 2, qy - 9 * mm, URL.replace("https://", ""))
    top = qy - 14 * mm

    # ---- 4 activités : cartes teintées à bord coloré
    gap = 5 * mm; gw = (W - 2 * M - gap) / 2; gh = 81 * mm; pad = 3.4 * mm; tw = gw - 2 * pad; fs = 8.3
    for i, a in enumerate(ACT):
        col, row = i % 2, i // 2
        x = M + col * (gw + gap); top_i = top - row * (gh + gap)
        rrect(c, x, top_i - gh, gw, gh, 3.5 * mm, fill=TINT[i], stroke=ACC[i], lw=1.6)
        yy = top_i - 7.2 * mm
        c.setFillColor(hx(ACC[i])); c.circle(x + pad + 3.4 * mm, yy + 1.3 * mm, 3.6 * mm, stroke=0, fill=1)
        c.setStrokeColor(INK); c.setLineWidth(1); c.circle(x + pad + 3.4 * mm, yy + 1.3 * mm, 3.6 * mm, stroke=1, fill=0)
        c.setFillColor(INK if i in (0, 2) else hx("#FFFFFF")); c.setFont("FB", 9); c.drawCentredString(x + pad + 3.4 * mm, yy - 0.2 * mm, str(i + 1))
        c.setFillColor(INK); c.setFont("FB", 10.6); c.drawString(x + pad + 9 * mm, yy + 1.2 * mm, a["t"])
        c.setFont("FI", 7.6); c.setFillColor(hx("#495057")); c.drawString(x + pad + 9 * mm, yy - 3 * mm, a["th"])
        yy -= 8.4 * mm
        fl = wrap(a["fmt"], "FB", 7.4, tw - 4 * mm); hh = len(fl) * 9.3 + 2.8 * mm
        rrect(c, x + pad, yy - hh + 3.6 * mm, tw, hh, 2 * mm, fill="#FFFFFF", stroke=ACC[i], lw=1)
        c.setFillColor(INK); c.setFont("FB", 7.4); ty = yy + 0.5 * mm
        for ln in fl: c.drawString(x + pad + 2 * mm, ty, ln); ty -= 9.3
        yy = yy - hh - 0.2 * mm
        yy = label_para(c, x + pad, yy, "Objectif.", a["obj"], tw, fs); yy -= 1.4 * mm
        lines = wrap("Question à débattre : " + a["q"], "FBI", fs, tw - 4 * mm); hbox = len(lines) * fs * 1.28 + 2.6 * mm
        rrect(c, x + pad, yy - hbox + 3.6 * mm, tw, hbox, 2 * mm, fill="#FFFFFF", stroke=INK, lw=1)
        ty = yy + 0.3 * mm; c.setFont("FBI", fs); c.setFillColor(INK)
        for ln in lines: c.drawString(x + pad + 2 * mm, ty, ln); ty -= fs * 1.28
        yy = yy - hbox - 0.4 * mm
        yy = label_para(c, x + pad, yy, "Matériel.", a["mat"], tw, fs); yy -= 1.4 * mm
        label_para(c, x + pad, yy, "Vigilance.", a["vig"], tw, fs)

    # ---- quiz commun : une phrase
    qt = top - 2 * gh - gap - 6 * mm
    bh = 25 * mm
    rrect(c, M, qt - bh, W - 2 * M, bh, 3.5 * mm, fill="#FFF8D6", stroke=INK, lw=1.2)
    c.setFillColor(INK); c.setFont("FB", 10); c.drawString(M + 4 * mm, qt - 6.3 * mm, "Quiz commun aux 4 activités")
    para(c, M + 4 * mm, qt - 11.2 * mm,
         "Quatre questions à choix, une par activité, à poser à l'oral ou à projeter à la fin de la séquence : "
         "la marge de chaque famille face à un imprévu, qui paie le plus de frais d'incident, le coût d'un crédit selon le profil, "
         "et le bon réflexe face à un SMS « +30\u00a0% garanti ». On discute le « pourquoi » avant de valider chaque réponse.",
         "F", 8.6, W - 2 * M - 8 * mm, 11.2)
    c.setFont("FI", 6.6); c.setFillColor(GREY)
    c.drawCentredString(W / 2, 7 * mm, "Licence CC BY-NC-SA 4.0 · Les jeux numériques n'enregistrent, si l'élève le souhaite, qu'un pseudo et un code de classe, jamais de nom.")
    c.showPage(); c.save()


if __name__ == "__main__":
    build(OUT)
