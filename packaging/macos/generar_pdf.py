"""Regenera packaging/macos/IMPORTANTE.pdf (va dentro del .dmg) a partir de la guía web/mac.html.

Uso:  pip install playwright pypdf && playwright install chromium
      python packaging/macos/generar_pdf.py
Hazlo cada vez que cambies web/mac.html. El PDF lleva la guía en castellano y, detrás, en inglés.
"""
import os, time
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

AQUI = os.path.dirname(os.path.abspath(__file__))
GUIA = "file:///" + os.path.abspath(os.path.join(AQUI, "..", "..", "web", "mac.html")).replace("\\", "/")
SALIDA = os.path.join(AQUI, "IMPORTANTE.pdf")

partes = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for lang in ("es", "en"):
        pg = b.new_page()
        pg.goto(GUIA)
        time.sleep(1.5)
        pg.evaluate(f"setLang('{lang}'); document.querySelectorAll('details').forEach(d => d.open = true)")
        # en papel los botones de descarga no sirven: se pone la dirección de la web
        pg.evaluate("""document.querySelectorAll('#descargar .btn').forEach((a, i) => { if (i === 0) {
            const p = document.createElement('p');
            p.innerHTML = '🌐 <b>rojopelos.github.io/souldj</b> → ' + (document.documentElement.lang === 'en' ? 'Download → macOS' : 'Descargar → macOS');
            a.parentNode.insertBefore(p, a); } })""")
        f = os.path.join(AQUI, "_guia_%s.pdf" % lang)
        pg.pdf(path=f, format="A4", print_background=True, margin={k: "12mm" for k in ("top", "bottom", "left", "right")})
        partes.append(f)
    b.close()

w = PdfWriter()
for f in partes:
    for page in PdfReader(f).pages:
        w.add_page(page)
    os.remove(f)
w.add_metadata({"/Title": "SoulDJ en Mac · IMPORTANTE: cómo instalarlo y abrirlo", "/Author": "Just a DJ"})
w.write(SALIDA)
print("Creado", SALIDA)
