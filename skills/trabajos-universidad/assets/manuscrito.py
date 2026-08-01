#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
manuscrito.py — compone texto en la letra manuscrita de Erik sobre papel de
cuaderno y lo exporta como PDF vectorial.

Uso tipico:

    from manuscrito import Cuaderno
    doc = Cuaderno("taller.pdf", papel="cuadriculada",
                   encabezado=["Erik Franco", "Calculo diferencial", "01/08/2026"])
    doc.escribir(TEXTO)          # mini-markup, ver abajo
    doc.guardar()

Mini-markup (una instruccion por linea):

    # Titulo                 -> titulo subrayado
    ## Subtitulo             -> subtitulo (sin subrayar)
    texto normal             -> parrafo con wrap automatico
    > texto                  -> centrado
    [img] ruta.png | 380     -> imagen centrada, ancho en puntos
    [hr]                     -> linea horizontal
    [pag]                    -> salto de pagina
    (linea vacia)            -> espacio de un renglon

Inline dentro de cualquier linea:

    \\f{numerador}{denominador}   fraccion real, centrada, con raya medida
    \\lim{x→2}                    lim con el subindice debajo
    \\raiz{x+1}                   radical con vinculo
    \\caja{texto}                 recuadro (para resaltar el resultado)
    x^{2}   a_{n}                super / subindice

