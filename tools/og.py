"""Imagem de compartilhamento (1200x630) para os produtos. Uso: og.py saida.png titulo subtitulo cor_fundo cor_texto logo.(svg|png|webp) [logo_largura]"""
import io, sys
import cairosvg
from PIL import Image, ImageDraw, ImageFont

saida, titulo, sub, fundo, texto, logo = sys.argv[1:7]
larg = int(sys.argv[7]) if len(sys.argv) > 7 else 300
F = '/usr/share/fonts/opentype/inter/'
W, H = 1200, 630
im = Image.new('RGB', (W, H), fundo)
d = ImageDraw.Draw(im)

def carrega(p, w):
    if p.endswith('.svg'):
        png = cairosvg.svg2png(url=p, output_width=w)
        return Image.open(io.BytesIO(png)).convert('RGBA')
    i = Image.open(p).convert('RGBA'); return i.resize((w, int(i.height * w / i.width)))

lg = carrega(logo, larg)
im.paste(lg, (80, 90), lg)
y = 90 + lg.height + 50
ft = ImageFont.truetype(F + 'Inter-Bold.otf', 64)
fs = ImageFont.truetype(F + 'Inter-Regular.otf', 34)

def quebra(txt, fonte, maxw):
    linhas, l = [], ''
    for w in txt.split():
        t = (l + ' ' + w).strip()
        if d.textlength(t, font=fonte) > maxw and l: linhas.append(l); l = w
        else: l = t
    return linhas + [l]

for l in quebra(titulo, ft, W - 160):
    d.text((80, y), l, font=ft, fill=texto); y += 76
y += 10
for l in quebra(sub, fs, W - 160):
    d.text((80, y), l, font=fs, fill=texto); y += 46
lc = carrega('/home/claude/work/repo/assets/img/labcoral.svg', 58)
im.paste(lc, (80, H - 100), lc)
d.text((152, H - 88), 'Lab Coral · UFPE', font=ImageFont.truetype(F + 'Inter-SemiBold.otf', 28), fill=texto)
im.save(saida, optimize=False)
