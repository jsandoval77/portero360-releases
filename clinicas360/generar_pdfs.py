# -*- coding: utf-8 -*-
"""
Clínicas360 (una solución de Desarrollo Sitios CR SRL) - Generador de documentos PDF

  1) Clinicas360_Dental_Catalogo.pdf          -> para entregar a las clínicas dentales
  2) Clinicas360_Plan_Negocio_INTERNO.pdf     -> costos, márgenes, estrategia (uso interno)
  3) Clinicas360_Especificacion_CMS_MVP.pdf   -> especificación funcional del Panel (equipo de desarrollo)

Edite la sección CONFIG para cambiar marca, contacto, precios o costos y vuelva a ejecutar:
    python3 generar_pdfs.py
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, PageBreak, KeepTogether, Flowable,
                                NextPageTemplate)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

# ================================================================ CONFIG
MARCA = "Clínicas360"
EMPRESA = "Desarrollo Sitios CR SRL"
VERTICAL = "Dental"
CONTACTO_WA = "+506 8708-9887"
CONTACTO_EMAIL = "info@clinicas360.com"  # <- confirmar
CONTACTO_WEB = "www.clinicas360.com"     # <- confirmar
ANIO = "2026"

PLANES = [
    dict(nombre="Conecta", precio=99, setup=149, top=False,
         sub="WhatsApp + Panel + redes automáticas: 2 publicaciones diarias y 1 video al mes. Sin llamadas."),
    dict(nombre="Profesional", precio=249, setup=299, top=True,
         sub="Todo Conecta + recepcionista de voz, 4 publicaciones diarias y recuperación de pacientes."),
    dict(nombre="Clínica 360", precio=499, setup=499, top=False,
         sub="Todo Profesional + 10 publicaciones diarias, más videos, anuncios, atención bilingüe y gerente de cuenta."),
]
MIX = (0.60, 0.30, 0.10)  # mezcla esperada de clientes por plan

# Costos VARIABLES por cliente / mes (USD). La plataforma es propia, por lo que
# el gateway, Qwen y la PBX se tratan como costos FIJOS (tabla COSTOS_FIJOS).
COSTOS_VAR = {
    "Soporte y ajustes del asistente (h x $10)": (15, 30, 50),
    "Supervisión de redes automáticas (h x $10)": (10, 15, 30),
    "Generación de imágenes y textos con IA (uso)": (3, 6, 15),
    "Edición de video (h x $10)": (5, 10, 40),
    "Gestión de anuncios (h x $10)": (0, 0, 30),
    "Minutos de troncal SIP (aprox. $0,01/min)": (0, 5, 15),
    "Almacenamiento de adjuntos y respaldos": (1, 2, 4),
    "Herramientas de video / avatar (uso)": (1, 3, 15),
}
COSTOS_FIJOS = {  # estimaciones: reemplazar por los valores reales de Desarrollo Sitios CR SRL
    "Servidor(es) GPU para Qwen (texto + voz)": 300,
    "Servidores del Panel, base de datos y respaldos": 80,
    "Gateway de WhatsApp (servidores y números de respaldo)": 30,
    "PBX: troncales SIP y números (DID)": 40,
    "Herramientas de diseño, redes y video (licencias)": 120,
    "Dominio, correo, monitoreo y otros": 30,
}

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_DIR = os.path.join(OUT_DIR, "marca")  # logo aprobado (opción B)

# ================================================================ FUENTES
FD = "/usr/share/fonts/truetype"
pdfmetrics.registerFont(TTFont("Body", f"{FD}/crosextra/Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", f"{FD}/crosextra/Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", f"{FD}/crosextra/Carlito-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", f"{FD}/crosextra/Carlito-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Sym", f"{FD}/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Mono", f"{FD}/dejavu/DejaVuSansMono.ttf"))
addMapping("Body", 0, 0, "Body"); addMapping("Body", 1, 0, "Body-B")
addMapping("Body", 0, 1, "Body-I"); addMapping("Body", 1, 1, "Body-BI")

# ================================================================ COLORES
NAVY = colors.HexColor("#0B2545")
TEAL = colors.HexColor("#0E7C86")
MINT = colors.HexColor("#2EC4B6")
SOFT = colors.HexColor("#EEF8F7")
SOFT2 = colors.HexColor("#F6F8FB")
GOLD = colors.HexColor("#F4A259")
GREY = colors.HexColor("#5B6B7B")
LINE = colors.HexColor("#D5E3E6")
WA_GREEN = colors.HexColor("#DCF8C6")
RED = colors.HexColor("#C8553D")
PURPLE = colors.HexColor("#6C63C7")

CHECK = '<font name="Sym" color="#0E7C86">✓</font>'
CROSS = '<font name="Sym" color="#B8C2CC">—</font>'

# ================================================================ ESTILOS
def S(name, **kw):
    base = dict(fontName="Body", fontSize=10.5, leading=14.5, textColor=NAVY)
    base.update(kw)
    return ParagraphStyle(name, **base)

sH1 = S("H1", fontName="Body-B", fontSize=25, leading=29, spaceAfter=4)
sKick = S("Kick", fontName="Body-B", fontSize=9.5, leading=12, textColor=TEAL)
sH2 = S("H2", fontName="Body-B", fontSize=15.5, leading=19, spaceBefore=6, spaceAfter=4)
sH3 = S("H3", fontName="Body-B", fontSize=12, leading=15, textColor=TEAL, spaceBefore=4, spaceAfter=2)
sBody = S("Body")
sLead = S("Lead", fontSize=12.5, leading=17.5, textColor=GREY)
sSmall = S("Small", fontSize=9, leading=12, textColor=GREY)
sTiny = S("Tiny", fontSize=8, leading=10.5, textColor=GREY)
sBul = S("Bul", leftIndent=12, bulletIndent=2, spaceAfter=1.5)
sCell = S("Cell", fontSize=9.5, leading=12.5)
sCellS = S("CellS", fontSize=8.8, leading=11.3)
sCellB = S("CellB", fontName="Body-B", fontSize=9.5, leading=12.5)
sCellC = S("CellC", fontSize=9.5, leading=12.5, alignment=TA_CENTER)
sCellW = S("CellW", fontName="Body-B", fontSize=9.5, leading=12.5, textColor=colors.white)
sCellWC = S("CellWC", fontName="Body-B", fontSize=9.5, leading=12.5, textColor=colors.white, alignment=TA_CENTER)
sCode = S("Code", fontName="Mono", fontSize=8, leading=10.5, textColor=NAVY)


def P(t, s=sBody):
    return Paragraph(t, s)


def bullets(items, mark=None):
    out = []
    for it in items:
        if mark == "check":
            out.append(Paragraph(f'{CHECK}&nbsp; {it}', S("bc", leftIndent=14, firstLineIndent=-14, spaceAfter=2)))
        else:
            out.append(Paragraph(it, sBul, bulletText="•"))
    return out


def money(n):
    return f"${n:,.0f}"


PAGE_W, PAGE_H = letter
M = 0.75 * inch
CW = PAGE_W - 2 * M

# ================================================================ FLOWABLES
class ColorBar(Flowable):
    def __init__(self, w=46, h=3.2, color=MINT):
        super().__init__(); self.w, self.h, self.color = w, h, color
    def wrap(self, *a): return self.w, self.h + 8
    def draw(self):
        self.canv.setFillColor(self.color)
        self.canv.roundRect(0, 4, self.w, self.h, 1.5, stroke=0, fill=1)


class FlowRow(Flowable):
    """Fila de cajas conectadas por flechas (diagrama de flujo simple)."""
    def __init__(self, nodes, width, h=62, gap=26, fills=None):
        super().__init__()
        self.nodes, self.width, self.h, self.gap = nodes, width, h, gap
        self.fills = fills or [NAVY, TEAL, TEAL, NAVY, MINT, NAVY]
    def wrap(self, *a): return self.width, self.h
    def draw(self):
        c = self.canv
        n = len(self.nodes)
        bw = (self.width - self.gap * (n - 1)) / n
        for i, (t, sub) in enumerate(self.nodes):
            x = i * (bw + self.gap)
            c.setFillColor(self.fills[i % len(self.fills)])
            c.roundRect(x, 0, bw, self.h, 8, stroke=0, fill=1)
            pt = Paragraph(f"<b>{t}</b>", S("ft", fontSize=10, leading=12, textColor=colors.white, alignment=TA_CENTER))
            ps = Paragraph(sub, S("fs", fontSize=8, leading=10, textColor=colors.HexColor("#DDEFF0"), alignment=TA_CENTER))
            _, h1 = pt.wrap(bw - 10, 100); _, h2 = ps.wrap(bw - 10, 100)
            top = (self.h + h1 + h2 + 2) / 2
            pt.drawOn(c, x + 5, top - h1); ps.drawOn(c, x + 5, top - h1 - 2 - h2)
            if i < n - 1:
                ax = x + bw + 4; ay = self.h / 2
                c.setStrokeColor(GREY); c.setFillColor(GREY); c.setLineWidth(1.6)
                c.line(ax, ay, ax + self.gap - 12, ay)
                p = c.beginPath(); p.moveTo(ax + self.gap - 8, ay); p.lineTo(ax + self.gap - 14, ay + 4)
                p.lineTo(ax + self.gap - 14, ay - 4); p.close(); c.drawPath(p, stroke=0, fill=1)


class ChatMock(Flowable):
    def __init__(self, msgs, width=300, title="Clínica Dental"):
        super().__init__()
        self.msgs, self.width, self.title = msgs, width, title
        self.pad = 10
        self._lay = []
        bw = width * 0.8
        y = 0
        for who, text in self.msgs:
            p = Paragraph(text, S("chat", fontSize=9.2, leading=12))
            w, h = p.wrap(bw - 16, 1000)
            self._lay.append((who, p, h))
            y += h + 12 + 6
        self.height = y + 34 + self.pad
    def wrap(self, *a): return self.width, self.height
    def draw(self):
        c = self.canv
        c.setFillColor(colors.HexColor("#ECE5DD")); c.roundRect(0, 0, self.width, self.height, 10, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#075E54"))
        c.roundRect(0, self.height - 30, self.width, 30, 10, stroke=0, fill=1)
        c.rect(0, self.height - 30, self.width, 12, stroke=0, fill=1)
        c.setFillColor(colors.white); c.circle(18, self.height - 15, 8, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#075E54")); c.setFont("Body-B", 9); c.drawCentredString(18, self.height - 18, "D")
        c.setFillColor(colors.white); c.setFont("Body-B", 10.5); c.drawString(32, self.height - 14, self.title)
        c.setFont("Body", 7.8); c.drawString(32, self.height - 24, "Asistente virtual · en línea")
        y = self.height - 30 - self.pad
        bw = self.width * 0.8
        for who, p, h in self._lay:
            bh = h + 12; y -= bh
            pw = p.wrap(bw - 16, 1000)[0]
            if who == "p":
                x = self.width - 8 - (pw + 16); c.setFillColor(WA_GREEN)
            else:
                x = 8; c.setFillColor(colors.white)
            c.roundRect(x, y, pw + 16, bh, 6, stroke=0, fill=1)
            p.drawOn(c, x + 8, y + 6)
            y -= 6


class PanelMock(Flowable):
    """Vista ilustrativa del Panel Clínicas360 (agenda del día)."""
    def __init__(self, width, height=300):
        super().__init__(); self.width, self.height = width, height
    def wrap(self, *a): return self.width, self.height
    def draw(self):
        c = self.canv; W, H = self.width, self.height
        c.setFillColor(colors.white); c.setStrokeColor(LINE); c.setLineWidth(0.8)
        c.roundRect(0, 0, W, H, 8, stroke=1, fill=1)
        # barra superior
        c.setFillColor(NAVY); c.roundRect(0, H - 26, W, 26, 8, stroke=0, fill=1); c.rect(0, H - 26, W, 10, stroke=0, fill=1)
        for i, col in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
            c.setFillColor(colors.HexColor(col)); c.circle(12 + i * 11, H - 13, 3.3, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Body-B", 9.5)
        c.drawString(52, H - 17, f"{MARCA}  ·  Clínica Dental Ejemplo")
        c.setFont("Body", 8); c.drawRightString(W - 10, H - 17, "Recepción  ●")
        # barra lateral
        sw = 96
        c.setFillColor(SOFT2); c.rect(0, 0, sw, H - 26, stroke=0, fill=1)
        items = ["Agenda", "Pacientes", "WhatsApp", "Presupuestos", "Caja", "Reportes", "Asistente IA", "Configuración"]
        y = H - 48
        for i, it in enumerate(items):
            if i == 0:
                c.setFillColor(TEAL); c.roundRect(6, y - 5, sw - 12, 17, 4, stroke=0, fill=1); c.setFillColor(colors.white)
            else:
                c.setFillColor(NAVY)
            c.setFont("Body-B" if i == 0 else "Body", 8.6); c.drawString(14, y, it)
            if it == "WhatsApp":
                c.setFillColor(RED); c.circle(sw - 16, y + 3, 6, stroke=0, fill=1)
                c.setFillColor(colors.white); c.setFont("Body-B", 7); c.drawCentredString(sw - 16, y + 0.8, "3")
            y -= 22
        # tarjetas de indicadores
        x0 = sw + 10; cw = (W - x0 - 10 - 3 * 6) / 4
        kpis = [("14", "Citas hoy"), ("12", "Confirmadas"), ("5", "Agendadas por WhatsApp"), ("1", "Ausencia")]
        for i, (big, lab) in enumerate(kpis):
            xx = x0 + i * (cw + 6)
            c.setFillColor(SOFT); c.roundRect(xx, H - 70, cw, 36, 5, stroke=0, fill=1)
            c.setFillColor(TEAL if i < 3 else RED); c.setFont("Body-B", 14); c.drawString(xx + 7, H - 52, big)
            c.setFillColor(GREY); c.setFont("Body", 7.3); c.drawString(xx + 7, H - 64, lab)
        # agenda
        top = H - 84; bottom = 10
        cols = ["Dra. Rodríguez", "Dr. Vargas", "Higienista"]
        tw = 34
        gx = x0 + tw; gw = (W - gx - 10) / 3
        c.setFont("Body-B", 8.3); c.setFillColor(NAVY)
        for i, col in enumerate(cols):
            c.drawCentredString(gx + gw * i + gw / 2, top - 2, col)
        hours = ["8:00", "9:00", "10:00", "11:00", "12:00"]
        rh = (top - 10 - bottom) / len(hours)
        c.setLineWidth(0.4)
        for i, hr in enumerate(hours):
            yy = top - 10 - i * rh
            c.setStrokeColor(LINE); c.line(gx, yy, W - 10, yy)
            c.setFillColor(GREY); c.setFont("Body", 7.5); c.drawString(x0, yy - 9, hr)
        for i in range(4):
            c.line(gx + gw * i, top - 10, gx + gw * i, bottom)
        appts = [  # col, inicio(h desde 8), duración(h), texto, estado, color
            (0, 0.0, 1.0, "Ana Mora · Limpieza", "Confirmada por WhatsApp", TEAL),
            (0, 1.5, 1.5, "Luis Soto · Endodoncia", "Llegó", NAVY),
            (0, 3.5, 1.0, "Paciente nuevo · Valoración", "Agendada por IA", PURPLE),
            (1, 0.5, 1.0, "Carla Jiménez · Ortodoncia", "Confirmada", TEAL),
            (1, 2.0, 2.0, "Marco Rojas · Implante", "Presupuesto aceptado", NAVY),
            (2, 0.0, 0.75, "Sofía Araya · Profilaxis", "Confirmada", TEAL),
            (2, 1.0, 0.75, "Diego Mora · Profilaxis", "No asistió", RED),
            (2, 2.25, 0.75, "Espacio liberado", "Ofrecido a lista de espera", GOLD),
        ]
        for col, st, du, txt, est, colr in appts:
            yy = top - 10 - (st + du) * rh
            xx = gx + gw * col + 3
            c.setFillColor(colr); c.roundRect(xx, yy + 2, gw - 6, du * rh - 4, 4, stroke=0, fill=1)
            c.setFillColor(colors.white); c.setFont("Body-B", 7.6); c.drawString(xx + 5, yy + du * rh - 13, txt)
            c.setFont("Body", 7); c.drawString(xx + 5, yy + du * rh - 22, est)


class StatTile(Flowable):
    def __init__(self, big, label, w, h=70, color=TEAL):
        super().__init__(); self.big, self.label, self.w, self.h, self.color = big, label, w, h, color
    def wrap(self, *a): return self.w, self.h
    def draw(self):
        c = self.canv
        c.setFillColor(SOFT); c.roundRect(0, 0, self.w, self.h, 8, stroke=0, fill=1)
        c.setFillColor(self.color); c.rect(0, 8, 3.5, self.h - 16, stroke=0, fill=1)
        c.setFont("Body-B", 21); c.drawString(14, self.h - 30, self.big)
        p = Paragraph(self.label, S("st", fontSize=8.8, leading=11, textColor=GREY))
        _, ph = p.wrap(self.w - 22, 100); p.drawOn(c, 14, self.h - 36 - ph)


# ================================================================ PÁGINA
def make_doc(path, title, cover_fn, header_label):
    doc = BaseDocTemplate(path, pagesize=letter, leftMargin=M, rightMargin=M,
                          topMargin=0.85 * inch, bottomMargin=0.8 * inch,
                          title=title, author=f"{MARCA} · {EMPRESA}", subject=title)
    frame = Frame(M, 0.8 * inch, CW, PAGE_H - 1.65 * inch, id="f",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    def on_page(c, d):
        c.saveState()
        c.setFillColor(TEAL); c.rect(0, PAGE_H - 6, PAGE_W, 6, stroke=0, fill=1)
        draw_logo(c, M - 3, PAGE_H - 0.5 * inch - 4, 15, "horizontal-color")
        c.setFont("Body", 8.5); c.setFillColor(GREY); c.drawRightString(PAGE_W - M, PAGE_H - 0.5 * inch, header_label)
        c.setStrokeColor(LINE); c.setLineWidth(0.6); c.line(M, 0.6 * inch, PAGE_W - M, 0.6 * inch)
        c.setFont("Body", 8); c.setFillColor(GREY)
        c.drawString(M, 0.42 * inch, f"{MARCA} es una solución de {EMPRESA}  ·  {CONTACTO_WEB}  ·  WhatsApp {CONTACTO_WA}")
        c.drawRightString(PAGE_W - M, 0.42 * inch, f"{d.page}")
        c.restoreState()

    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[Frame(0, 0, PAGE_W, PAGE_H, id="cf")], onPage=cover_fn),
        PageTemplate(id="body", frames=[frame], onPage=on_page),
    ])
    return doc


def section_title(kicker, title, lead=None):
    out = [P(kicker.upper(), sKick), P(title, sH1), ColorBar()]
    if lead:
        out += [P(lead, sLead), Spacer(1, 8)]
    return out


def tbl(data, widths, header=True, zebra=True, extra=None, head_color=NAVY, pad=5):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
          ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), head_color))
    if zebra:
        for r in range(1 if header else 0, len(data)):
            if r % 2 == 0:
                st.append(("BACKGROUND", (0, r), (-1, r), SOFT2))
    if extra:
        st += extra
    t.setStyle(TableStyle(st))
    return t


def note_box(html, bg=SOFT, bar=TEAL):
    t = Table([[P(html, S("nb", fontSize=10, leading=14))]], colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3, bar),
                           ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
    return t


def draw_logo(c, x, y, height, variant="horizontal-blanco"):
    """Dibuja el logo aprobado (PNG transparente) con la esquina inferior izquierda en (x, y)."""
    from reportlab.lib.utils import ImageReader
    img = ImageReader(os.path.join(LOGO_DIR, f"clinicas360-logo-{variant}.png"))
    iw, ih = img.getSize()
    w = height * iw / ih
    c.drawImage(img, x, y, width=w, height=height, mask="auto")
    return w


def logo_text(c, x, y, size=50, color=colors.white):
    """Dibuja 'Clínicas' + '360' en color de acento."""
    c.setFont("Body-B", size); c.setFillColor(color)
    base = "Clínicas"
    c.drawString(x, y, base)
    w = pdfmetrics.stringWidth(base, "Body-B", size)
    c.setFillColor(MINT); c.drawString(x + w, y, "360")


# =================================================================
#                    1) CATÁLOGO DENTAL (CLIENTES)
# =================================================================
def cover_catalog(c, d):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    c.setFillColor(TEAL); c.circle(PAGE_W + 30, PAGE_H - 120, 260, stroke=0, fill=1)
    c.setFillColor(MINT); c.circle(PAGE_W - 40, PAGE_H - 330, 120, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#123561")); c.circle(-60, 90, 200, stroke=0, fill=1)
    # diente estilizado
    cx, cy = PAGE_W - 150, PAGE_H - 210
    c.setFillColor(colors.white)
    pth = c.beginPath()
    pth.moveTo(cx - 52, cy + 40)
    pth.curveTo(cx - 70, cy + 90, cx - 10, cy + 95, cx, cy + 70)
    pth.curveTo(cx + 10, cy + 95, cx + 70, cy + 90, cx + 52, cy + 40)
    pth.curveTo(cx + 45, cy + 10, cx + 40, cy - 10, cx + 32, cy - 55)
    pth.curveTo(cx + 26, cy - 85, cx + 10, cy - 80, cx + 8, cy - 50)
    pth.curveTo(cx + 5, cy - 25, cx - 5, cy - 25, cx - 8, cy - 50)
    pth.curveTo(cx - 10, cy - 80, cx - 26, cy - 85, cx - 32, cy - 55)
    pth.curveTo(cx - 40, cy - 10, cx - 45, cy + 10, cx - 52, cy + 40)
    pth.close(); c.drawPath(pth, stroke=0, fill=1)
    c.setFillColor(MINT); c.circle(cx + 30, cy + 62, 5, stroke=0, fill=1)
    x = M
    c.setFont("Body-B", 11); c.setFillColor(MINT)
    c.drawString(x, PAGE_H - 1.2 * inch, f"CATÁLOGO DE SERVICIOS {ANIO}  ·  CLÍNICAS DENTALES")
    draw_logo(c, x - 6, PAGE_H - 4.3 * inch - 4, 76)
    c.setFillColor(colors.white); c.setFont("Body", 19)
    c.drawString(x, PAGE_H - 4.75 * inch, "Su clínica dental agendando por WhatsApp 24/7")
    c.drawString(x, PAGE_H - 5.05 * inch, "y administrada desde un solo panel.")
    c.setFillColor(MINT); c.rect(x, PAGE_H - 5.45 * inch, 60, 4, stroke=0, fill=1)
    items = ["Asistente de WhatsApp con IA que agenda citas", "Panel de gestión de la clínica",
             "Recordatorios y confirmaciones automáticas", "Recepcionista virtual con voz",
             "Redes sociales y videos", "Reseñas en Google y recuperación de pacientes"]
    c.setFont("Body", 12.5)
    yy = PAGE_H - 6.1 * inch
    for it in items:
        c.setFillColor(MINT); c.circle(x + 4, yy + 4, 3, stroke=0, fill=1)
        c.setFillColor(colors.white); c.drawString(x + 16, yy, it)
        yy -= 22
    c.setFont("Body", 9.5); c.setFillColor(colors.HexColor("#A9BCD0"))
    c.drawString(x, 0.7 * inch, f"Una solución de {EMPRESA}   ·   {CONTACTO_WEB}   ·   WhatsApp {CONTACTO_WA}")
    c.restoreState()


SERVICIOS = [
    dict(n="01", t="Asistente de WhatsApp con IA",
         q="Un asistente en el WhatsApp de la clínica que conversa como una persona, responde al instante "
           "y agenda citas directamente en el Panel, las 24 horas.",
         inc=["Responde preguntas frecuentes con la información real de la clínica: horarios, ubicación, "
              "servicios, precios de referencia y formas de pago.",
              "Consulta los espacios libres de cada odontólogo y agenda, reprograma o cancela citas.",
              "Registra al paciente nuevo (nombre, cédula, motivo de consulta, alergias) antes de que llegue.",
              "Detecta urgencias (dolor fuerte, sangrado, golpes) y avisa de inmediato al equipo.",
              "Cuando hace falta, la recepción toma la conversación desde el Panel con un clic."],
         b="El paciente que escribe primero, agenda primero, incluso un domingo a las 9 p.m."),
    dict(n="02", t=f"Panel de Gestión {MARCA}",
         q="El sistema donde la clínica administra todo: agenda, pacientes, conversaciones y resultados. "
           "Funciona en computadora, tableta y celular, sin instalar nada.",
         inc=["Agenda por odontólogo y por sillón, con vista diaria y semanal y estados de cada cita.",
              "Ficha de cada paciente con historial de citas, notas clínicas y archivos (radiografías, fotos).",
              "Bandeja de WhatsApp compartida: todo el equipo ve y responde desde un solo lugar.",
              "Catálogo de servicios con duración, precio de referencia e indicaciones previas y posteriores.",
              "Usuarios con permisos por rol: administración, recepción y odontólogos.",
              "Indicadores del día y reportes mensuales: citas, ausencias, pacientes nuevos y origen."],
         b="Todo en un solo lugar: sin cuadernos, sin hojas de Excel, sin mensajes perdidos."),
    dict(n="03", t="Recordatorios, Confirmaciones y Lista de Espera",
         q="Mensajes automáticos que reducen las ausencias y llenan los espacios que quedan libres.",
         inc=["Recordatorio 48 h y 3 h antes, con respuesta Confirmar / Reprogramar que actualiza el Panel.",
              "Lista de espera: si alguien cancela, el espacio se ofrece por WhatsApp a otros pacientes.",
              "Indicaciones automáticas antes y después del tratamiento (extracción, endodoncia, blanqueamiento).",
              "Seguimiento al día siguiente: \"¿Cómo se siente después de su procedimiento?\""],
         b="Menos sillones vacíos y pacientes que se sienten cuidados."),
    dict(n="04", t=f"Página de la Clínica en {MARCA} y Agenda en Línea",
         q="Cada clínica tiene su propia página dentro de Clínicas360, lista para compartir en redes y Google.",
         inc=["Servicios, equipo, horarios, ubicación y reseñas.",
              "Botón para agendar en línea conectado a la misma agenda del Panel.",
              "Botón directo al asistente de WhatsApp.",
              "Dirección propia de la clínica (por ejemplo, clinicas360.com/su-clinica)."],
         b="Presencia digital profesional desde el primer día, sin pagar un sitio web aparte."),
    dict(n="05", t="Reseñas en Google",
         q="Más estrellas y más reseñas para aparecer primero cuando alguien busca \"dentista cerca de mí\".",
         inc=["Después de la cita, el paciente recibe por WhatsApp una encuesta corta de satisfacción.",
              "Si está satisfecho, se le invita a dejar su reseña en Google con un enlace directo.",
              "Si no quedó satisfecho, la clínica recibe la alerta primero para resolverlo.",
              "Planes Profesional y Clínica 360: optimización del Perfil de Google y respuesta a reseñas."],
         b="Las reseñas son el primer filtro que usa un paciente nuevo para elegir clínica."),
    dict(n="06", t="Recepcionista Virtual con Voz",
         q="Contesta las llamadas de la clínica con voz natural cuando la recepción está ocupada o fuera de horario. "
           "Disponible desde el plan Profesional.",
         inc=["Responde preguntas frecuentes y agenda en el mismo Panel que el asistente de WhatsApp.",
              "Transfiere urgencias al odontólogo de turno.",
              "Registra cada llamada en la ficha del paciente, con resumen de lo conversado.",
              "Funciona con desvío de llamadas desde el número actual de la clínica."],
         b="Ninguna llamada perdida = ningún paciente que se va con la competencia."),
    dict(n="07", t="Recuperación de Pacientes y Seguimiento de Presupuestos",
         q="Campañas automáticas para recuperar ingresos que la clínica ya tiene en su base de pacientes.",
         inc=["Pacientes sin visita en 6-12 meses reciben una invitación personalizada a su control o limpieza.",
              "Seguimiento de presupuestos no aceptados (implantes, ortodoncia, rehabilitación) en los días 2, 7 y 21.",
              "Información sobre opciones de financiamiento y pago en tractos.",
              "Felicitación de cumpleaños con un beneficio especial."],
         b="El paciente más barato de conseguir es el que ya conoce la clínica."),
    dict(n="08", t="Redes Sociales en Piloto Automático",
         q="Publicaciones diarias en Facebook, Instagram y TikTok, creadas y programadas por nosotros para atraer pacientes.",
         inc=["2, 4 o 10 publicaciones diarias según el plan, repartidas entre Facebook, Instagram y TikTok.",
              "Criterio de ventas cada día: educar, generar confianza, promocionar un tratamiento y llamar a agendar.",
              "Cada publicación lleva al asistente de WhatsApp, que responde y agenda al instante.",
              "La clínica aprueba una vez al mes los temas y promociones; después todo se publica solo."],
         b="Su clínica aparece todos los días en redes y cada publicación invita a agendar."),
    dict(n="09", t="Videos, Reels y TikToks",
         q="Videos cortos que generan confianza y atraen pacientes nuevos.",
         inc=["1, 2 o 6 videos al mes según el plan, con guiones listos para grabar con el celular.",
              "Edición con subtítulos, música con licencia y logotipo.",
              "Avatar digital del doctor (plan Clínica 360, con su autorización por escrito).",
              "Videos que explican tratamientos y testimonios de pacientes (con permiso firmado)."],
         b="El video es el formato con más alcance en redes sociales hoy."),
    dict(n="10", t="Anuncios en Meta y Google",
         q="Campañas para atraer pacientes nuevos para los tratamientos que más le interesan a la clínica.",
         inc=["Campañas por zona y por tratamiento (implantes, ortodoncia, estética dental).",
              "Los anuncios llevan directo al asistente de WhatsApp, que responde y agenda al instante.",
              "El Panel muestra cuántas citas salieron de cada campaña.",
              "La inversión en anuncios la paga la clínica directamente a Meta o Google."],
         b="Pacientes nuevos de forma predecible y medida."),
]


def service_block(s):
    head = Table([[P(f'<font color="#2EC4B6">{s["n"]}</font>', S("num", fontName="Body-B", fontSize=22, leading=24)),
                   P(s["t"], S("stt", fontName="Body-B", fontSize=14.5, leading=17))]], colWidths=[38, CW - 38])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    inner = [head, Spacer(1, 3), P(s["q"], S("q", textColor=GREY)), Spacer(1, 4), P("Qué incluye", sCellB)]
    inner += bullets(s["inc"], mark="check")
    ben = Table([[P(f'<b>Beneficio clave:</b> {s["b"]}', S("bn", fontSize=10, leading=13, textColor=TEAL))]],
                colWidths=[CW - 28])
    ben.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), SOFT), ("LEFTPADDING", (0, 0), (-1, -1), 9),
                             ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    inner += [Spacer(1, 4), ben]
    box = Table([[inner]], colWidths=[CW])
    box.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.7, LINE), ("LINEBEFORE", (0, 0), (0, -1), 3.5, TEAL),
                             ("LEFTPADDING", (0, 0), (-1, -1), 14), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                             ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 11)]))
    return KeepTogether([box, Spacer(1, 12)])


def plan_card(p, w):
    color = TEAL if p["top"] else NAVY
    rows = [
        [P("MÁS ELEGIDO" if p["top"] else " ", S("bd", fontName="Body-B", fontSize=8.5, leading=10,
                                                  textColor=GOLD if p["top"] else colors.white, alignment=TA_CENTER))],
        [P(p["nombre"], S("pn", fontName="Body-B", fontSize=19, leading=22, textColor=colors.white, alignment=TA_CENTER))],
        [P(f'<font size="30"><b>{money(p["precio"])}</b></font><font size="10"> /mes</font>',
           S("pp", fontSize=10, leading=34, textColor=colors.white, alignment=TA_CENTER))],
        [P(f'Instalación única: {money(p["setup"])}', S("ps", fontSize=8.8, leading=11,
                                                         textColor=colors.HexColor("#CFE3EA"), alignment=TA_CENTER))],
        [P(p["sub"], S("pd", fontSize=8.8, leading=11.3, textColor=GREY, alignment=TA_CENTER))],
    ]
    t = Table(rows, colWidths=[w])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 3), color), ("BACKGROUND", (0, 4), (-1, 4), colors.white),
        ("BOX", (0, 0), (-1, -1), 1.2 if p["top"] else 0.6, GOLD if p["top"] else LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, 3), (-1, 3), 10),
        ("TOPPADDING", (0, 4), (-1, 4), 7), ("BOTTOMPADDING", (0, 4), (-1, 4), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
    return t


FEATURES = [
    ("Asistente de WhatsApp con IA 24/7", "1.000 conv./mes", "2.500 conv./mes", "Ilimitado*"),
    (f"Panel {MARCA}: agenda, pacientes y bandeja", True, True, True),
    ("Profesionales en agenda / usuarios del Panel", "2 / 3", "5 / 8", "12 / ilimitados"),
    ("Agenda, cambios y cancelación por WhatsApp", True, True, True),
    ("Recordatorios, confirmación y lista de espera", True, True, True),
    ("Pre-registro e indicaciones antes y después", True, True, True),
    (f"Página de la clínica en {MARCA} + agenda en línea", True, True, True),
    ("Encuesta de satisfacción y solicitud de reseñas", True, True, True),
    ("Llamadas: recepcionista virtual de voz", CROSS, "500 min/mes", "1.500 min/mes"),
    ("Recuperación de pacientes inactivos", CROSS, True, True),
    ("Seguimiento de presupuestos no aceptados", CROSS, True, True),
    ("Perfil de Google optimizado + respuesta a reseñas", CROSS, True, True),
    ("Publicaciones en redes con criterio de ventas", "2 por día", "4 por día", "10 por día"),
    ("Videos / reels editados", "1 por mes", "2 por mes", "6 por mes"),
    ("Atención bilingüe (español / inglés)", CROSS, CROSS, True),
    ("Avatar digital del doctor para videos", CROSS, CROSS, True),
    ("Anuncios Meta / Google (inversión aparte)", CROSS, CROSS, True),
    ("Facturación electrónica (en desarrollo)", CROSS, CROSS, "Próximamente"),
    ("Reportes", "Mensual", "Mensual + llamada", "Reunión estratégica"),
    ("Soporte", "WhatsApp, horario hábil", "Prioritario", "Gerente de cuenta"),
]


def comparison_table():
    data = [[P("Incluye", sCellW)] + [P(p["nombre"], sCellWC) for p in PLANES]]
    for f in FEATURES:
        row = [P(f[0], sCell)]
        for v in f[1:]:
            row.append(P(CHECK if v is True else v, sCellC))
        data.append(row)
    w0 = CW * 0.43; wr = (CW - w0) / 3
    return tbl(data, [w0, wr, wr, wr], pad=2.6, extra=[
        ("BACKGROUND", (2, 0), (2, 0), TEAL),
        ("LINEBEFORE", (2, 0), (2, -1), 1, GOLD), ("LINEAFTER", (2, 0), (2, -1), 1, GOLD)])


def build_catalog():
    path = os.path.join(OUT_DIR, "Clinicas360_Dental_Catalogo.pdf")
    doc = make_doc(path, f"{MARCA} {VERTICAL} - Catálogo de servicios", cover_catalog,
                   "Catálogo de servicios · Clínicas dentales")
    st = [NextPageTemplate("body"), PageBreak()]

    # ---------- Oportunidad
    st += section_title("La oportunidad", "Su clínica pierde pacientes todos los días… sin darse cuenta",
                        "La mayoría de las clínicas dentales no tienen un problema de calidad clínica: tienen un "
                        "problema de <b>atención, seguimiento y organización</b>. Estas son las fugas más comunes:")
    fugas = [
        ("Mensajes de WhatsApp sin responder",
         "Mientras la recepción atiende a un paciente, los mensajes se acumulan. Fuera de horario nadie contesta, "
         "y ese paciente le escribe a la siguiente clínica."),
        ("Citas a las que el paciente no llega", "Cada ausencia es un sillón vacío y un ingreso que no se recupera."),
        ("Agenda en cuadernos, Excel o varios sistemas",
         "Doble agenda, información repartida y nadie sabe cuántos pacientes nuevos llegaron este mes."),
        ("Presupuestos y pacientes que no regresan",
         "Implantes u ortodoncia cotizados sin seguimiento, y pacientes que nunca volvieron a su limpieza."),
        ("Redes sociales abandonadas", "Publicar con constancia requiere tiempo que el equipo clínico no tiene."),
    ]
    rows = [[P(f'<font color="#C8553D"><b>{i}</b></font>', S("n", fontSize=16, leading=18, alignment=TA_CENTER)),
             [P(f"<b>{a}</b>"), P(b, sSmall)]] for i, (a, b) in enumerate(fugas, 1)]
    t = Table(rows, colWidths=[30, CW - 30])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2)]))
    st += [t, Spacer(1, 12), P("Nuestra solución", sH2),
           P(f"<b>{MARCA}</b> une un <b>asistente de WhatsApp con Inteligencia Artificial</b> y un <b>Panel de "
             "gestión</b> para la clínica. El paciente agenda por WhatsApp a cualquier hora y la cita aparece de "
             "inmediato en la agenda del Panel, con recordatorios y seguimiento automáticos.", sBody),
           Spacer(1, 10)]
    tw = (CW - 3 * 10) / 4
    tiles = [StatTile("24/7", "Atención y agenda por WhatsApp, incluso feriados.", tw),
             StatTile("< 1 min", "Tiempo de respuesta a cada mensaje nuevo.", tw),
             StatTile("$99", "Por mes, para empezar con el plan Conecta.", tw),
             StatTile("0", "Contratos de permanencia en el plan mensual.", tw, color=GOLD)]
    tt = Table([tiles], colWidths=[tw + 10] * 3 + [tw])
    tt.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    st += [tt, PageBreak()]

    # ---------- Cómo funciona + Panel
    st += section_title("Cómo funciona", "WhatsApp + Panel: un solo sistema",
                        "Todo lo que pasa en WhatsApp se refleja en el Panel, y todo lo que la clínica cambia "
                        "en el Panel lo sabe el asistente.")
    st += [FlowRow([("Paciente", "Escribe al WhatsApp de la clínica"),
                    ("Asistente IA", "Responde, consulta espacios y agenda"),
                    (f"Panel {MARCA}", "La cita aparece en la agenda"),
                    ("Automatizaciones", "Recordatorio, confirmación y seguimiento")], CW), Spacer(1, 16),
           PanelMock(CW, 292), Spacer(1, 4),
           P(f"Vista ilustrativa del Panel {MARCA}: agenda del día por odontólogo, citas agendadas por el asistente, "
             "confirmaciones por WhatsApp y espacios liberados ofrecidos a la lista de espera.", sTiny), PageBreak()]

    # ---------- Servicios
    st += section_title("Servicios", "Lo que hacemos por su clínica",
                        "Diez servicios que funcionan juntos. El plan Conecta incluye los servicios 1 al 5, 8 y 9; "
                        "los demás se suman con los planes Profesional y Clínica 360.")
    for s in SERVICIOS:
        st.append(service_block(s))

    # ---------- Chat
    st.append(PageBreak())
    st += section_title("Así se ve en acción", "Así conversa el asistente de WhatsApp",
                        "Ejemplo ilustrativo: un paciente escribe un domingo por la noche. Sin intervención del "
                        "personal, el asistente responde, agenda y la cita queda en el Panel.")
    chat = ChatMock([
        ("p", "Hola, buenas noches. ¿Tienen espacio esta semana para una limpieza? Me sangran un poco las encías."),
        ("b", "¡Hola! Con gusto le ayudo. Soy el asistente virtual de Clínica Dental Ejemplo. "
              "Para limpieza y revisión de encías tengo estos espacios:<br/>"
              "1) Martes 10:00 a.m.<br/>2) Miércoles 3:30 p.m.<br/>3) Jueves 5:00 p.m."),
        ("p", "El miércoles 3:30 me sirve"),
        ("b", "¡Listo! Su cita quedó para el <b>miércoles a las 3:30 p.m.</b> con la Dra. Rodríguez. "
              "¿Me indica su nombre completo y si es su primera visita?"),
        ("p", "Ana Mora, sí es la primera vez"),
        ("b", "Gracias, Ana. Le envío la ubicación y un formulario corto de pre-registro. "
              "El martes le recordaré su cita. ¡Que descanse!"),
    ], width=CW * 0.56)
    side = [P("Lo que pasó en 2 minutos", sH3)] + bullets([
        "Respondió un domingo a las 9 p.m.",
        "Consultó los espacios reales de la agenda.",
        "Agendó la cita y creó la ficha de la paciente en el Panel.",
        "Envió ubicación y formulario de pre-registro.",
        "Programó los recordatorios de 48 h y 3 h.",
        "La recepción la verá el lunes en la agenda, ya confirmada.",
    ], mark="check") + [Spacer(1, 10),
        P("Si el paciente escribe \"tengo mucho dolor y la cara hinchada\", el asistente lo marca como "
          "<b>urgencia</b> y avisa de inmediato al equipo.", sSmall), Spacer(1, 8),
        P("El asistente <b>no diagnostica ni receta</b>: orienta, agenda y deriva al profesional.", sSmall)]
    t = Table([[chat, side]], colWidths=[CW * 0.56 + 16, CW * 0.44 - 16])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (1, 0), (1, 0), 16),
                           ("LEFTPADDING", (0, 0), (0, 0), 0)]))
    st += [t, PageBreak()]

    # ---------- Planes
    st += section_title("Planes y precios", "Elija el plan para su clínica",
                        "Precios en USD más IVA. Pago mensual, sin permanencia. Puede cambiar de plan cuando quiera.")
    cw = (CW - 2 * 10) / 3
    cards = Table([[plan_card(p, cw) for p in PLANES]], colWidths=[cw + 10, cw + 10, cw])
    cards.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st += [cards, Spacer(1, 8), comparison_table(), Spacer(1, 4),
           P("* Uso razonable. El plan Conecta no incluye atención de llamadas: se agrega subiendo a Profesional "
             "o con la recepcionista de voz como servicio individual.", sTiny), PageBreak()]

    # ---------- A la medida
    st += section_title("A la medida", "Servicios individuales y complementos",
                        "Para clínicas que necesitan solo una pieza o quieren potenciar su plan.")
    indiv = [
        ["Servicio", "Precio", "Detalle"],
        [f"Solo Panel {MARCA} (sin asistente IA)", "$49 /mes", "Agenda, pacientes y recordatorios. 2 profesionales."],
        ["Profesional adicional en agenda", "$15 /mes", "Incluye 2 usuarios adicionales del Panel."],
        ["Recepcionista de voz (para plan Conecta)", "$99 /mes", "300 minutos incluidos."],
        ["Minutos de voz adicionales", "$0,15 /min", "O paquete de 1.000 minutos por $120."],
        ["Facturación electrónica integrada", "En desarrollo", "Aún no disponible. Se incluirá en el plan Clínica 360 cuando esté lista."],
        ["Migración desde otro sistema", "$99", "Pago único: pacientes y citas futuras."],
        ["Pack de 4 videos / reels extra", "$120", "Guion, edición y subtítulos."],
        ["Avatar digital del doctor", "$250", "Pago único. Requiere autorización por escrito."],
        ["Sesión de foto y video en la clínica", "$275", "Medio día. Material para 2-3 meses."],
        ["Gestión de anuncios Meta / Google", "$199 /mes", "Incluido en Clínica 360. Inversión aparte."],
        ["Sede adicional", "+40 % del plan", "Agenda y número de WhatsApp propios."],
    ]
    data = [[P(c, sCellW) for c in indiv[0]]] + [[P(r[0], sCellB), P(r[1], sCellB), P(r[2], sCell)] for r in indiv[1:]]
    st += [tbl(data, [CW * 0.40, CW * 0.17, CW * 0.43]), Spacer(1, 16), P("Promociones de lanzamiento", sH2)]
    promos = [
        ("50 % de descuento el primer mes", "En cualquier plan, para que compruebe los resultados."),
        ("Pago anual: 2 meses gratis", "Paga 10 meses y recibe 12. La instalación no tiene costo."),
        ("Garantía de 30 días", "Si en los primeros 30 días no está satisfecho, le devolvemos la mensualidad."),
        ("Programa de referidos", "Por cada clínica que nos recomiende y contrate, recibe 1 mes gratis."),
        ("Clínicas fundadoras", "Las primeras 10 clínicas mantienen el precio de lanzamiento por 24 meses."),
    ]
    rows = [[P(CHECK, S("c", fontSize=13, leading=15)), P(f"<b>{a}</b><br/>{b}")] for a, b in promos]
    t = Table(rows, colWidths=[22, CW - 22])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, -1), SOFT),
                           ("LINEBELOW", (0, 0), (-1, -2), 0.6, colors.white),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10)]))
    st += [t, PageBreak()]

    # ---------- ROI
    st += section_title("Retorno de la inversión", "¿Cuánto puede recuperar su clínica?",
                        "Ejemplo ilustrativo para una clínica de 3 sillones. Las cifras son supuestos conservadores "
                        "para explicar el cálculo; los resultados reales dependen de cada clínica y se ven en los "
                        "reportes del Panel.")
    roi = [  # concepto, cantidad Conecta, cantidad Profesional, ticket
        ("Citas que se dejan de perder (recordatorios y lista de espera)", 8, 10, 60),
        ("Pacientes nuevos atendidos fuera de horario", 4, 6, 60),
        ("Pacientes inactivos que regresan a control o limpieza", 0, 5, 55),
        ("Tratamiento de alto valor cerrado por seguimiento de presupuesto", 0, 1, 900),
    ]
    data = [[P("Fuente de ingreso recuperado", sCellW), P("Ticket", sCellWC),
             P("Conecta<br/>cant. / ingreso", sCellWC), P("Profesional<br/>cant. / ingreso", sCellWC)]]
    t1 = t2 = 0
    for a, q1, q2, tk in roi:
        t1 += q1 * tk; t2 += q2 * tk
        data.append([P(a, sCell), P(money(tk), sCellC),
                     P(f"{q1} / <b>{money(q1 * tk)}</b>" if q1 else CROSS, sCellC),
                     P(f"{q2} / <b>{money(q2 * tk)}</b>", sCellC)])
    p1, p2 = PLANES[0]["precio"], PLANES[1]["precio"]
    data.append([P("<b>Ingreso adicional estimado / mes</b>", sCellB), "", P(f"<b>{money(t1)}</b>", sCellC), P(f"<b>{money(t2)}</b>", sCellC)])
    data.append([P("Inversión mensual del plan", sCell), "", P(money(p1), sCellC), P(money(p2), sCellC)])
    data.append([P("<b>Retorno por cada $1 invertido</b>", sCellW), "",
                 P(f"<b>${t1 / p1:.1f}</b>".replace(".", ","), sCellWC), P(f"<b>${t2 / p2:.1f}</b>".replace(".", ","), sCellWC)])
    n = len(data)
    st += [tbl(data, [CW * 0.46, CW * 0.12, CW * 0.21, CW * 0.21], extra=[
        ("SPAN", (0, n - 3), (1, n - 3)), ("SPAN", (0, n - 2), (1, n - 2)), ("SPAN", (0, n - 1), (1, n - 1)),
        ("BACKGROUND", (0, n - 3), (-1, n - 3), SOFT), ("BACKGROUND", (0, n - 1), (-1, n - 1), TEAL)]),
        Spacer(1, 10),
        P("Con recuperar <b>dos citas de limpieza al mes</b>, el plan Conecta ya se paga solo.", sLead),
        Spacer(1, 14), P("Además del dinero: tiempo y orden", sH2)]
    st += bullets([
        "La recepción deja de contestar las mismas 20 preguntas todos los días.",
        "Menos llamadas para confirmar citas: el sistema confirma solo.",
        "Toda la información de pacientes y citas en un solo lugar, disponible para el equipo.",
        "Números claros cada mes: citas, ausencias, pacientes nuevos y de dónde vienen.",
    ], mark="check")
    st.append(PageBreak())

    # ---------- Implementación
    st += section_title("Cómo empezamos", "Implementación en 4 pasos",
                        "Nosotros hacemos todo el trabajo técnico. A la clínica solo le pedimos una reunión inicial "
                        "y revisar la información.")
    pasos = [
        ("Días 1-3", "Diagnóstico y configuración",
         "Reunión de 60 min: servicios, duración de cada cita, precios de referencia, horarios y odontólogos. "
         "Creamos la clínica en el Panel y conectamos el WhatsApp."),
        ("Días 4-7", "Entrenamiento del asistente",
         "Cargamos la información de la clínica, las reglas de agenda y de urgencias. La clínica prueba el "
         "asistente desde su propio celular y aprueba."),
        ("Días 8-10", "Lanzamiento y capacitación",
         "Activamos el asistente y los recordatorios. Capacitación de 45 min al equipo para usar el Panel."),
        ("Mes 1 en adelante", "Optimización continua",
         "Ajustamos respuestas según las conversaciones reales y revisamos juntos los reportes."),
    ]
    rows = []
    for i, (w, a, b) in enumerate(pasos, 1):
        num = Table([[P(f"<b>{i}</b>", S("nn", fontSize=18, leading=20, textColor=colors.white, alignment=TA_CENTER))]],
                    colWidths=[34], rowHeights=[34])
        num.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), TEAL), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                 ("ROUNDEDCORNERS", [17, 17, 17, 17])]))
        rows.append([num, [P(w.upper(), sKick), P(f"<b>{a}</b>", S("pa", fontSize=12, leading=15)), P(b, sSmall)]])
    t = Table(rows, colWidths=[50, CW - 50])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 11),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    st += [t, P("Lo que necesitamos de la clínica", sH2)]
    st += bullets([
        "El número de WhatsApp de la clínica (puede ser el actual).",
        "Lista de servicios con su duración, precios de referencia, horarios y odontólogos.",
        "Lista de pacientes actual si desea migrarla (Excel u otro sistema).",
        "Logotipo y fotos de la clínica y del equipo para su página en Clínicas360.",
    ])
    st += [Spacer(1, 8), P("Privacidad y ética", sH2)]
    st += bullets([
        "Datos de pacientes tratados conforme a la <b>Ley N.° 8968</b> de Protección de la Persona frente al "
        "Tratamiento de sus Datos Personales (Costa Rica).",
        "Información cifrada, separada por clínica, con respaldos diarios y registro de quién accede a qué.",
        "El asistente se identifica como asistente virtual, no tiene acceso a las notas clínicas y siempre ofrece hablar con una persona.",
        "Fotos, testimonios y antes/después solo con consentimiento firmado del paciente.",
        "La información pertenece a la clínica: si cancela el servicio, se la entregamos completa.",
    ])
    st.append(PageBreak())

    # ---------- FAQ + CTA
    st += section_title("Preguntas frecuentes", "Lo que nos suelen preguntar")
    faqs = [
        ("¿El plan Conecta contesta llamadas?",
         "No. Conecta incluye WhatsApp, el Panel y las publicaciones en redes, pero no llamadas. Si quiere que también se atiendan, puede subir al plan "
         "Profesional o agregar la recepcionista de voz por $99 al mes."),
        ("¿Puedo seguir usando mi número de WhatsApp actual?",
         "Sí. Conectamos el número de la clínica al asistente y la recepción puede seguir respondiendo desde el Panel."),
        ("¿Los pacientes se dan cuenta de que es un asistente virtual?",
         "El asistente se presenta como asistente virtual de la clínica, por transparencia. Conversa de forma natural "
         "y los pacientes valoran la respuesta inmediata."),
        ("¿Qué pasa si el asistente no sabe responder algo?",
         "Le indica al paciente que una persona del equipo le contactará y avisa a la recepción en el Panel."),
        ("Ya uso otro sistema de citas, ¿tengo que cambiarlo?",
         "Le recomendamos usar el Panel Clínicas360 para que el asistente agende en tiempo real. Migramos sus "
         "pacientes y citas futuras para que el cambio sea rápido."),
        ("¿Hay contrato de permanencia?",
         "No en el plan mensual. Puede cancelar con 30 días de aviso y le entregamos toda su información."),
        ("¿Funciona para otras especialidades?",
         f"Sí. {MARCA} también está pensado para clínicas estéticas, fisioterapia, psicología, veterinarias y "
         "consultorios médicos. Empezamos con clínicas dentales."),
    ]
    for q, a in faqs:
        st.append(KeepTogether([P(f"<b>{q}</b>", S("fq", fontSize=11, leading=14)), P(a, sSmall), Spacer(1, 7)]))
    st.append(Spacer(1, 8))
    cta = Table([[[P("Agende una demostración gratuita de 20 minutos",
                     S("ct", fontName="Body-B", fontSize=17, leading=21, textColor=colors.white, alignment=TA_CENTER)),
                   Spacer(1, 4),
                   P("Le mostramos el asistente y el Panel funcionando con la información de <b>su</b> clínica.",
                     S("ct2", fontSize=11, leading=14, textColor=colors.HexColor("#D6F2EF"), alignment=TA_CENTER)),
                   Spacer(1, 8),
                   P(f"WhatsApp <b>{CONTACTO_WA}</b> &nbsp;·&nbsp; {CONTACTO_EMAIL} &nbsp;·&nbsp; {CONTACTO_WEB}",
                     S("ct3", fontSize=11, leading=14, textColor=colors.white, alignment=TA_CENTER))]]], colWidths=[CW])
    cta.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("TOPPADDING", (0, 0), (-1, -1), 18),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 18), ("ROUNDEDCORNERS", [10, 10, 10, 10])]))
    st.append(cta)
    doc.build(st)
    return path


# =================================================================
#                 2) PLAN DE NEGOCIO (USO INTERNO)
# =================================================================
def internal_cover(title, subtitle, items, footnote):
    def _cover(c, d):
        c.saveState()
        c.setFillColor(SOFT2); c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
        c.setFillColor(NAVY); c.rect(0, PAGE_H - 4.4 * inch, PAGE_W, 4.4 * inch, stroke=0, fill=1)
        c.setFillColor(TEAL); c.circle(PAGE_W - 60, PAGE_H - 60, 160, stroke=0, fill=1)
        c.setFillColor(RED); c.roundRect(M, PAGE_H - 1.25 * inch, 150, 22, 4, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Body-B", 10)
        c.drawCentredString(M + 75, PAGE_H - 1.25 * inch + 7, "USO INTERNO - NO COMPARTIR")
        draw_logo(c, M - 3, PAGE_H - 2.05 * inch - 6, 32)
        c.setFillColor(colors.white); c.setFont("Body-B", 38); c.drawString(M, PAGE_H - 2.75 * inch, title)
        c.setFont("Body", 16); c.drawString(M, PAGE_H - 3.15 * inch, subtitle)
        c.setFont("Body-B", 13)
        y = PAGE_H - 5.2 * inch
        for i, t in enumerate(items, 1):
            c.setFillColor(TEAL); c.drawString(M, y, f"{i:02d}")
            c.setFillColor(NAVY); c.drawString(M + 30, y, t)
            y -= 25
        c.setFont("Body", 9); c.setFillColor(GREY); c.drawString(M, 0.7 * inch, footnote)
        c.restoreState()
    return _cover


def build_internal():
    path = os.path.join(OUT_DIR, "Clinicas360_Plan_Negocio_INTERNO.pdf")
    cover = internal_cover("Plan de Negocio", f"{EMPRESA} · Plataforma para clínicas, iniciando con dentistas",
                           ["Plataforma propia y estructura de costos", "Costo variable y margen por plan",
                            "Punto de equilibrio y proyección", "Estrategia multi-especialidad",
                            "Estrategia comercial y guion de venta", "Objeciones", "Riesgos y cómo mitigarlos",
                            "Hoja de ruta de 90 días"],
                           "Costos aproximados a diciembre 2026: reemplazar por los valores reales en CONFIG del generador.")
    doc = make_doc(path, f"{MARCA} - Plan de negocio (interno)", cover, "Plan de negocio · USO INTERNO")
    st = [NextPageTemplate("body"), PageBreak()]
    precios = [p["precio"] for p in PLANES]

    # ---------- 01 Plataforma
    st += section_title("01 · Plataforma", "Ventaja: infraestructura propia",
                        f"{EMPRESA} ya opera la recepcionista de voz con Qwen, una PBX propia y un gateway de WhatsApp "
                        "propio. Eso convierte los costos por uso (minutos, mensajes, tokens) en costos fijos que se "
                        "diluyen con cada cliente nuevo: es lo que permite precios agresivos con buen margen.")
    comp = [
        ["Componente", "Solución", "Tipo de costo", "Notas"],
        ["Asistente de texto", "Qwen auto-hospedado", "Fijo (GPU)", "Sin costo por token. Escala con la capacidad del servidor GPU."],
        ["WhatsApp", "Gateway propio", "Fijo", "Sin cuota por mensaje. Ver riesgos en la sección 07."],
        ["Voz (planes Profesional+)", "PBX propia + Qwen", "Fijo + troncal", "Costo variable solo en minutos de troncal SIP."],
        [f"Panel {MARCA}", "Desarrollo propio (CMS)", "Fijo (servidores)", "Multi-clínica y multi-especialidad. Ver documento de especificación."],
        ["Página de la clínica", f"Dentro de {MARCA}", "Fijo", "Cada clínica con su dirección: clinicas360.com/clinica."],
        ["Redes sociales", "Nano Banana (Gemini) + programador (Metricool o API de Meta / TikTok)", "Uso + licencias", "Generación y publicación automáticas; una persona revisa el calendario mensual y los mensajes."],
        ["Video", "CapCut, generador de avatar", "Licencias + horas", "Avatar solo con autorización escrita del doctor."],
    ]
    data = [[P(c, sCellW) for c in comp[0]]] + [[P(r[0], sCellB), P(r[1], sCell), P(r[2], sCell), P(r[3], sCellS)] for r in comp[1:]]
    st += [tbl(data, [CW * 0.20, CW * 0.22, CW * 0.16, CW * 0.42]), Spacer(1, 14),
           P("Costos fijos mensuales de la plataforma (estimados)", sH2)]
    fixed_total = sum(COSTOS_FIJOS.values())
    data = [[P("Concepto", sCellW), P("USD / mes", sCellWC)]]
    data += [[P(k, sCell), P(money(v), sCellC)] for k, v in COSTOS_FIJOS.items()]
    data.append([P("<b>Total costos fijos</b>", sCellW), P(f"<b>{money(fixed_total)}</b>", sCellWC)])
    st += [tbl(data, [CW * 0.75, CW * 0.25], extra=[("BACKGROUND", (0, len(data) - 1), (-1, -1), TEAL)]),
           Spacer(1, 6), P("Reemplace estos valores por los costos reales de Desarrollo Sitios CR SRL; todas las tablas siguientes "
                           "se recalculan al ejecutar el generador.", sSmall), PageBreak()]

    # ---------- 02 Margen
    st += section_title("02 · Números", "Costo variable y margen de contribución por plan",
                        "Lo que cuesta atender a cada cliente adicional, sin contar los costos fijos de la plataforma. "
                        "Mano de obra calculada a $10/h.")
    data = [[P("Concepto (USD / cliente / mes)", sCellW)] + [P(p["nombre"], sCellWC) for p in PLANES]]
    tot = [0, 0, 0]
    for k, v in COSTOS_VAR.items():
        data.append([P(k, sCell)] + [P(money(x) if x else CROSS, sCellC) for x in v])
        tot = [a + b for a, b in zip(tot, v)]
    marg = [p - c for p, c in zip(precios, tot)]
    data.append([P("<b>Costo variable total</b>", sCellB)] + [P(f"<b>{money(x)}</b>", sCellC) for x in tot])
    data.append([P("<b>Precio de venta</b>", sCellB)] + [P(f"<b>{money(x)}</b>", sCellC) for x in precios])
    data.append([P("<b>Contribución / mes</b>", sCellW)] + [P(f"<b>{money(m)}</b>", sCellWC) for m in marg])
    data.append([P("<b>Margen de contribución</b>", sCellW)] + [P(f"<b>{m / p * 100:.0f} %</b>", sCellWC) for m, p in zip(marg, precios)])
    n = len(data)
    st += [tbl(data, [CW * 0.46, CW * 0.18, CW * 0.18, CW * 0.18], extra=[
        ("BACKGROUND", (0, n - 4), (-1, n - 3), SOFT), ("BACKGROUND", (0, n - 2), (-1, n - 1), TEAL)]),
        Spacer(1, 12), P("Lecturas clave", sH2)]
    st += bullets([
        f"El plan <b>Conecta</b> ahora incluye 2 publicaciones diarias y 1 video al mes, y aun así mantiene un margen de "
        f"contribución de {marg[0] / precios[0] * 100:.0f} %: es la puerta de entrada y conviene empujarlo con fuerza.",
        "Las redes (2, 4 y 10 publicaciones diarias) solo son rentables si se generan y publican de forma automática: "
        "use plantillas por especialidad y deje a una persona solo para aprobar el calendario y revisar.",
        "La <b>instalación</b> ($149 / $299 / $499) cubre la configuración inicial y filtra clientes poco serios: "
        "solo se regala con el plan anual.",
        f"El <b>Solo Panel</b> a $49 es una opción para clínicas que dicen \"no quiero un bot\": entran al ecosistema "
        "y luego se les activa el asistente.",
        "Precio en colones: redondee a montos atractivos según el tipo de cambio (por ejemplo, ₡49.900 para "
        "Conecta). Facture el IVA (13 %) por separado.",
    ])
    st.append(PageBreak())

    # ---------- 03 Equilibrio y proyección
    arpu = sum(m * p for m, p in zip(MIX, precios))
    cvar = sum(m * c for m, c in zip(MIX, tot))
    contrib = arpu - cvar
    be = fixed_total / contrib
    st += section_title("03 · Proyección", "Punto de equilibrio y proyección",
                        f"Mezcla supuesta de clientes: {MIX[0]*100:.0f} % Conecta, {MIX[1]*100:.0f} % Profesional, "
                        f"{MIX[2]*100:.0f} % Clínica 360. No incluye ingresos por instalación ni complementos.")
    tw = (CW - 2 * 10) / 3
    tiles = [StatTile(money(arpu), "Ingreso promedio por clínica al mes", tw),
             StatTile(money(contrib), "Contribución promedio por clínica al mes", tw),
             StatTile(f"{int(be) + 1} clínicas", f"Punto de equilibrio para cubrir {money(fixed_total)} de costos fijos", tw, color=GOLD)]
    tt = Table([tiles], colWidths=[tw + 10, tw + 10, tw])
    tt.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    st += [tt, Spacer(1, 14)]
    data = [[P(h, sCellWC) for h in ["Clínicas activas", "Ingreso mensual", "Costo variable", "Costo fijo*",
                                      "Utilidad / mes", "Utilidad / año"]]]
    for nc in (10, 25, 50, 100, 200):
        fx = fixed_total * (1 + (nc // 50) * 0.5)  # la infraestructura crece por escalones
        mrr, cv = arpu * nc, cvar * nc
        u = mrr - cv - fx
        data.append([P(f"<b>{nc}</b>", sCellC), P(money(mrr), sCellC), P(money(cv), sCellC), P(money(fx), sCellC),
                     P(f"<b>{money(u)}</b>", sCellC), P(money(u * 12), sCellC)])
    st += [tbl(data, [CW / 6] * 6), Spacer(1, 4),
           P("* Supone que los costos fijos crecen un 50 % por cada 50 clínicas (más GPU, servidores y números de respaldo). "
             "A partir de unas 20 clínicas conviene contratar a una persona de soporte e instalación, y a partir de 40, "
             "a un community manager.", sTiny), Spacer(1, 12), P("Metas de referencia", sH2)]
    data = [[P(h, sCellW) for h in ["Indicador", "Meta", "Por qué importa"]],
            [P("Clínicas nuevas por mes", sCell), P("5-8", sCellC), P("El plan Conecta se vende en una sola demo.", sCell)],
            [P("Cancelación mensual (churn)", sCell), P("< 3 %", sCellC), P("Cuando la agenda vive en el Panel, cambiar de sistema es difícil.", sCell)],
            [P("Tasa de cierre después de la demo", sCell), P("30-40 %", sCellC), P("Demo con la información real de la clínica.", sCell)],
            [P("Tiempo de instalación", sCell), P("< 10 días", sCellC), P("Plantilla de especialidad lista para clonar.", sCell)],
            [P("Clínicas que suben de plan", sCell), P("25 % al año", sCellC), P("Conecta → Profesional al ver los reportes.", sCell)]]
    st += [tbl(data, [CW * 0.33, CW * 0.17, CW * 0.50]), PageBreak()]

    # ---------- 04 Multi-especialidad
    st += section_title("04 · Expansión", "Una plataforma, muchas especialidades",
                        "El Panel y el asistente son los mismos; cada especialidad cambia la configuración: "
                        "terminología, recursos de agenda, campos del expediente, plantillas de mensajes y módulos activos.")
    vert = [
        ["Especialidad", "Módulos o ajustes específicos", "Orden"],
        ["Odontología", "Odontograma, planes de tratamiento por pieza, controles de ortodoncia, agenda por sillón.", "1 (ahora)"],
        ["Estética / medicina estética", "Paquetes de sesiones, fotos antes/después con consentimiento, agenda por cabina.", "2"],
        ["Fisioterapia", "Planes de N sesiones, ejercicios enviados por WhatsApp, control de asistencia.", "2"],
        ["Psicología", "Sesiones recurrentes, enlace de videollamada, máxima confidencialidad de notas.", "3"],
        ["Veterinaria", "Ficha dueño + mascota, recordatorios de vacunas y desparasitación.", "3"],
        ["Consultorios médicos", "Expediente, recetas en PDF, incapacidades, resultados de laboratorio.", "4"],
        ["Ópticas / laboratorios", "Citas de examen, avisos de \"sus lentes o resultados están listos\".", "4"],
    ]
    data = [[P(c, sCellW) for c in vert[0]]] + [[P(r[0], sCellB), P(r[1], sCell), P(r[2], sCellC)] for r in vert[1:]]
    st += [tbl(data, [CW * 0.25, CW * 0.60, CW * 0.15]), Spacer(1, 10),
           note_box("<b>Regla de diseño:</b> nada específico de odontología se programa \"en duro\". El odontograma es un "
                    "<i>módulo</i> que se activa para la especialidad dental. Así, abrir una especialidad nueva es "
                    "configurar y crear plantillas, no reprogramar el sistema."),
           Spacer(1, 14), P("05 · Estrategia comercial", sH2), P("Cliente ideal para arrancar", sH3)]
    st += bullets([
        "Clínicas dentales privadas de 1 a 6 sillones, con una recepcionista sobrecargada o sin recepcionista.",
        "Clínicas que hoy agendan en cuaderno, Excel o solo por WhatsApp personal del doctor.",
        "Clínicas que pagan anuncios pero responden tarde en WhatsApp.",
        "Clínicas en zonas de turismo dental para el plan Clínica 360 bilingüe.",
    ])
    st += [P("Canales de prospección", sH3)]
    st += bullets([
        "<b>Prueba de respuesta:</b> escribir al WhatsApp de la clínica un domingo en la noche y medir cuánto tarda en responder.",
        "<b>Google Maps:</b> clínicas con pocas reseñas o calificación menor a 4,5.",
        f"<b>Clientes actuales de {EMPRESA}:</b> ofrecer Clínicas360 a quienes ya confían en la empresa.",
        "<b>Alianzas:</b> laboratorios dentales, distribuidores de insumos y contadores de clínicas (comisión del 10-15 % el primer año).",
        "<b>Directorio Clínicas360:</b> a futuro, las páginas de las clínicas forman un directorio que atrae pacientes y se vuelve argumento de venta.",
    ])
    st.append(PageBreak())

    st += [P("Guion de primer contacto (WhatsApp o llamada)", sH3)]
    st.append(note_box(
        "<i>\"Hola Dr./Dra. ____, le saluda ____ de Clínicas360. Ayudamos a clínicas dentales a no perder pacientes por "
        "mensajes sin responder. El domingo le escribí a su WhatsApp a las 8 p.m. y la respuesta llegó el lunes al "
        "mediodía; en ese lapso muchos pacientes ya agendaron en otro lado. Preparé una demo de 20 minutos con un "
        "asistente que ya conoce los servicios de su clínica y agenda solo. El plan arranca en $99 al mes. "
        "¿Le queda mejor el martes o el jueves?\"</i>"))
    st += [Spacer(1, 6), P("Estructura de la demo (20 min)", sH3)]
    st += bullets([
        "<b>Min 0-5:</b> preguntas de dolor: ¿quién contesta WhatsApp fuera de horario?, ¿cuántas citas se pierden por semana?, ¿dónde llevan la agenda?",
        "<b>Min 5-12:</b> el doctor escribe al asistente desde su propio celular, agenda una cita y la ve aparecer en el Panel. Ese es el momento clave.",
        "<b>Min 12-17:</b> cálculo de retorno con los números de la clínica.",
        "<b>Min 17-20:</b> plan Conecta + promoción de lanzamiento con fecha límite real.",
    ])

    # ---------- 06 Objeciones
    st += [Spacer(1, 8), P("06 · Respuestas a objeciones", sH2)]
    obj = [
        ("\"Ya tengo un sistema de citas.\"", "El valor está en que el asistente agenda solo en tiempo real. Migramos pacientes y citas por $99 o gratis en plan anual."),
        ("\"Mis pacientes prefieren hablar con una persona.\"", "El asistente no reemplaza a la recepción: atiende lo repetitivo y fuera de horario, y la recepción toma la conversación cuando quiera."),
        ("\"¿Y si el bot dice algo incorrecto?\"", "Solo usa la información que la clínica aprobó, no diagnostica ni receta, y la clínica ve todas las conversaciones."),
        ("\"Es caro.\"", "$99 equivale a menos de dos limpiezas al mes. Hay 50 % de descuento el primer mes y garantía de 30 días."),
        ("\"Déjeme pensarlo.\"", "Ofrecer piloto de 30 días con garantía y agendar ya la reunión de configuración."),
    ]
    data = [[P("Objeción", sCellW), P("Respuesta sugerida", sCellW)]] + [[P(f"<b>{a}</b>", sCell), P(b, sCell)] for a, b in obj]
    st += [tbl(data, [CW * 0.30, CW * 0.70]), PageBreak()]

    # ---------- 07 Riesgos
    st += section_title("07 · Riesgos", "Riesgos y cómo mitigarlos")
    risks = [
        ("Bloqueo de números de WhatsApp",
         "Si el gateway propio no usa la API oficial de WhatsApp Business, Meta puede restringir o bloquear números, "
         "sobre todo con envíos masivos (recordatorios y campañas).",
         "Enviar solo a pacientes que dieron su consentimiento; limitar velocidad y volumen; no hacer campañas "
         "masivas desde el número principal; tener número de respaldo; ofrecer la API oficial (Cloud API) como "
         "opción para clínicas grandes o campañas de marketing."),
        ("Datos sensibles de salud",
         "El Panel guarda información de salud: una fuga dañaría a las clínicas y a la marca.",
         "Cifrado en tránsito y en reposo, aislamiento por clínica, doble factor de autenticación, bitácora de accesos, "
         "respaldos diarios probados, contrato de encargado de tratamiento con cada clínica (Ley 8968) y "
         "asesoría legal sobre inscripción ante la PRODHAB."),
        ("Respuestas incorrectas de la IA",
         "El asistente podría inventar precios o dar consejos médicos.",
         "Respuestas limitadas a la base de conocimiento de cada clínica, prohibición explícita de diagnosticar, "
         "pase a humano ante dudas o urgencias y revisión semanal de conversaciones."),
        ("Capacidad de la GPU",
         "Picos de conversaciones y llamadas simultáneas pueden saturar el servidor de Qwen.",
         "Monitoreo de latencia, colas, modelo más liviano para tareas simples y un respaldo con API externa "
         "para emergencias."),
        ("Dependencia de pocas personas",
         "Instalación y soporte concentrados en el equipo fundador.",
         "Documentar la plantilla dental, guías de instalación y respuestas de soporte desde la clínica número 1."),
    ]
    for a, b, c in risks:
        t = Table([[P(f"<b>{a}</b>", S("rk", fontSize=11.5, leading=14, textColor=RED))],
                   [P(f"<b>Riesgo:</b> {b}", sCell)], [P(f"<b>Mitigación:</b> {c}", sCell)]], colWidths=[CW])
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LINEBEFORE", (0, 0), (0, -1), 3, RED),
                               ("BACKGROUND", (0, 2), (-1, 2), SOFT), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                               ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        st += [KeepTogether([t, Spacer(1, 8)])]
    st.append(PageBreak())

    # ---------- 08 Roadmap
    st += section_title("08 · Ejecución", "Hoja de ruta de 90 días")
    road = [
        ("Días 1-30", "Construir el MVP", [
            "Programar el MVP del Panel: agenda, pacientes, servicios, bandeja de WhatsApp y recordatorios.",
            "Conectar el asistente Qwen al Panel mediante las herramientas de agenda (ver especificación).",
            "Crear la clínica demo y la página pública de ejemplo en Clínicas360.",
            "Contrato de servicio, acuerdo de tratamiento de datos y consentimiento de imagen."]),
        ("Días 31-60", "Validar con pilotos", [
            "Instalar 3-5 clínicas piloto con 50 % de descuento por 3 meses a cambio de testimonio y referidos.",
            "Medir: tiempo de respuesta, citas agendadas por el asistente y ausencias antes y después.",
            "Corregir errores y sumar el odontograma y los presupuestos (fase 2)."]),
        ("Días 61-90", "Vender", [
            "Publicar casos de éxito con métricas reales.",
            "Prospección activa: 30 contactos por semana; meta de 15-20 clínicas activas.",
            "Activar alianzas con laboratorios y distribuidores.",
            "Preparar la plantilla de la segunda especialidad (estética o fisioterapia)."]),
    ]
    for when, what, items in road:
        head = Table([[P(when.upper(), sCellW), P(f"<b>{what}</b>", S("rw", fontSize=12, leading=15, textColor=colors.white))]],
                     colWidths=[CW * 0.22, CW * 0.78])
        head.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), TEAL), ("BACKGROUND", (1, 0), (1, 0), NAVY),
                                  ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                                  ("LEFTPADDING", (0, 0), (-1, -1), 9)]))
        st.append(KeepTogether([head, Spacer(1, 4)] + bullets(items, mark="check") + [Spacer(1, 10)]))
    st += [P("Ideas para después", sH2)]
    st += bullets([
        "<b>Cobros por WhatsApp:</b> recordatorio de saldo pendiente con enlace de pago o datos de SINPE Móvil.",
        "<b>Facturación electrónica</b> integrada al Panel con la API de facturación propia.",
        "<b>Membresías de prevención:</b> cobro mensual automático para pacientes sin seguro.",
        "<b>Directorio público Clínicas360:</b> pacientes buscan especialista y agendan directo.",
        "<b>App o PWA</b> del Panel para que el doctor vea su agenda en el celular.",
    ])
    doc.build(st)
    return path


# =================================================================
#           3) ESPECIFICACIÓN FUNCIONAL DEL CMS (MVP DENTAL)
# =================================================================
def build_spec():
    path = os.path.join(OUT_DIR, "Clinicas360_Especificacion_CMS_MVP.pdf")
    cover = internal_cover("Especificación del Panel", "CMS multi-clínica · MVP especialidad dental",
                           ["Alcance y principios", "Arquitectura", "Roles y permisos", "Módulos por fase",
                            "Modelo de datos", "Herramientas del asistente IA (API)", "Flujos principales",
                            "Reglas de agenda", "Seguridad y privacidad", "Plan de entregas"],
                           "Documento de trabajo para el equipo de desarrollo. Adaptar al stack actual de Desarrollo Sitios CR SRL.")
    doc = make_doc(path, f"{MARCA} - Especificación del CMS (MVP dental)", cover, "Especificación del Panel · MVP")
    st = [NextPageTemplate("body"), PageBreak()]

    # ---------- 1 Alcance
    st += section_title("1 · Alcance", "Objetivo del MVP",
                        "Que una clínica dental pueda operar su agenda completa desde el Panel y que sus pacientes "
                        "agenden, confirmen, reprogramen y cancelen citas por WhatsApp con el asistente IA, sin "
                        "intervención humana, con todo reflejado en tiempo real.")
    st += [P("Principios de diseño", sH3)]
    st += bullets([
        "<b>Multi-clínica (multi-tenant):</b> una sola instalación, cada clínica aislada por <font name='Mono' size='9'>clinic_id</font>.",
        "<b>Multi-especialidad por configuración:</b> terminología, recursos, campos y módulos se definen por especialidad; nada dental \"en duro\".",
        "<b>WhatsApp primero:</b> toda acción de agenda debe poder hacerse por conversación y por el Panel con las mismas reglas.",
        "<b>Una sola fuente de verdad:</b> el Panel es dueño de la agenda; el asistente nunca agenda \"por su cuenta\", siempre vía API.",
        "<b>Mínimo privilegio para la IA:</b> el asistente solo ve lo necesario para agendar (no ve notas clínicas ni adjuntos).",
        "<b>Móvil primero:</b> la recepción y el doctor deben poder usar el Panel desde el celular.",
    ])
    st += [Spacer(1, 6), P("Fuera del alcance del MVP", sH3)]
    st += bullets(["Facturación electrónica, caja y cobros (fase 2).", "Odontograma completo y presupuestos (fase 2).",
                   "Integración de llamadas de la PBX en la ficha (fase 3).", "Otras especialidades (fase 3)."])

    # ---------- 2 Arquitectura
    st += [PageBreak(), P("2 · Arquitectura", sH2), Spacer(1, 4),
           FlowRow([("Paciente", "WhatsApp / llamada / web"), ("Gateway WA / PBX", "Infraestructura propia"),
                    ("Orquestador IA", "Qwen + herramientas"), ("API del Panel", "Reglas de negocio"),
                    ("Base de datos", "PostgreSQL por clínica")], CW, h=58, gap=18), Spacer(1, 8)]
    arch = [
        ["Pieza", "Responsabilidad"],
        ["Gateway WhatsApp", "Recibe mensajes y los envía al orquestador vía webhook; envía mensajes salientes que pide el Panel."],
        ["Orquestador IA", "Mantiene el contexto de la conversación, llama a Qwen con el prompt de la clínica y ejecuta las herramientas (sección 6)."],
        ["API del Panel", "Única puerta a los datos: valida reglas de agenda, permisos y registra auditoría. La usan el frontend y el orquestador."],
        ["Cola de trabajos", "Envíos programados: recordatorios, seguimientos, encuestas y reactivación (con reintentos)."],
        ["Frontend del Panel", "Aplicación web responsiva para recepción, doctores y administración."],
        ["Página pública", "clinicas360.com/{clinica}: información, agenda en línea y botón a WhatsApp."],
    ]
    data = [[P(c, sCellW) for c in arch[0]]] + [[P(r[0], sCellB), P(r[1], sCell)] for r in arch[1:]]
    st += [tbl(data, [CW * 0.24, CW * 0.76], pad=4), Spacer(1, 4),
           P("Stack sugerido si no hay uno definido: backend Node.js (NestJS) o Laravel, PostgreSQL, Redis + cola de "
             "trabajos, frontend React/Next.js o Vue, almacenamiento de archivos compatible con S3 (por ejemplo, MinIO).", sSmall),
           Spacer(1, 14)]

    # ---------- 3 Roles
    st += [P("3 · Roles y permisos", sH2)]
    roles = ["Superadmin", "Admin clínica", "Recepción", "Profesional", "Asistente IA"]
    perms = [
        ("Crear / suspender clínicas", "S", "", "", "", ""),
        ("Configurar clínica, servicios, horarios y usuarios", "S", "S", "", "", ""),
        ("Ver agenda de todos los profesionales", "S", "S", "S", "L", ""),
        ("Crear / mover / cancelar citas", "S", "S", "S", "P", "API"),
        ("Consultar disponibilidad", "S", "S", "S", "S", "API"),
        ("Ver y editar ficha de contacto del paciente", "S", "S", "S", "S", "API*"),
        ("Ver y escribir notas clínicas y adjuntos", "", "L", "", "S", ""),
        ("Responder conversaciones de WhatsApp", "", "S", "S", "L", "S"),
        ("Configurar el asistente IA y automatizaciones", "S", "S", "", "", ""),
        ("Ver reportes", "S", "S", "L", "P", ""),
        ("Ver bitácora de auditoría", "S", "S", "", "", ""),
    ]
    sym = {"S": CHECK, "": CROSS, "L": "Lectura", "P": "Propias", "API": "Vía API", "API*": "Solo contacto"}
    data = [[P("Permiso", sCellW)] + [P(r, sCellWC) for r in roles]]
    for row in perms:
        data.append([P(row[0], sCell)] + [P(sym[v], sCellC) for v in row[1:]])
    st += [tbl(data, [CW * 0.38] + [CW * 0.124] * 5, pad=4), Spacer(1, 4),
           P("\"Propias\" = solo sus citas y pacientes. El rol Asistente IA es una cuenta de servicio con token propio "
             "por clínica; nunca usa credenciales de un usuario humano.", sTiny), PageBreak()]

    # ---------- 4 Módulos
    st += section_title("4 · Módulos", "Módulos por fase",
                        "Fase 1 = MVP para el piloto. Fase 2 = completa la gestión de la clínica dental. "
                        "Fase 3 = voz integrada y otras especialidades.")
    mods = [
        ["Módulo", "Funcionalidad", "Fase"],
        ["Configuración", "Clínica, sedes, horario semanal, feriados de Costa Rica, profesionales, recursos (sillones), usuarios.", "1"],
        ["Servicios", "Nombre, duración, precio de referencia, profesionales que lo atienden, indicaciones previas y posteriores.", "1"],
        ["Agenda", "Vista día/semana por profesional y por recurso; arrastrar para mover; bloqueos; estados de cita.", "1"],
        ["Pacientes", "Ficha de contacto, consentimiento de WhatsApp, etiquetas, historial de citas y conversaciones.", "1"],
        ["Bandeja WhatsApp", "Conversaciones en vivo, tomar control (pausa al bot), notas internas, respuestas rápidas.", "1"],
        ["Asistente IA", "Base de conocimiento, tono, reglas de urgencia, horario de atención del bot, pruebas en vivo.", "1"],
        ["Automatizaciones", "Recordatorios 48 h y 3 h, confirmación, indicaciones post-cita, lista de espera.", "1"],
        ["Página pública", "Perfil de la clínica y agenda en línea con las mismas reglas que el bot.", "1"],
        ["Tablero", "Citas del día, confirmadas, agendadas por IA, ausencias, pacientes nuevos.", "1"],
        ["Expediente básico", "Notas de evolución, alergias, adjuntos (radiografías, fotos).", "1"],
        ["Odontograma", "Estado por pieza y cara, hallazgos y tratamientos planificados (módulo de especialidad dental).", "2"],
        ["Presupuestos", "Plan de tratamiento con ítems y montos, aceptación, seguimiento automático 2/7/21 días.", "2"],
        ["Caja y facturación", "Pagos, saldos, abonos y comprobantes electrónicos con la API de facturación propia.", "2"],
        ["Reseñas y reactivación", "Encuesta post-cita, enlace a Google, campañas a pacientes inactivos.", "2"],
        ["Voz (PBX)", "Registro de llamadas, resumen y grabación en la ficha; agenda por voz con las mismas herramientas.", "3"],
        ["Especialidades", "Editor de plantillas de especialidad: terminología, campos, módulos y mensajes.", "3"],
    ]
    data = [[P(c, sCellW) for c in mods[0]]] + [[P(r[0], sCellB), P(r[1], sCellS), P(r[2], sCellC)] for r in mods[1:]]
    fase_bg = [("BACKGROUND", (2, i), (2, i), {"1": SOFT, "2": colors.HexColor("#FFF1E3"), "3": colors.HexColor("#EEEDFB")}[mods[i][2]])
               for i in range(1, len(mods))]
    st += [tbl(data, [CW * 0.20, CW * 0.70, CW * 0.10], pad=3.5, extra=fase_bg), PageBreak()]

    # ---------- 5 Modelo de datos
    st += section_title("5 · Datos", "Modelo de datos (entidades principales)",
                        "Todas las tablas de negocio llevan clinic_id, created_at, updated_at y borrado lógico. "
                        "Nombres en inglés para el código; etiquetas en español en la interfaz.")
    ents = [
        ["Entidad", "Campos clave", "Notas"],
        ["clinics", "id, name, slug, specialty, timezone, settings(json), plan, status", "slug = dirección pública. timezone = America/Costa_Rica."],
        ["locations", "id, clinic_id, name, address, maps_url, phone", "Sedes."],
        ["users / roles", "id, clinic_id, name, email, phone, role, 2fa_enabled", "Un usuario puede ser profesional."],
        ["providers", "id, clinic_id, user_id, display_name, specialty, color", "Profesionales que atienden."],
        ["resources", "id, clinic_id, location_id, type, name", "Sillón, cabina, consultorio (según especialidad)."],
        ["services", "id, clinic_id, name, duration_min, buffer_min, price_ref, pre_instructions, post_instructions, bookable_by_bot", "bookable_by_bot permite ocultar servicios al asistente."],
        ["provider_services", "provider_id, service_id", "Quién atiende qué."],
        ["availability_rules", "id, provider_id, weekday, start, end, location_id", "Horario semanal."],
        ["time_off / blocks", "id, provider_id | resource_id, starts_at, ends_at, reason", "Vacaciones, almuerzo, bloqueos."],
        ["patients", "id, clinic_id, full_name, id_number, phone_e164, email, birthdate, wa_consent_at, tags[]", "phone_e164 único por clínica."],
        ["appointments", "id, clinic_id, patient_id, provider_id, resource_id, service_id, starts_at, ends_at, status, source, notes", "source: bot | panel | web | voz. Ver reglas en sección 8."],
        ["appointment_events", "id, appointment_id, from_status, to_status, actor_type, actor_id, at", "Historial de estados."],
        ["slot_holds", "id, provider_id, resource_id, starts_at, ends_at, conversation_id, expires_at", "Reserva temporal (5 min) mientras el paciente confirma."],
        ["waitlist", "id, patient_id, service_id, provider_id?, preferred_ranges(json)", "Lista de espera."],
        ["conversations / messages", "id, clinic_id, patient_id, channel, bot_paused_until, last_message_at / id, direction, body, media_url, sent_by", "bot_paused_until cuando un humano toma control."],
        ["message_templates", "id, clinic_id, key, body, variables[]", "Recordatorios y seguimientos editables."],
        ["scheduled_jobs", "id, clinic_id, type, payload(json), run_at, status, attempts", "Envíos programados."],
        ["clinical_notes / attachments", "id, patient_id, provider_id, body, created_at / id, patient_id, file_key, mime", "Sin acceso para el asistente IA."],
        ["specialty_configs", "specialty, labels(json), modules[], custom_fields(json), default_templates(json)", "Base de la multi-especialidad."],
        ["audit_log", "id, clinic_id, actor_type, actor_id, action, entity, entity_id, diff(json), ip, at", "Obligatorio para datos de salud."],
    ]
    data = [[P(c, sCellW) for c in ents[0]]] + [[P(f"<font name='Mono' size='8'>{r[0]}</font>", sCellS),
                                                 P(f"<font name='Mono' size='7.3'>{r[1]}</font>", sCellS), P(r[2], sCellS)] for r in ents[1:]]
    st += [tbl(data, [CW * 0.20, CW * 0.50, CW * 0.30], pad=3), PageBreak()]

    # ---------- 6 Herramientas IA
    st += section_title("6 · Integración IA", "Herramientas del asistente (function calling)",
                        "Qwen no accede a la base de datos: llama a estas herramientas, que el orquestador traduce a "
                        "la API del Panel con el token de la clínica. Las mismas herramientas sirven para WhatsApp y voz.")
    tools = [
        ["Herramienta", "Entrada", "Salida / efecto"],
        ["get_clinic_info", "topic (horario, ubicación, pagos, seguros, servicio)", "Texto aprobado por la clínica."],
        ["list_services", "query?", "Servicios agendables por el bot con duración y precio de referencia."],
        ["find_patient", "phone (del remitente)", "Paciente existente o null. Nunca busca por otros teléfonos."],
        ["register_patient", "full_name, id_number?, birthdate?, reason?", "Crea paciente + registra consentimiento."],
        ["check_availability", "service_id, provider_id?, date_from, date_to, part_of_day?", "Hasta 5 espacios disponibles."],
        ["hold_slot", "slot_id", "Reserva el espacio por 5 min para la conversación."],
        ["book_appointment", "hold_id, patient_id, notes?", "Cita confirmada + programa recordatorios."],
        ["list_my_appointments", "phone", "Citas futuras del remitente."],
        ["reschedule_appointment", "appointment_id, new_hold_id", "Mueve la cita; libera el espacio anterior y avisa a lista de espera."],
        ["cancel_appointment", "appointment_id, reason?", "Cancela y dispara lista de espera."],
        ["join_waitlist", "service_id, preferred_ranges", "Agrega a lista de espera."],
        ["escalate_to_human", "reason, urgency (normal | urgente)", "Pausa el bot, alerta en el Panel; si es urgente, notifica al profesional de turno."],
    ]
    data = [[P(c, sCellW) for c in tools[0]]] + [[P(f"<font name='Mono' size='8'>{r[0]}</font>", sCellS), P(r[1], sCellS), P(r[2], sCellS)] for r in tools[1:]]
    st += [tbl(data, [CW * 0.27, CW * 0.36, CW * 0.37], pad=2), Spacer(1, 4),
           P("Reglas para el prompt del asistente", sH3)]
    st += bullets([
        "Nunca inventar precios, horarios ni disponibilidad: siempre usar una herramienta.",
        "No diagnosticar, recetar ni interpretar síntomas; ante dolor intenso, sangrado, inflamación o golpe: escalate_to_human urgente.",
        "Confirmar con el paciente día, hora, profesional y servicio antes de book_appointment.",
        "Identificarse como asistente virtual de la clínica y ofrecer hablar con una persona.",
        "Solo operar sobre citas del número que escribe (no dar información de terceros).",
    ])
    st += [P("Endpoints REST principales", sH3)]
    eps = [
        ("GET", "/api/v1/availability", "Espacios libres (service, provider, rango)."),
        ("POST", "/api/v1/holds", "Reserva temporal de espacio."),
        ("POST", "/api/v1/appointments", "Crear cita (desde hold)."),
        ("PATCH", "/api/v1/appointments/{id}", "Mover, cambiar estado, cancelar."),
        ("GET/POST", "/api/v1/patients", "Buscar por teléfono / crear."),
        ("POST", "/webhooks/whatsapp/inbound", "Mensajes entrantes del gateway (firmados con HMAC)."),
        ("POST", "/api/v1/messages", "Envío saliente vía gateway (desde Panel o automatizaciones)."),
        ("POST", "/api/v1/conversations/{id}/takeover", "Humano toma control; pausa el bot."),
    ]
    data = [[P(f"<font name='Mono' size='8'>{m}</font>", sCellS), P(f"<font name='Mono' size='8'>{u}</font>", sCellS), P(d, sCellS)] for m, u, d in eps]
    st += [tbl(data, [CW * 0.12, CW * 0.43, CW * 0.45], header=False, pad=3), PageBreak()]

    # ---------- 7 Flujos
    st += section_title("7 · Flujos", "Flujos principales")
    flows = [
        ("Agendar por WhatsApp", [("Mensaje", "Paciente escribe"), ("find_patient", "¿Existe?"),
                                  ("check_availability", "Ofrece 3-5 espacios"), ("hold_slot", "Reserva 5 min"),
                                  ("Cita creada", "book_appointment + recordatorios")]),
        ("Recordatorio y confirmación", [("Cola", "48 h antes"), ("Mensaje", "Confirmar / Reprogramar"),
                                         ("Respuesta", "Actualiza estado"), ("Cola", "3 h antes"),
                                         ("Sin respuesta", "Alerta a recepción")]),
        ("Cancelación y lista de espera", [("cancel", "Paciente cancela"), ("Espacio libre", "Se libera"),
                                           ("Lista de espera", "Busca candidatos"), ("Oferta", "Primero que acepta"),
                                           ("Cita", "Se agenda")]),
        ("Urgencia", [("Mensaje", "\"Mucho dolor\""), ("Clasificación", "Palabras clave + IA"),
                      ("escalate", "urgente"), ("Alerta", "Panel + WhatsApp del profesional"), ("Bot", "Indica que le contactarán")]),
    ]
    for title, nodes in flows:
        st.append(KeepTogether([P(title, sH3), FlowRow(nodes, CW, h=50, gap=16), Spacer(1, 10)]))
    st += [Spacer(1, 4), P("Estados de una cita", sH3),
           note_box("<font name='Mono' size='9'>solicitada → confirmada → llegó → en_atención → completada</font><br/>"
                    "<font name='Mono' size='9'>cualquiera → cancelada (paciente | clínica) · confirmada → no_asistió</font><br/>"
                    "Cada cambio se guarda en appointment_events con el actor (paciente vía bot, usuario del Panel, sistema).")]

    # ---------- 8 Reglas de agenda
    st += [Spacer(1, 12), P("8 · Reglas de agenda", sH2)]
    st += bullets([
        "<b>Sin doble reserva:</b> restricción de exclusión en PostgreSQL sobre (provider_id, rango de tiempo) y "
        "(resource_id, rango de tiempo) para citas activas y holds vigentes. La base de datos es la última defensa.",
        "<b>Disponibilidad</b> = horario del profesional − bloqueos − citas − holds, con la duración y el margen (buffer) del servicio, "
        "en pasos de 15 min.",
        "<b>Zona horaria:</b> guardar en UTC, mostrar y razonar en America/Costa_Rica. El bot siempre dice día de la semana y fecha.",
        "<b>Anticipación:</b> configurable por clínica (por ejemplo, mínimo 2 h y máximo 60 días).",
        "<b>Holds</b> de 5 min que expiran solos; un hold por conversación.",
        "<b>Idempotencia:</b> book_appointment con clave idempotente para evitar duplicados si el mensaje se reintenta.",
    ])
    st.append(PageBreak())

    # ---------- 9 Seguridad
    st += section_title("9 · Seguridad", "Seguridad y privacidad")
    st += bullets([
        "TLS en todo el tráfico; cifrado en reposo de la base de datos y de los archivos adjuntos.",
        "Aislamiento por clínica: filtro obligatorio por clinic_id en la capa de datos (Row-Level Security en PostgreSQL recomendado).",
        "Doble factor de autenticación para administradores y profesionales; sesiones con expiración.",
        "Bitácora de auditoría para lecturas y cambios de datos clínicos.",
        "Respaldos diarios cifrados, retención de 30 días y prueba de restauración mensual.",
        "Webhooks del gateway firmados (HMAC) y con lista de IP permitidas.",
        "Consentimiento: registrar cuándo y cómo el paciente aceptó recibir mensajes; opción de darse de baja en cada mensaje de campaña.",
        "Exportación completa de datos de una clínica (pacientes, citas, notas) en formato abierto si cancela.",
        "El asistente IA no recibe notas clínicas, adjuntos ni datos de otros pacientes; los registros de conversaciones se guardan solo en servidores propios.",
        "Acuerdo de encargado de tratamiento con cada clínica (Ley N.° 8968); verificar con asesoría legal la normativa de expediente clínico.",
    ])

    # ---------- 10 Entregas
    st += [Spacer(1, 10), P("10 · Plan de entregas", sH2)]
    plan = [
        ["Entrega", "Contenido", "Duración est."],
        ["Fase 1A", "Configuración, servicios, profesionales, agenda (Panel) y pacientes.", "2-3 semanas"],
        ["Fase 1B", "API de herramientas + orquestador Qwen + bandeja WhatsApp + toma de control.", "2 semanas"],
        ["Fase 1C", "Automatizaciones (recordatorios, confirmación, lista de espera), tablero y página pública.", "2 semanas"],
        ["Piloto", "3-5 clínicas reales, corrección de errores, métricas.", "3-4 semanas"],
        ["Fase 2", "Odontograma, presupuestos, caja, facturación electrónica, reseñas, reactivación.", "4-6 semanas"],
        ["Fase 3", "Voz integrada en la ficha, editor de especialidades, segunda especialidad.", "4-6 semanas"],
    ]
    data = [[P(c, sCellW) for c in plan[0]]] + [[P(r[0], sCellB), P(r[1], sCell), P(r[2], sCellC)] for r in plan[1:]]
    st += [tbl(data, [CW * 0.15, CW * 0.65, CW * 0.20]), Spacer(1, 10), P("Criterios de aceptación del MVP", sH3)]
    st += bullets([
        "Un paciente puede agendar, reprogramar y cancelar por WhatsApp de principio a fin sin intervención humana.",
        "Ninguna doble reserva en pruebas de concurrencia (100 reservas simultáneas al mismo espacio = 1 éxito).",
        "La cita aparece en el Panel en menos de 2 segundos.",
        "Recordatorios enviados a la hora correcta (zona horaria de Costa Rica) con confirmación reflejada en el Panel.",
        "La recepción puede tomar una conversación y el bot no responde mientras está en pausa.",
        "Respuesta del asistente en menos de 5 segundos en el 95 % de los mensajes.",
    ], mark="check")
    doc.build(st)
    return path


if __name__ == "__main__":
    for f in (build_catalog, build_internal, build_spec):
        print(f())
