"""Traz as notas públicas do neylopes.net para dados/notas.json e as fotos para assets/img/notas/ (uso na demonstração).

    python tools/importar.py            -> notas recentes de cada editoria
Só baixa o que ainda não existe. Precisa do Pillow (pip install pillow) para reduzir as fotos.
"""
import re, json, html, io, pathlib, time, urllib.request, urllib.error
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FOTOS = RAIZ / 'assets' / 'img' / 'notas'
BASE = 'https://neylopes.net/'
POR_EDITORIA = 10
PAUSA = 1.2  # segundos entre pedidos: o site limita consultas em sequência
MAX_FOTOS = 6
EDS = ['sociedade', 'negocios', 'bastidores', 'cidade', 'poder', 'esporte', 'luto']


def baixa(url):
    for t in range(5):
        time.sleep(PAUSA)
        try:
            r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (importador da demonstracao)'})
            return urllib.request.urlopen(r, timeout=60).read()
        except urllib.error.HTTPError as e:
            erro = e
            if e.code != 429:
                raise
            espera = int(e.headers.get('Retry-After') or 0) or 20 * (t + 1)
            print('limite do site, aguardando', espera, 's', flush=True)
            time.sleep(min(espera, 120))
        except Exception as e:
            erro = e
    raise erro


def pagina(url):
    return baixa(url).decode('utf-8')


def limpa(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def salva(url, base, larguras):
    faltam = [w for w in larguras if not (FOTOS / f'{base}-{w}.webp').exists()]
    if faltam:
        im = Image.open(io.BytesIO(baixa(url))).convert('RGB')
        for w in faltam:
            c = im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            c.save(FOTOS / f'{base}-{w}.webp', quality=74, method=5)
    with Image.open(FOTOS / f'{base}-{larguras[-1]}.webp') as c:
        return c.size


def lista(ed):
    """capa, foco e lead de cada nota da lista da editoria"""
    p = pagina(f'{BASE}editoria/{ed}/')
    out = {}
    for a in re.findall(r'(?s)<article[^>]*data-nota="\d+".*?</article>', p):
        i = re.search(r'data-nota="(\d+)"', a).group(1)
        url = re.search(r'href="([^"]+)"', a).group(1)
        im = re.search(r'<img src="([^"]+)"', a)
        foco = re.search(r'--foco:\s*([^";]+)', a)
        lead = re.search(r'(?s)class="nota__lead">(.*?)</span>', a)
        out[i] = dict(id=int(i), url=url, capa=im.group(1) if im else '', foco=foco.group(1).strip() if foco else '50% 35%', lead=limpa(lead.group(1)) if lead else '')
    return out


def nota(b):
    p = pagina(b['url'])
    ld = json.loads(re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', p)[0])
    m = p[p.find('<main'):p.find('</main>')]
    ed = re.search(r'class="ed ed--([a-z]+)"', m) or re.search(r'editoria/([a-z]+)/', m)
    i = m.find('leitor__corpo">') + len('leitor__corpo">')
    corpo = m[i:]
    corpo = corpo[:min([x for x in (corpo.find('<div class="leitor__video'), corpo.find('<div class="acoes'), corpo.find('</div>')) if x > 0])]
    pars = []
    for tag, t in re.findall(r'(?s)<(p|h2|h3|h4|li|blockquote)[^>]*>(.*?)</\1>', corpo):
        t = limpa(t)
        if t:
            pars.append({'t': 'h' if tag[0] == 'h' else tag, 'x': t})
    if not pars:  # algumas notas vêm como texto solto, sem <p>
        for t in re.split(r'(?i)(?:<br\s*/?>\s*)+|\n\s*\n', corpo):
            if limpa(t):
                pars.append({'t': 'p', 'x': limpa(t)})
    v = re.search(r'<video[^>]*>', m)
    fotos = re.findall(r'data-foto="([^"]+)"', m) or re.findall(r'(?s)leitor__foto"><img src="([^"]+)"', m)
    slug = b['url'].rstrip('/').split('/')[-1]
    curto = slug[:60].rstrip('-')
    n = dict(id=b['id'], slug=slug, titulo=ld['headline'], editoria=ed.group(1), data=ld['datePublished'], lead=b['lead'], foco=b['foco'], corpo=pars, original=b['url'])
    if v:
        n['video'] = re.search(r' src="([^"]+)"', v.group(0)).group(1)
        po = re.search(r'poster="([^"]+)"', v.group(0))
        n['poster'] = po.group(1) if po else ''
    e = re.search(r'<iframe[^>]+src="([^"]+)"', m)
    if e:
        n['embed'] = html.unescape(e.group(1))
    capa = b['capa'] or (fotos[0] if fotos else '')
    if capa:
        grande = re.sub(r'-(400|800)\.webp$', '-1600.webp', capa)
        n['capa'] = curto
        try:
            n['capa_dim'] = salva(grande, curto, (480, 960, 1440))
        except Exception:
            n['capa_dim'] = salva(capa, curto, (480, 960, 1440))
    n['fotos'] = []
    for k, f in enumerate(fotos[:MAX_FOTOS]):
        n['fotos'].append({'f': f'{curto}-g{k+1}', 'dim': salva(f, f'{curto}-g{k+1}', (960,))})
    return n


def main():
    FOTOS.mkdir(parents=True, exist_ok=True)
    base = {}
    for ed in EDS:
        l = lista(ed)
        for k in sorted(l, key=int, reverse=True)[:POR_EDITORIA]:
            base[k] = l[k]
    print(len(base), 'notas')
    arq = RAIZ / 'dados' / 'notas.json'
    notas = json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else []
    prontas = {n['id'] for n in notas}
    falhas = []
    for k, b in enumerate(b for b in base.values() if b['id'] not in prontas):
        try:
            notas.append(nota(b))
            print(k + 1, b['url'].split('/')[-2][:60], flush=True)
        except Exception as e:
            falhas.append((b['url'], repr(e)))
    notas.sort(key=lambda n: n['data'], reverse=True)
    (RAIZ / 'dados' / 'notas.json').write_text(json.dumps(notas, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(notas), 'importadas;', len(falhas), 'falhas'); [print(*f) for f in falhas]


if __name__ == '__main__':
    main()
