"""Prepara as artes dos patrocinadores: artes/ (originais) -> assets/img/patrocinio/ (prontas para o site).

    python tools/artes.py            -> todas
    python tools/artes.py syntra     -> só as que começam com esse nome

Cada arte sai em vários tamanhos, para o navegador não encolher nem esticar a imagem (é isso que deixa o texto serrilhado).
AVIF com cor completa (4:4:4), para letra colorida não borrar; WebP para navegadores antigos.
Banner: sempre 1245 x 237. Quadrado (nome terminado em -q): 1 x 1. Precisa do Pillow.
"""
import sys, json, pathlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageFilter

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ENTRA, SAI = RAIZ / 'artes', RAIZ / 'assets' / 'img' / 'patrocinio'
LARG = {'b': [360, 480, 560, 640, 780, 940, 1040, 1300, 1560, 2080], 'q': [120, 180, 240, 320, 420, 640, 960]}
WEBP = {'b': [640, 1040, 2080], 'q': [240, 640]}
PROP = {'b': 1245 / 237, 'q': 1}


def encaixa(im, prop):
    """completa com a cor da borda, sem cortar nem esticar; diferença de até 1% é aparada"""
    w, h = im.size
    if abs(w / h / prop - 1) < .01:
        nw, nh = min(w, round(h * prop)), min(h, round(w / prop))
        x, y = (w - nw) // 2, (h - nh) // 2
        return im.crop((x, y, x + nw, y + nh))
    nw, nh = max(w, round(h * prop)), max(h, round(w / prop))
    f = Image.new('RGB', (nw, nh), im.getpixel((2, 2)))
    f.paste(im, ((nw - w) // 2, (nh - h) // 2))
    return f


def tamanho(im, w, prop):
    f = w / im.width
    r = im.resize((w, round(w / prop)), Image.LANCZOS)
    # reduzir amolece e ampliar embaça: devolve o contorno na medida
    return r.filter(ImageFilter.UnsharpMask(.5, 22, 2) if f < 1 else ImageFilter.UnsharpMask(.9 * f, 42, 2) if f > 1.05 else ImageFilter.UnsharpMask(.5, 0, 3))


def faz(arq):
    t = 'q' if arq.stem.endswith('-q') else 'b'
    im = Image.open(arq).convert('RGBA')
    fundo = Image.new('RGBA', im.size, 'white'); fundo.alpha_composite(im)
    im = encaixa(fundo.convert('RGB'), PROP[t])
    teto = max(im.width * 2, LARG[t][-3])  # ampliar mais que o dobro só cria borrão
    ws = [w for w in LARG[t] if w <= teto]
    for w in ws:
        r = tamanho(im, w, PROP[t])
        r.save(SAI / f'{arq.stem}-{w}.avif', quality=82 if w < 1300 else 72, subsampling='4:4:4', speed=5)
        if w in WEBP[t] or w == ws[-1] and not set(ws) & set(WEBP[t]):
            r.save(SAI / f'{arq.stem}-{w}.webp', quality=92, method=5, use_sharp_yuv=True)
    return arq.stem, im.size, ws


if __name__ == '__main__':
    SAI.mkdir(parents=True, exist_ok=True)
    so = sys.argv[1:]
    fs = [f for f in sorted(ENTRA.iterdir()) if f.suffix.lower() in ('.png', '.jpg', '.webp') and (not so or f.stem.startswith(tuple(so)))]
    with ThreadPoolExecutor(3) as ex:
        for nome, dim, ws in ex.map(faz, fs):
            print(f'{nome:24} {dim[0]}x{dim[1]}  ->  {ws[0]} a {ws[-1]}')
