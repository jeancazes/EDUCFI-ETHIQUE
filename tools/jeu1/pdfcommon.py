import json, os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white, black

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "data.json"), encoding="utf-8"))
FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("F", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("FB", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("FI", FD + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("FBI", FD + "DejaVuSans-BoldOblique.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("F", normal="F", bold="FB", italic="FI", boldItalic="FBI")

COL = dict(fm="#1F3A5F", loyer="#1F3A5F", charges="#1F3A5F", salaire="#1F3A5F", tentation="#D6336C", alea="#E8590C", viepro="#2F9E44", banque="#7048E8", logement="#8D5524",
           assurance="#0C8599", epargne="#66A80F", marche="#364FC7", placement="#0B7285", impots="#495057", depart="#C92A2A", banquier="#7048E8", conges="#1098AD", soldes="#F08C00")
CUBE = dict(rouge="#E03131", orange="#F08C00", noir="#212529", bleu="#1C7ED6", vert="#2F9E44")
INK = HexColor("#212529"); GREY = HexColor("#868E96"); LIGHT = HexColor("#F1F3F5")
def hx(s): return HexColor(s)

def wrap(text, font, size, width):
    out = []
    for para in str(text).split("\n"):
        words = para.split(" "); line = ""
        for w in words:
            t = (line + " " + w).strip()
            if pdfmetrics.stringWidth(t, font, size) <= width: line = t
            else:
                if line: out.append(line)
                line = w
        out.append(line)
    return out

def para(c, text, x, y, width, font="F", size=8, lead=None, color=INK, align="l"):
    """écrit un paragraphe, y = haut ; retourne le y du bas"""
    lead = lead or size * 1.25
    c.setFont(font, size); c.setFillColor(color)
    for ln in wrap(text, font, size, width):
        if align == "c": c.drawCentredString(x + width / 2, y - size, ln)
        elif align == "r": c.drawRightString(x + width, y - size, ln)
        else: c.drawString(x, y - size, ln)
        y -= lead
    return y

def rrect(c, x, y, w, h, r=2*mm, fill=None, stroke=None, lw=0.6, dash=None):
    c.saveState()
    if fill is not None: c.setFillColor(fill if not isinstance(fill, str) else hx(fill))
    if stroke is not None: c.setStrokeColor(stroke if not isinstance(stroke, str) else hx(stroke)); c.setLineWidth(lw)
    if dash: c.setDash(*dash)
    c.roundRect(x, y, w, h, r, stroke=1 if stroke is not None else 0, fill=1 if fill is not None else 0)
    c.restoreState()

def cube(c, x, y, s, color):
    c.saveState(); c.setFillColor(hx(color)); c.setStrokeColor(INK); c.setLineWidth(0.4); c.rect(x, y, s, s, fill=1, stroke=1); c.restoreState()

def eur(n): return f"{int(n):,}".replace(",", " ") + " €"
