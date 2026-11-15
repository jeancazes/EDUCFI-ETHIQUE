from pdfcommon import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

PW, PH = A4
NW, NH = 62 * mm, 28 * mm
COLS, ROWS = 3, 9
MX = (PW - COLS * NW) / 2; MY = (PH - ROWS * NH) / 2
DEN = [(5, "#868E96", 36), (10, "#E8590C", 54), (20, "#1C7ED6", 36), (50, "#7048E8", 36), (100, "#2F9E44", 54), (500, "#C92A2A", 27)]

def note(c, x, y, v, col):
    rrect(c, x + 0.6 * mm, y + 0.6 * mm, NW - 1.2 * mm, NH - 1.2 * mm, 2 * mm, fill=hx(col), stroke=None)
    rrect(c, x + 2 * mm, y + 2 * mm, NW - 4 * mm, NH - 4 * mm, 1.4 * mm, fill=None, stroke=white, lw=0.8)
    c.setFillColor(white); c.setFont("FB", 22); c.drawCentredString(x + NW / 2, y + NH / 2 - 3 * mm, f"{v} €")
    c.setFont("FB", 6); c.drawString(x + 4 * mm, y + NH - 6 * mm, "EDUCFI"); c.drawRightString(x + NW - 4 * mm, y + NH - 6 * mm, "billet pour jouer")
    c.setFont("FB", 9); c.drawString(x + 4 * mm, y + 4.2 * mm, str(v)); c.drawRightString(x + NW - 4 * mm, y + 4.2 * mm, str(v))
    c.setFont("FI", 5); c.drawCentredString(x + NW / 2, y + 4.3 * mm, "ceci n'est pas de l'argent")

def build(path):
    c = canvas.Canvas(path, pagesize=A4); c.setTitle("Billets pour jouer – Mêmes aléas, pas les mêmes vies"); c.setAuthor("EDUCFI critique")
    n = 0
    for v, col, count in DEN:
        for k in range(count):
            i = n % (COLS * ROWS); 
            if i == 0 and n > 0: c.showPage()
            x = MX + (i % COLS) * NW; y = PH - MY - (i // COLS + 1) * NH
            note(c, x, y, v, col); c.setStrokeColor(hx("#CED4DA")); c.setLineWidth(0.25); c.rect(x, y, NW, NH, fill=0, stroke=1)
            n += 1
        # on termine la page par dénomination pour trier facilement
        if n % (COLS * ROWS): n += (COLS * ROWS) - n % (COLS * ROWS)
    c.showPage()
    # page matériel cubes
    c.setFont("FB", 14); c.setFillColor(INK); c.drawString(20 * mm, PH - 25 * mm, "Cubes à prévoir (cubes de 1 cm, 5 couleurs)")
    y = PH - 38 * mm
    for name, lab, qty in [("rouge", "Découvert", 40), ("noir", "Impayés", 30), ("orange", "Revolving", 30), ("bleu", "Compte à rebours de crédits et de cartes durables", 40), ("vert", "Mois équilibrés et niveau de vie (+ 1 pion par joueur)", 80)]:
        cube(c, 20 * mm, y - 6 * mm, 7 * mm, CUBE[name]); c.setFillColor(INK); c.setFont("F", 10); c.drawString(32 * mm, y - 3 * mm, f"{qty} cubes {name}s : {lab}"); y -= 12 * mm
    c.setFont("FI", 8.5); c.setFillColor(GREY)
    c.drawString(20 * mm, y - 4 * mm, "Pour 6 joueurs. Un sac de perles à repasser ou des cubes de jeu font très bien l'affaire.")
    y = para(c, "Total des billets imprimés : 5 € ×36 ; 10 € ×54 ; 20 € ×36 ; 50 € ×36 ; 100 € ×54 ; 500 € ×27. Imprimer en couleur, découper, ranger par valeur dans des pochettes.", 20 * mm, y - 12 * mm, 170 * mm, "F", 9, 11.5, INK)
    c.showPage(); c.save()

if __name__ == "__main__":
    import sys; build(sys.argv[1] if len(sys.argv) > 1 else "billets.pdf")