El script AVISA por stderr si el texto usa glifos que la fuente no tiene.
"""

import hashlib
import math
import os
import re
import sys

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas

FUENTE = "ErikManuscrita"

# ---------------------------------------------------------------- parametros

FS          = 13.5      # tamano base
GRID        = 14.173    # 5 mm
RENGLON_CUA = 28.35     # 2 cuadros
RENGLON_RAY = 24.0
MARGEN_I    = 64
MARGEN_D    = 52
MARGEN_S    = 62
MARGEN_B    = 58

TINTA       = (0.10, 0.12, 0.35)   # azul-negro de esfero
LINEA_GRID  = (0.74, 0.80, 0.87)
LINEA_RAY   = (0.66, 0.74, 0.84)
MARGEN_ROJO = (0.90, 0.62, 0.65)
PAPEL       = (0.995, 0.992, 0.972)

SUP_ESCALA  = 0.62      # super / subindices
SUP_SUBIDA  = 0.42
SUB_BAJADA  = 0.20
EJE         = 0.30      # altura de la raya de fraccion sobre la linea base
FRAC_AIRE   = 0.25      # aire num/den respecto a la raya (fraccion de FS)

# reemplazos para glifos que la fuente no trae
SUSTITUTOS = {
    "É": "E", "Ñ": "N", "Ü": "U", "&": "y", "#": "No.", "@": "a",
    "\u00a0": " ", "\u2009": " ", "\u200b": "",
}
SINTETICOS = {"∫", "∑", "∩", "∂"}


# ------------------------------------------------------------------ utilidad

def _rnd(*clave):
    """Ruido determinista en [-1, 1] a partir de una clave."""
    h = hashlib.md5("|".join(str(c) for c in clave).encode()).digest()
    return (int.from_bytes(h[:4], "big") / 0xFFFFFFFF) * 2 - 1


def registrar_fuente(ruta_ttf):
    if FUENTE not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(FUENTE, ruta_ttf))
    from fontTools.ttLib import TTFont as FT
    return set(FT(ruta_ttf).getBestCmap().keys())


# --------------------------------------------------------------- modelo caja
# Cada caja conoce: ancho, ascenso y descenso respecto a SU linea base.

class Caja:
    ancho = 0.0
    asc = 0.0
    desc = 0.0

    def dibujar(self, c, x, y):
        raise NotImplementedError


class Texto(Caja):
    def __init__(self, txt, fs=FS, grueso=False):
        self.txt = txt
        self.fs = fs
        self.grueso = grueso
        self.ancho = pdfmetrics.stringWidth(txt, FUENTE, fs)
        self.asc = 0.80 * fs
        self.desc = 0.24 * fs

    def dibujar(self, c, x, y):
        cur = x
        for i, ch in enumerate(self.txt):
            w = pdfmetrics.stringWidth(ch, FUENTE, self.fs)
            if ch == " ":
                cur += w
                continue
            if ch in SINTETICOS:
                _sintetico(c, ch, cur, y, self.fs)
                cur += w if w else self.fs * 0.55
                continue
            k = (self.txt, i, round(x, 1), round(y, 1))
            dx = _rnd("dx", *k) * 0.30
            dy = _rnd("dy", *k) * 0.45
            rot = _rnd("rot", *k) * 1.3
            esc = 1 + _rnd("esc", *k) * 0.025
            tono = _rnd("tono", *k) * 0.045
            c.saveState()
            c.setFillColorRGB(*[max(0.0, min(1.0, v + tono)) for v in TINTA])
            c.translate(cur + dx, y + dy)
            c.rotate(rot)
            c.setFont(FUENTE, self.fs * esc)
            c.drawString(0, 0, ch)
            if self.grueso:                      # segunda pasada = trazo repisado
                c.drawString(0.28, 0.20, ch)
            c.restoreState()
            cur += w
        return cur


class Hilera(Caja):
    """Secuencia horizontal alineada por linea base."""

    def __init__(self, cajas):
        self.cajas = [b for b in cajas if b is not None]
        self.ancho = sum(b.ancho for b in self.cajas)
        self.asc = max([b.asc for b in self.cajas], default=0.0)
        self.desc = max([b.desc for b in self.cajas], default=0.0)

    def dibujar(self, c, x, y):
        for b in self.cajas:
            b.dibujar(c, x, y)
            x += b.ancho
        return x


class Elevado(Caja):
    """Base con superindice y/o subindice."""

    def __init__(self, base, sup=None, sub=None):
        self.base, self.sup, self.sub = base, sup, sub
        extra = max(sup.ancho if sup else 0, sub.ancho if sub else 0)
        self.ancho = base.ancho + extra + 0.8
        self.asc = max(base.asc, (SUP_SUBIDA * FS + sup.asc) if sup else 0)
        self.desc = max(base.desc, (SUB_BAJADA * FS + sub.desc) if sub else 0)

    def dibujar(self, c, x, y):
        self.base.dibujar(c, x, y)
        xs = x + self.base.ancho + 0.8
        if self.sup:
            self.sup.dibujar(c, xs, y + SUP_SUBIDA * FS)
        if self.sub:
            self.sub.dibujar(c, xs, y - SUB_BAJADA * FS)
        return x + self.ancho


class Fraccion(Caja):
    def __init__(self, num, den, fs=FS):
        self.num, self.den, self.fs = num, den, fs
        self.pad = 0.30 * fs
        self.ancho = max(num.ancho, den.ancho) + 2 * self.pad
        aire = FRAC_AIRE * fs
        self.eje = EJE * fs
        self.asc = self.eje + aire + num.desc + num.asc
        self.desc = aire + den.asc + den.desc - self.eje

    def dibujar(self, c, x, y):
        yr = y + self.eje
        aire = FRAC_AIRE * self.fs
        self.num.dibujar(c, x + (self.ancho - self.num.ancho) / 2,
                         yr + aire + self.num.desc)
        self.den.dibujar(c, x + (self.ancho - self.den.ancho) / 2,
                         yr - aire - self.den.asc)
        _raya(c, x + self.pad * 0.35, yr, x + self.ancho - self.pad * 0.35, yr)
        return x + self.ancho


class Limite(Caja):
    """lim con el subindice centrado debajo."""

    def __init__(self, sub, fs=FS):
        self.base = Texto("lím", fs)
        self.sub = sub
        self.ancho = max(self.base.ancho, sub.ancho) + 2.0
        self.asc = self.base.asc
        self.desc = 0.16 * fs + sub.asc + sub.desc

    def dibujar(self, c, x, y):
        self.base.dibujar(c, x + (self.ancho - self.base.ancho) / 2, y)
        self.sub.dibujar(c, x + (self.ancho - self.sub.ancho) / 2,
                         y - 0.16 * FS - self.sub.asc)
        return x + self.ancho


class Raiz(Caja):
    def __init__(self, dentro, fs=FS):
        self.dentro, self.fs = dentro, fs
        self.ancho = dentro.ancho + 0.72 * fs
        self.asc = dentro.asc + 0.20 * fs
        self.desc = dentro.desc

    def dibujar(self, c, x, y):
        f = self.fs
        top = y + self.asc
        bot = y - self.desc - 0.05 * f
        c.saveState()
        c.setStrokeColorRGB(*TINTA)
        c.setLineWidth(1.05)
        c.setLineCap(1)
        p = c.beginPath()
        p.moveTo(x + 0.04 * f, y + 0.22 * f)
        p.lineTo(x + 0.20 * f, y + 0.06 * f)
        p.lineTo(x + 0.40 * f, bot)
        p.lineTo(x + 0.60 * f, top)
        p.lineTo(x + self.ancho - 0.04 * f, top - 0.03 * f)
        c.drawPath(p)
        c.restoreState()
        self.dentro.dibujar(c, x + 0.66 * f, y)
        return x + self.ancho


class Recuadro(Caja):
    def __init__(self, dentro):
        self.dentro = dentro
        self.pad = 4.5
        self.ancho = dentro.ancho + 2 * self.pad
        self.asc = dentro.asc + self.pad
        self.desc = dentro.desc + self.pad

    def dibujar(self, c, x, y):
        self.dentro.dibujar(c, x + self.pad, y)
        c.saveState()
        c.setStrokeColorRGB(*TINTA)
        c.setLineWidth(0.9)
        c.setLineCap(1)
        x0, y0 = x + 0.6, y - self.desc
        x1, y1 = x + self.ancho - 0.6, y + self.asc
        for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1),
                                 (x1, y1, x0, y1), (x0, y1, x0, y0)):
            _raya(c, ax, ay, bx, by, ancho=0.9)
        c.restoreState()
        return x + self.ancho


class Hueco(Caja):
    def __init__(self, ancho):
        self.ancho = ancho

    def dibujar(self, c, x, y):
        return x + self.ancho


def _raya(c, x0, y0, x1, y1, ancho=1.15):
    """Trazo recto con temblor: dos segmentos con desvio minimo."""
    c.saveState()
    c.setStrokeColorRGB(*TINTA)
    c.setLineWidth(ancho)
    c.setLineCap(1)
    p = c.beginPath()
    p.moveTo(x0, y0 + _rnd("r0", x0, y0) * 0.25)
    p.curveTo(x0 + (x1 - x0) * 0.35, y0 + _rnd("r1", x0, y0) * 0.35,
              x0 + (x1 - x0) * 0.70, y1 + _rnd("r2", x1, y1) * 0.35,
              x1, y1 + _rnd("r3", x1, y1) * 0.25)
    c.drawPath(p)
    c.restoreState()


def _sintetico(c, ch, x, y, fs):
    """Glifos que la fuente no trae, dibujados a mano."""
    c.saveState()
    c.setStrokeColorRGB(*TINTA)
    c.setLineWidth(1.1)
    c.setLineCap(1)
    p = c.beginPath()
    if ch == "∫":
        p.moveTo(x + 0.05 * fs, y - 0.28 * fs)
        p.curveTo(x + 0.32 * fs, y - 0.42 * fs, x + 0.10 * fs, y + 0.35 * fs,
                  x + 0.30 * fs, y + 0.62 * fs)
        p.curveTo(x + 0.44 * fs, y + 0.82 * fs, x + 0.58 * fs, y + 0.62 * fs,
                  x + 0.50 * fs, y + 0.50 * fs)
    elif ch == "∑":
        p.moveTo(x + 0.52 * fs, y + 0.70 * fs)
        p.lineTo(x + 0.06 * fs, y + 0.70 * fs)
        p.lineTo(x + 0.34 * fs, y + 0.24 * fs)
        p.lineTo(x + 0.06 * fs, y - 0.22 * fs)
        p.lineTo(x + 0.54 * fs, y - 0.22 * fs)
    elif ch == "∩":
        p.moveTo(x + 0.08 * fs, y)
        p.curveTo(x + 0.08 * fs, y + 0.70 * fs, x + 0.56 * fs, y + 0.70 * fs,
                  x + 0.56 * fs, y)
    elif ch == "∂":
        p.moveTo(x + 0.50 * fs, y + 0.62 * fs)
        p.curveTo(x + 0.10 * fs, y + 0.62 * fs, x + 0.02 * fs, y + 0.10 * fs,
                  x + 0.30 * fs, y + 0.02 * fs)
        p.curveTo(x + 0.56 * fs, y - 0.04 * fs, x + 0.56 * fs, y + 0.40 * fs,
                  x + 0.20 * fs, y + 0.34 * fs)
    c.drawPath(p)
    c.restoreState()


# ------------------------------------------------------------------- parser

_TOKEN = re.compile(
    r"\\f\{|\\lim\{|\\raiz\{|\\caja\{|\^\{|_\{|\{|\}", re.UNICODE)


def _bloque(s, i):
    """Devuelve (contenido, indice_tras_la_llave_de_cierre) desde i (tras '{')."""
    prof, ini = 1, i
    while i < len(s):
        if s[i] == "{":
            prof += 1
        elif s[i] == "}":
            prof -= 1
            if prof == 0:
                return s[ini:i], i + 1
        i += 1
    return s[ini:], len(s)


def analizar(s, fs=FS):
    """Convierte la mini-sintaxis en una Hilera de cajas."""
    cajas, buf, i = [], "", 0

    def volcar():
        nonlocal buf
        if buf:
            cajas.append(Texto(buf, fs))
            buf = ""

    while i < len(s):
        if s.startswith("\\f{", i):
            volcar()
            num, i = _bloque(s, i + 3)
            if i < len(s) and s[i] == "{":
                den, i = _bloque(s, i + 1)
            else:
                den = ""
            cajas.append(Fraccion(analizar(num, fs * 0.92),
                                  analizar(den, fs * 0.92), fs))
        elif s.startswith("\\lim{", i):
            volcar()
            sub, i = _bloque(s, i + 5)
            cajas.append(Limite(analizar(sub, fs * SUP_ESCALA), fs))
        elif s.startswith("\\raiz{", i):
            volcar()
            d, i = _bloque(s, i + 6)
            cajas.append(Raiz(analizar(d, fs), fs))
        elif s.startswith("\\caja{", i):
            volcar()
            d, i = _bloque(s, i + 6)
            cajas.append(Recuadro(analizar(d, fs)))
        elif s.startswith("^{", i) or s.startswith("_{", i):
            arriba = s[i] == "^"
            cont, i = _bloque(s, i + 2)
            chico = analizar(cont, fs * SUP_ESCALA)
            base = None
            if buf:
                base = Texto(buf, fs)
                buf = ""
            elif cajas:
                base = cajas.pop()
            base = base or Hueco(0)
            cajas.append(Elevado(base, sup=chico if arriba else None,
                                 sub=None if arriba else chico))
        else:
            buf += s[i]
            i += 1
    volcar()
    return Hilera(cajas)


def _plano(s):
    """Texto sin marcas, para medir y para detectar glifos faltantes."""
    return re.sub(r"\\(f|lim|raiz|caja)\{|[\^_]\{|[{}]", "", s)


# ------------------------------------------------------------------ cuaderno

class Cuaderno:
    def __init__(self, salida, papel="cuadriculada", ttf=None, tamano="letter",
                 encabezado=None, fs=FS):
        self.salida = salida
        self.papel = papel
        self.fs = fs
        self.encabezado = encabezado or []
        self.W, self.H = (letter if tamano == "letter" else A4)
        ttf = ttf or _buscar_ttf()
        self.glifos = registrar_fuente(ttf)
        self.faltantes = set()
        self.renglon = RENGLON_CUA if papel == "cuadriculada" else RENGLON_RAY
        self.c = rl_canvas.Canvas(salida, pagesize=(self.W, self.H))
        self.pagina = 0
        self._nueva_pagina()

    # ---------------------------------------------------------- fondo y hoja
    def _fondo(self):
        c = self.c
        c.setFillColorRGB(*PAPEL)
        c.rect(0, 0, self.W, self.H, stroke=0, fill=1)
        if self.papel == "cuadriculada":
            c.setStrokeColorRGB(*LINEA_GRID)
            c.setLineWidth(0.42)
            x = GRID
            while x < self.W:
                c.line(x, 0, x, self.H)
                x += GRID
            y = self.H - GRID
            while y > 0:
                c.line(0, y, self.W, y)
                y -= GRID
        elif self.papel == "rayada":
            c.setStrokeColorRGB(*LINEA_RAY)
            c.setLineWidth(0.5)
            y = self.H - MARGEN_S
            while y > MARGEN_B - self.renglon:
                c.line(MARGEN_I - 26, y - 4, self.W - 30, y - 4)
                y -= self.renglon
            c.setStrokeColorRGB(*MARGEN_ROJO)
            c.setLineWidth(0.7)
            c.line(MARGEN_I - 12, 24, MARGEN_I - 12, self.H - 24)

    def _nueva_pagina(self):
        if self.pagina:
            self.c.showPage()
        self.pagina += 1
        self._fondo()
        self.y = self.H - MARGEN_S
        if self.papel == "cuadriculada":
            self.y = math.floor((self.H - MARGEN_S) / GRID) * GRID - 4
        if self.pagina == 1 and self.encabezado:
            self._escribir_encabezado()

    def _escribir_encabezado(self):
        for i, ln in enumerate(self.encabezado):
            caja = analizar(self._limpiar(ln), self.fs * 0.92)
            caja.dibujar(self.c, self.W - MARGEN_D - caja.ancho, self.y)
            self.y -= self.renglon * 0.72
        self.y -= self.renglon * 0.5

    def _bajar(self, alto):
        if self.y - alto < MARGEN_B:
            self._nueva_pagina()
            return
        self.y -= alto
        # la escritura se apoya en el renglon del papel
        if self.papel == "cuadriculada":
            self.y = round((self.y + 4) / GRID) * GRID - 4
        elif self.papel == "rayada":
            y0 = self.H - MARGEN_S
            self.y = y0 - round((y0 - self.y) / self.renglon) * self.renglon

    # ------------------------------------------------------------- sanidad
    def _limpiar(self, s):
        for a, b in SUSTITUTOS.items():
            if a not in SINTETICOS:
                s = s.replace(a, b)
        for ch in set(_plano(s)):
            if ch in ("\n", "\t"):
                continue
            if ord(ch) not in self.glifos and ch not in SINTETICOS:
                self.faltantes.add(ch)
        return s

    # ------------------------------------------------------------- primitivas
    def titulo(self, txt, subrayar=True):
        self._bajar(self.renglon * 1.1)
        caja = analizar(self._limpiar(txt), self.fs * 1.16)
        caja.dibujar(self.c, MARGEN_I, self.y)
        if subrayar:
            _raya(self.c, MARGEN_I, self.y - 4.5,
                  MARGEN_I + caja.ancho, self.y - 4.5, ancho=0.95)
        self._bajar(self.renglon * 0.45)

    def subtitulo(self, txt):
        self._bajar(self.renglon * 0.75)
        analizar(self._limpiar(txt), self.fs * 1.04).dibujar(
            self.c, MARGEN_I, self.y)

    def linea(self, txt, sangria=0.0, centrar=False):
        txt = self._limpiar(txt)
        ancho_util = self.W - MARGEN_I - MARGEN_D - sangria
        for trozo in self._envolver(txt, ancho_util):
            caja = analizar(trozo, self.fs)
            self._bajar(max(self.renglon, caja.asc + caja.desc + 7))
            x = MARGEN_I + sangria
            if centrar:
                x = (self.W - caja.ancho) / 2
            caja.dibujar(self.c, x, self.y)

    def _envolver(self, txt, ancho):
        """Wrap solo si la linea es texto plano (sin construcciones)."""
        if "\\" in txt or "^{" in txt or "_{" in txt:
            return [txt]
        if pdfmetrics.stringWidth(txt, FUENTE, self.fs) <= ancho:
            return [txt]
        out, act = [], ""
        for p in txt.split(" "):
            probar = (act + " " + p).strip()
            if pdfmetrics.stringWidth(probar, FUENTE, self.fs) <= ancho:
                act = probar
            else:
                if act:
                    out.append(act)
                act = p
        if act:
            out.append(act)
        return out

    def espacio(self, factor=1.0):
        self._bajar(self.renglon * factor)

    def regla(self):
        self._bajar(self.renglon * 0.6)
        _raya(self.c, MARGEN_I, self.y + 4, self.W - MARGEN_D, self.y + 4, 0.8)

    def imagen(self, ruta, ancho=380):
        img = ImageReader(ruta)
        iw, ih = img.getSize()
        alto = ancho * ih / iw
        if self.y - alto - 10 < MARGEN_B:
            self._nueva_pagina()
        self.y -= alto + 8
        self.c.drawImage(img, (self.W - ancho) / 2, self.y, ancho, alto,
                         mask="auto")
        self._bajar(self.renglon * 0.4)

    def salto(self):
        self._nueva_pagina()

    # ----------------------------------------------------------- markup
    def escribir(self, texto):
        for cruda in texto.split("\n"):
            ln = cruda.rstrip()
            s = ln.strip()
            if not s:
                self.espacio(0.45)
            elif s == "[hr]":
                self.regla()
            elif s == "[pag]":
                self.salto()
            elif s.startswith("[img]"):
                partes = s[5:].split("|")
                ruta = partes[0].strip()
                ancho = float(partes[1]) if len(partes) > 1 else 380
                self.imagen(ruta, ancho)
            elif s.startswith("## "):
                self.subtitulo(s[3:])
            elif s.startswith("# "):
                self.titulo(s[2:])
            elif s.startswith("> "):
                self.linea(s[2:], centrar=True)
            else:
                sangria = (len(ln) - len(ln.lstrip())) * 3.2
                self.linea(s, sangria=sangria)

    def guardar(self):
        self.c.save()
        if self.faltantes:
            sys.stderr.write(
                "AVISO glifos ausentes en la fuente: "
                + " ".join(sorted(self.faltantes)) + "\n")
        return self.salida


def _buscar_ttf():
    cand = ["ErikManuscrita-Corregida.ttf", "assets/ErikManuscrita-Corregida.ttf"]
    for base in (".", os.path.dirname(os.path.abspath(__file__)),
                 "/sessions"):
        for c in cand:
            p = os.path.join(base, c)
            if os.path.exists(p):
                return p
    for raiz, _, files in os.walk("/sessions"):
        for f in files:
            if f.lower().endswith(".ttf") and "manuscrita" in f.lower():
                return os.path.join(raiz, f)
    raise FileNotFoundError("No encuentro ErikManuscrita-Corregida.ttf")


# --------------------------------------------------------- graficas a mano

def estilo_a_mano(ttf=None):
    """Context manager: trazo tembloroso + la letra de Erik en los rotulos.

        with estilo_a_mano():
            fig, ax = plt.subplots(figsize=(5.2, 3.4))
            ...
            ejes_escolares(ax)
            guardar_grafica(fig, "grafica.png")
    """
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    ttf = ttf or _buscar_ttf()
    font_manager.fontManager.addfont(ttf)
    nombre = font_manager.FontProperties(fname=ttf).get_name()
    ctx = plt.xkcd(scale=0.8, length=120, randomness=2.0)
    ctx.__enter__()
    matplotlib.rcParams.update({
        "font.family": nombre,
        "font.size": 12,
        "text.color": TINTA,
        "axes.labelcolor": TINTA,
        "xtick.color": TINTA,
        "ytick.color": TINTA,
        "axes.edgecolor": TINTA,
        "axes.prop_cycle": matplotlib.cycler(color=[TINTA]),
        "lines.linewidth": 1.7,
        "path.effects": [],
    })

    class _Ctx:
        def __enter__(self_inner):
            return self_inner

        def __exit__(self_inner, *a):
            return ctx.__exit__(*a)
    return _Ctx()


def ejes_escolares(ax, flechas=True):
    """Ejes cruzados en el origen, como los dibuja un estudiante."""
    ax.spines["left"].set_position("zero")
    ax.spines["bottom"].set_position("zero")
    ax.spines["right"].set_visible(False)
    ax.spines["top"].set_visible(False)
    ax.spines["left"].set_linewidth(1.4)
    ax.spines["bottom"].set_linewidth(1.4)
    ax.tick_params(labelsize=10, length=3)
    if flechas:
        ax.plot(1, 0, marker=">", transform=ax.get_yaxis_transform(),
                clip_on=False, color=TINTA, markersize=5)
        ax.plot(0, 1, marker="^", transform=ax.get_xaxis_transform(),
                clip_on=False, color=TINTA, markersize=5)
    return ax


def guardar_grafica(fig, ruta, dpi=220):
    fig.patch.set_alpha(0.0)
    for ax in fig.axes:
        ax.patch.set_alpha(0.0)
    fig.savefig(ruta, dpi=dpi, transparent=True, bbox_inches="tight",
                pad_inches=0.06)
    return ruta
