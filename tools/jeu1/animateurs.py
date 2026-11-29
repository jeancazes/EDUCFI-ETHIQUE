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


def build(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle("EDUCFI critique – fiche animateurs"); c.setAuthor("EDUCFI critique")
    # ---- en-tête
    y = H - M - 4 * mm
    c.setFillColor(INK); c.setFont("FB", 19); c.drawString(M, y, "EDUCFI, avec un regard critique")
    y -= 7 * mm
    c.setFont("F", 10); c.drawString(M, y, "Fiche pour les animateurs et les personnes qui encadrent le projet · classe de 4e")
    y -= 6 * mm
    y = para(c, M, y, "Quatre activités où l'on joue d'abord, puis où l'on se demande : qui décide ? qui gagne ? qu'est-ce qui dépend de chacun ? "
                      "Montants, banques et personnages sont fictifs. Chaque séance se termine par une question à débattre, jamais par une leçon de morale.",
             "F", 8.6, W - 2 * M - 46 * mm, 11.5)
    qs = 34 * mm; qx = W - M - qs; qy = H - M - qs + 2 * mm
    qr(c, qx, qy, qs, URL)
    c.setStrokeColor(INK); c.setLineWidth(0.8); c.rect(qx, qy, qs, qs, stroke=1, fill=0)
    c.setFont("FB", 7.6); c.setFillColor(INK); c.drawCentredString(qx + qs / 2, qy - 3.6 * mm, "Site portail : jeux, PDF, suivi")
    c.setFont("F", 6.8); c.drawCentredString(qx + qs / 2, qy - 7 * mm, URL.replace("https://", ""))

    top = qy - 12 * mm
    c.setStrokeColor(INK); c.setLineWidth(1.2); c.line(M, top, W - M, top)

    # ---- 4 activités en grille 2 × 2
    gw = (W - 2 * M - 8 * mm) / 2; gh = 63 * mm; gap = 8 * mm
    for i, a in enumerate(ACT):
        col, row = i % 2, i // 2
        x = M + col * (gw + gap); yy = top - 6 * mm - row * (gh + 4 * mm)
        # pastille numéro
        c.setFillColor(INK); c.circle(x + 3.2 * mm, yy - 1.2 * mm, 3.2 * mm, stroke=0, fill=1)
        c.setFillColor(hx("#FFFFFF")); c.setFont("FB", 8.5); c.drawCentredString(x + 3.2 * mm, yy - 2.7 * mm, str(i + 1))
        c.setFillColor(INK); c.setFont("FB", 10.2); c.drawString(x + 8.5 * mm, yy - 0.5 * mm, a["t"])
        c.setFont("FI", 7.6); c.setFillColor(GREY); c.drawString(x + 8.5 * mm, yy - 4.6 * mm, a["th"])
        yy -= 9.5 * mm
        c.setFillColor(LIGHT); c.rect(x, yy - 3.6 * mm - 6 * mm * 0, gw, 8.2 * mm, stroke=0, fill=1)
        para(c, x + 1.5 * mm, yy + 0.8 * mm, a["fmt"], "FB", 7.0, gw - 3 * mm, 8.6)
        yy -= 7.2 * mm
        yy = label_para(c, x, yy, "Objectif.", a["obj"], gw); yy -= 1.4 * mm
        # question critique encadrée
        lines = wrap("Question à débattre : " + a["q"], "FBI", 7.3, gw - 4 * mm)
        hbox = len(lines) * 7.3 * 1.28 + 3 * mm
        c.setStrokeColor(INK); c.setLineWidth(0.9); c.rect(x, yy - hbox + 3.6 * mm, gw, hbox, stroke=1, fill=0)
        ty = yy + 0.3 * mm
        c.setFont("FBI", 7.3); c.setFillColor(INK)
        for ln in lines:
            c.drawString(x + 2 * mm, ty, ln); ty -= 7.3 * 1.28
        yy = yy - hbox - 0.2 * mm
        yy = label_para(c, x, yy, "Matériel.", a["mat"], gw); yy -= 1.4 * mm
        label_para(c, x, yy, "Vigilance.", a["vig"], gw)

    # ---- quiz commun
    qt = top - 6 * mm - 2 * (gh + 4 * mm) + 3 * mm
    c.setStrokeColor(INK); c.setLineWidth(1.2); c.line(M, qt, W - M, qt)
    y = qt - 5.5 * mm
    c.setFillColor(INK); c.setFont("FB", 10.5); c.drawString(M, y, "Quiz commun aux 4 activités")
    y -= 4.4 * mm
    c.setFont("F", 7.4); c.drawString(M, y, "À poser à l'oral ou à projeter à la fin de la séquence : une question par activité, une seule bonne réponse.")
    y -= 5 * mm
    cw = (W - 2 * M - 8 * mm) / 2
    ys = []
    for i, (q_, ch, ok) in enumerate(QUIZ):
        col, row = i % 2, i // 2
        x = M + col * (cw + gap); yy = y - row * 25.5 * mm
        c.setFont("FB", 7.4); c.setFillColor(INK); c.drawString(x, yy, f"Q{i + 1}.")
        yy = para(c, x + 6 * mm, yy, q_, "FB", 7.4, cw - 6 * mm, 9.4)
        for k, t in enumerate(ch):
            c.setStrokeColor(INK); c.setLineWidth(0.7); c.rect(x + 6 * mm, yy - 1.3 * mm + 0.6, 2.4 * mm, 2.4 * mm, stroke=1, fill=0)
            c.setFont("F", 7.2); c.setFillColor(INK); c.drawString(x + 10.4 * mm, yy - 0.8 * mm, f"{'abc'[k]}) {t}"); yy -= 3.9 * mm
    ya = y - 2 * 25.5 * mm + 3.2 * mm
    c.setFillColor(LIGHT); c.rect(M, ya - 1.4 * mm, W - 2 * M, 6.4 * mm, stroke=0, fill=1)
    c.setFillColor(INK); c.setFont("FB", 7.2)
    rep = "  ".join(f"Q{i + 1} : {'abc'[ok]}" for i, (_, _, ok) in enumerate(QUIZ))
    c.drawString(M + 2 * mm, ya + 0.7 * mm, "Réponses (animateurs) :")
    c.setFont("F", 7.2); c.drawString(M + 38 * mm, ya + 0.7 * mm, rep + "   · les réponses justes se discutent : demander « pourquoi ? » avant de valider.")
    c.setFont("FI", 6.4); c.setFillColor(GREY)
    c.drawCentredString(W / 2, 7 * mm, "Licence CC BY-NC-SA 4.0 · Les jeux numériques n'enregistrent, si l'élève le souhaite, qu'un pseudo et un code de classe, jamais de nom.")
    c.showPage(); c.save()


if __name__ == "__main__":
    build(OUT)
