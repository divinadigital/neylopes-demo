"""Gera o portal Ney Lopes em publico/ a partir de dados/site.json e dados/notas.json.

    python tools/montar.py            -> endereços a partir de / (servidor local ou domínio)
    python tools/montar.py --demo     -> demonstração no GitHub Pages (/neylopes-demo/, sem indexar), copia também assets/

Todo o texto vai escrito no HTML. Só biblioteca padrão do Python.
"""
import json, html, re, shutil, struct, sys, pathlib, urllib.parse, datetime

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SAIDA = RAIZ / 'publico'
DEMO = '--demo' in sys.argv
B = '/neylopes-demo/' if DEMO else '/'
D = json.loads((RAIZ / 'dados' / 'site.json').read_text(encoding='utf-8'))
N = json.loads((RAIZ / 'dados' / 'notas.json').read_text(encoding='utf-8'))
N.sort(key=lambda n: n['data'], reverse=True)
for _n in N:  # ponto da foto que nunca pode ser cortado, quando corrigido à mão
    _n['foco'] = D['capa'].get('foco', {}).get(str(_n['id']), _n['foco'])
S = D['site']
DOM = S['dominio'].rstrip('/') + '/'
HOJE = datetime.date.today().isoformat()
VERSAO = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
EDS = {x['id']: x for x in D['editorias']}
POR_ID = {n['id']: n for n in N}
MESES = 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
FOTOS = RAIZ / 'assets' / 'img' / 'notas'
VIDEOS = RAIZ / 'assets' / 'img' / 'videos'
PAT = [p for p in D['patrocinadores'] if not p.get('ate') or p['ate'] >= HOJE]


def e(s):
    return html.escape(str(s or ''), quote=True)


def u(c=''):
    return B + c.lstrip('/')


def contato(msg):
    """WhatsApp quando houver número em dados/site.json; senão, e-mail"""
    if S.get('whatsapp'):
        return f"https://wa.me/{S['whatsapp']}?text={urllib.parse.quote(msg)}", 'Falar no WhatsApp'
    return f"mailto:{S['email']}?subject={urllib.parse.quote('Quero anunciar na coluna')}&body={urllib.parse.quote(msg)}", 'Falar com a coluna'


# ------------------------------------------------------------------ ícones (traço único, 20 px)
IC = {
    'busca': '<circle cx="9" cy="9" r="5.5"/><path d="m13.2 13.2 3.8 3.8"/>',
    'seta': '<path d="M4 10h11.5M11 5.5l4.5 4.5-4.5 4.5"/>',
    'ant': '<path d="M12 4.5 6.5 10l5.5 5.5"/>',
    'prox': '<path d="M8 4.5 13.500 10 8 15.500"/>',
    'pausa': '<path d="M7 5v10M13 5v10"/>',
    'toca': '<path d="M7 4.500v11l8.500-5.500z" fill="currentColor"/>',
    'fecha': '<path d="m5 5 10 10M15 5 5 15"/>',
    'menu': '<path d="M3 6h14M3 10h14M3 14h14"/>',
    'lua': '<path d="M16 11.800A6.500 6.500 0 0 1 8.200 4a6.500 6.500 0 1 0 7.800 7.800z"/>',
    'whats': '<path d="M3.500 16.500l.9-3.300A6.800 6.800 0 1 1 7 15.700z"/><path d="M7.700 7.300c0 2.600 2.400 5 5 5"/>',
    'elo': '<path d="M8.500 11.500a3 3 0 0 0 4.300 0l2.700-2.700a3 3 0 0 0-4.300-4.300l-1 1M11.500 8.500a3 3 0 0 0-4.300 0l-2.700 2.700a3 3 0 0 0 4.300 4.300l1-1"/>',
    'insta': '<rect x="3.500" y="3.500" width="13" height="13" rx="3.500"/><circle cx="10" cy="10" r="3"/><path d="M13.800 6.200h.01"/>',
    'carta': '<rect x="3" y="5" width="14" height="10" rx="1.500"/><path d="m3.500 6 6.500 5 6.500-5"/>',
    'envia': '<path d="M10 13V4M6.500 7.500 10 4l3.500 3.500M4 13v3h12v-3"/>',
}


def ic(n, c=''):
    return f'<svg class="ic {c}" viewBox="0 0 20 20" aria-hidden="true">{IC[n]}</svg>'


# ------------------------------------------------------------------ datas e fotos
def dt(n):
    return datetime.datetime.fromisoformat(n['data'])


def quando(n, longo=False):
    d = dt(n)
    hora = f'{d.hour}h{d.minute:02d}'
    if longo:
        return f'{d.day} de {MESES[d.month - 1]} de {d.year}, às {hora}'
    return f'{d.day} {MESES[d.month - 1][:3]}' + (f' {d.year}' if d.year != datetime.date.today().year else '')


def tempo(n, cls=''):
    return f'<time datetime="{n["data"]}">{quando(n)}</time>'


def dim(p):
    b = p.read_bytes()[:40]
    if b[12:16] == b'VP8 ':
        w, h = struct.unpack('<HH', b[26:30]); return w & 0x3fff, h & 0x3fff
    if b[12:16] == b'VP8L':
        n = struct.unpack('<I', b[21:25])[0]; return (n & 0x3fff) + 1, ((n >> 14) & 0x3fff) + 1
    if b[12:16] == b'VP8X':
        return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    return 0, 0


def foto(n, sizes='100vw', prioridade=False, alt=''):
    """capa da nota; decorativa (alt vazio) quando o título está ao lado"""
    if not n.get('capa'):
        return '<span class="sem-foto"></span>'
    base = u('assets/img/notas/' + n['capa'])
    vistos, partes = set(), []
    for w in (480, 960, 1440):
        real = dim(FOTOS / f"{n['capa']}-{w}.webp")[0]
        if real and real not in vistos:
            vistos.add(real); partes.append(f'{base}-{w}.webp {real}w')
    w, h = n['capa_dim']
    carga = 'fetchpriority="high"' if prioridade else 'loading="lazy"'
    return (f'<img src="{base}-960.webp" srcset="{", ".join(partes)}" sizes="{sizes}" width="{w}" height="{h}" '
            f'alt="{e(alt)}" {carga} decoding="async" style="object-position:{e(n["foco"])}">')


def nome_ed(n):
    return EDS[n['editoria']]['nome']


def lead(n, limite=150):
    t = n.get('lead') or (n['corpo'][0]['x'] if n['corpo'] else '')
    if len(t) <= limite:
        return t
    return t[:limite].rsplit(' ', 1)[0].rstrip(' ,.;:') + '…'


def link(n):
    return u(n['slug'] + '/')


# ------------------------------------------------------------------ patrocínio
def arte(p, campo='banner', cedo=False):
    arq = p[campo]
    w, h = dim(RAIZ / 'assets' / 'img' / 'patrocinio' / f'{arq}.webp')
    src = u(f'assets/img/patrocinio/{arq}.webp')
    carga = 'fetchpriority="high"' if cedo else 'loading="lazy"'
    return f'<img src="{src}" width="{w}" height="{h}" alt="Patrocinador: {e(p["nome"])}" {carga} decoding="async">'


def peca(p, campo='banner', cls='', cedo=False):
    """uma peça de patrocinador, com link quando houver"""
    ate = f' data-ate="{p["ate"]}"' if p.get('ate') else ''
    fundo = f' style="--arte:url({u("assets/img/patrocinio/" + p[campo] + ".webp")})"'
    at = f'class="peca {cls}" data-banner="{p["id"]}"{ate}{fundo}'
    if p.get('link'):
        fora = '' if p['link'].startswith('tel:') else ' target="_blank"'
        return f'<a {at} href="{e(p["link"])}"{fora} rel="sponsored noopener">{arte(p, campo, cedo)}</a>'
    return f'<div {at}>{arte(p, campo, cedo)}</div>'


def casa(cls=''):
    """espaço da própria coluna, para vender o lugar"""
    return (f'<a class="peca peca--casa {cls}" href="{u("anuncie/")}"><span class="casa__t">Sua marca aqui</span>'
            f'<span class="casa__s">Apareça para quem lê a coluna todos os dias</span><span class="casa__b">Quero anunciar {ic("seta")}</span></a>')


COM_BANNER = [p for p in PAT if p.get('banner')]
COM_QUADRADO = [p for p in PAT if p.get('quadrado')]


def master():
    seg = D['anuncio']['segundos']
    itens = [peca(p, cedo=(i == 0)) for i, p in enumerate(COM_BANNER)] + [casa()]
    slides = ''.join(f'<div class="palco__item{" ativo" if i == 0 else ""}">{x}</div>' for i, x in enumerate(itens))
    return f'''<section class="master" aria-label="Patrocinadores">
  <div class="wrap master__linha" data-palco data-segundos="{seg}" data-sorteio>
    <div class="palco palco--banner">{slides}</div>
    <div class="master__lado">
      <p class="selo-pat">Patrocinador</p>
      <div class="master__ctrl">
        <button type="button" class="bt-ic" data-ant aria-label="Patrocinador anterior">{ic('ant')}</button>
        <button type="button" class="bt-ic" data-pausa aria-pressed="false" aria-label="Pausar a troca">{ic('pausa', 'q-toca')}{ic('toca', 'q-para')}</button>
        <button type="button" class="bt-ic" data-prox aria-label="Próximo patrocinador">{ic('prox')}</button>
        <span class="conta" data-conta>1 de {len(itens)}</span>
      </div>
      <span class="tempo" aria-hidden="true"><i data-tempo></i></span>
      <a class="fio-link" href="{u('anuncie/')}">Anuncie neste espaço</a>
    </div>
  </div>
</section>'''


_vez = {'b': 3, 'q': 0}


def faixa(cls=''):
    """banner entre as notícias: segue a fila para todos aparecerem"""
    p = COM_BANNER[_vez['b'] % len(COM_BANNER)]; _vez['b'] += 1
    campo = 'banner2' if p.get('banner2') and _vez['b'] > len(COM_BANNER) else 'banner'
    return f'<aside class="faixa {cls}" aria-label="Patrocinador"><p class="selo-pat">Patrocinador</p>{peca(p, campo)}</aside>'


def quadrado():
    p = COM_QUADRADO[_vez['q'] % len(COM_QUADRADO)]; _vez['q'] += 1
    return f'<aside class="quadrado" aria-label="Patrocinador"><p class="selo-pat">Patrocinador</p>{peca(p, "quadrado")}</aside>'


def vitrine():
    """faixa contínua com todas as marcas"""
    def fila(oculta=False):
        x = ''.join(f'<li>{peca(p, "quadrado" if p.get("quadrado") else "banner", "peca--vitrine")}</li>' for p in PAT)
        x += f'<li><a class="peca peca--vitrine peca--mais" href="{u("anuncie/")}">Sua marca aqui</a></li>'
        if oculta:
            x = x.replace('<a ', '<a tabindex="-1" ').replace(' data-banner=', ' data-copia=')
        return f'<ul{" aria-hidden=true" if oculta else ""}>{x}</ul>'
    return f'''<section class="vitrine" aria-labelledby="vit-t">
  <div class="wrap cab"><h2 id="vit-t">Quem apoia a coluna</h2><a class="fio-link" href="{u('anuncie/')}">Seja um patrocinador</a></div>
  <div class="correia" data-correia>{fila()}{fila(True)}</div>
</section>'''


# ------------------------------------------------------------------ cartões de notícia
def meta(n, ed=True):
    v = f'<span class="tem-video">{ic("toca")}Vídeo</span>' if n.get('video') else ''
    return f'<p class="meta">{f"<span class=ed>{nome_ed(n)}</span>" if ed else ""}{tempo(n)}{v}</p>'


def cartao(n, ed=True, sizes='(max-width:700px) 78vw, 300px', nivel='h3', com_lead=False, cls=''):
    l = f'<p class="lead">{e(lead(n, 130))}</p>' if com_lead else ''
    return (f'<article class="cartao {cls}"><a href="{link(n)}" data-nota><span class="foto">{foto(n, sizes)}</span>'
            f'{meta(n, ed)}<{nivel}>{e(n["titulo"])}</{nivel}>{l}</a></article>')


def linha(n, ed=True, nivel='h3'):
    return (f'<article class="linha"><a href="{link(n)}" data-nota><span class="linha__t">{meta(n, ed)}<{nivel}>{e(n["titulo"])}</{nivel}></span>'
            f'<span class="foto">{foto(n, "110px")}</span></a></article>')


def fita(itens, rotulo, cls=''):
    return f'''<div class="fita {cls}" data-fita><div class="fita__trilho" tabindex="0" role="group" aria-label="{e(rotulo)}">{''.join(itens)}</div></div>'''


def setas():
    return (f'<div class="setas"><button type="button" class="bt-ic" data-ant aria-label="Voltar">{ic("ant")}</button>'
            f'<button type="button" class="bt-ic" data-prox aria-label="Avançar">{ic("prox")}</button></div>')


def cab(titulo, href='', texto='Ver tudo', com_setas=False, ident=''):
    l = f'<a class="fio-link" href="{href}">{texto}</a>' if href else ''
    i = f' id="{ident}"' if ident else ''
    return f'<header class="cab"><h2{i}>{e(titulo)}</h2><div class="cab__fim">{l}{setas() if com_setas else ""}</div></header>'


def mais_lidas():
    itens = [POR_ID[i] for i in D['capa']['mais_lidas'] if i in POR_ID][:5]
    li = ''.join(f'<li><a href="{link(n)}" data-nota><span class="pos" aria-hidden="true">{k}</span><span><strong>{e(n["titulo"])}</strong><small>{nome_ed(n)}</small></span></a></li>' for k, n in enumerate(itens, 1))
    return f'<section class="lidas" aria-labelledby="lidas-t"><h2 id="lidas-t">Mais lidas</h2><ol>{li}</ol></section>'


# ------------------------------------------------------------------ moldura
def ultimas():
    def fila(oculta=False):
        x = ''.join(f'<li><a href="{link(n)}"{" tabindex=-1" if oculta else ""}><span>{quando(n)}</span>{e(n["titulo"])}</a></li>' for n in N[:9])
        return f'<ul{" aria-hidden=true" if oculta else ""}>{x}</ul>'
    return f'''<div class="ultimas"><div class="wrap ultimas__linha"><strong>Últimas</strong><div class="correia correia--texto" data-correia>{fila()}{fila(True)}</div>
<button type="button" data-pausa-correia aria-pressed="false" aria-label="Pausar as últimas notícias">{ic('pausa', 'q-toca')}{ic('toca', 'q-para')}</button></div></div>'''


def topo(ativa=''):
    def item(i):
        cur = ' aria-current="page"' if i['id'] == ativa else ''
        return f'<li><a href="{u("editoria/" + i["id"] + "/")}"{cur}>{i["nome"]}</a></li>'
    li = ''.join(item(i) for i in D['editorias'])
    cv = ' aria-current="page"' if ativa == 'colunista' else ''
    ca = ' aria-current="page"' if ativa == 'anuncie' else ''
    return f'''<a class="pular" href="#conteudo">Pular para o conteúdo</a>
{ultimas()}
<header class="topo" data-topo><div class="wrap topo__linha">
  <a class="marca" href="{u()}" aria-label="Ney Lopes, ir para a capa"><img class="so-claro" src="{u('assets/img/logo-escuro.webp')}" alt="" width="617" height="299"><img class="so-escuro" src="{u('assets/img/logo-claro.webp')}" alt="" width="617" height="299"></a>
  <nav class="nav" id="nav" aria-label="Editorias"><ul data-menu>{li}<li><a href="{u('sobre-mim/')}"{cv}>A coluna</a></li></ul></nav>
  <div class="topo__fim">
    <button type="button" class="bt-ic" data-abre-busca aria-label="Buscar notícias">{ic('busca')}</button>
    <button type="button" class="bt-ic" data-tema aria-pressed="false" aria-label="Modo escuro">{ic('lua')}</button>
    <a class="bt bt--ouro" data-ima href="{u('anuncie/')}"{ca}>Anuncie</a>
    <button type="button" class="bt-ic menu-bt" data-menu-bt aria-expanded="false" aria-controls="nav" aria-label="Abrir menu">{ic('menu', 'q-toca')}{ic('fecha', 'q-para')}</button>
  </div>
</div></header>'''


def rodape(barra=True):
    eds = ''.join(f'<li><a href="{u("editoria/" + x["id"] + "/")}">{x["nome"]}</a></li>' for x in D['editorias'])
    bar = ''
    if barra:
        itens = ''.join(f'<div class="palco__item{" ativo" if i == 0 else ""}">{peca(p)}</div>' for i, p in enumerate(COM_BANNER))
        bar = f'''<aside class="barra" data-barra aria-label="Patrocinador" hidden><div class="barra__caixa" data-palco data-segundos="9" data-sorteio><div class="palco palco--banner">{itens}</div>
<button type="button" class="bt-ic" data-fecha-barra aria-label="Fechar anúncio">{ic('fecha')}</button></div></aside>'''
    return f'''<footer class="rodape"><div class="wrap rodape__linha">
  <div><img src="{u('assets/img/logo-claro.webp')}" alt="Ney Lopes" width="617" height="299" loading="lazy"><p>Notícias de Criciúma e do Sul de Santa Catarina.</p></div>
  <nav aria-label="Editorias no rodapé"><h2>Editorias</h2><ul class="duas">{eds}<li><a href="{u('noticias/')}">Todas as notícias</a></li></ul></nav>
  <nav aria-label="Institucional"><h2>A coluna</h2><ul><li><a href="{u('sobre-mim/')}">O colunista</a></li><li><a href="{u('anuncie/')}">Anuncie</a></li><li><a href="{DOM}politica-de-privacidade/">Privacidade</a></li><li><a href="{DOM}politica-de-cookies/">Cookies</a></li></ul></nav>
  <div><h2>Contato</h2><ul><li><a href="mailto:{S['email']}">{ic('carta')}{S['email']}</a></li><li><a href="{S['instagram']}" target="_blank" rel="noopener">{ic('insta')}@neylopesofic</a></li></ul></div>
</div><p class="wrap legal">© {HOJE[:4]} Ney Lopes. Todos os direitos reservados. <span>Site feito por Divina Digital.</span></p></footer>
{bar}
<dialog class="busca" id="busca" aria-label="Buscar notícias"><form method="dialog" class="busca__linha">{ic('busca')}<input type="search" id="busca-q" placeholder="Busque por nome, empresa ou assunto" autocomplete="off" aria-label="Buscar notícias" aria-controls="busca-r"><button class="bt-ic" aria-label="Fechar busca">{ic('fecha')}</button></form><p class="busca__info" role="status" id="busca-i"></p><div class="busca__r" id="busca-r"></div></dialog>
<div class="aviso" role="status" aria-live="polite" data-aviso></div>'''


def pagina(caminho, titulo, desc, corpo, ativa='', img='', canon='', ld=None, barra=True, cls='', tipo='website', preload=''):
    canon = canon or DOM + caminho
    img = img or 'assets/img/og.jpg'
    abs_img = ('https://divinadigital.github.io' + u(img)) if DEMO else DOM + img
    robots = '<meta name="robots" content="noindex, nofollow">' if DEMO else '<meta name="robots" content="index, follow, max-image-preview:large">'
    dados = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>' if ld else ''
    t = f'''<!DOCTYPE html>
<html lang="pt-BR" data-base="{B}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{canon}">
<meta property="og:site_name" content="Ney Lopes"><meta property="og:locale" content="pt_BR"><meta property="og:type" content="{tipo}">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{abs_img}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#14162e">
<link rel="icon" type="image/png" sizes="32x32" href="{u('assets/img/favicon-32.png')}"><link rel="apple-touch-icon" href="{u('assets/img/apple-touch-icon.png')}">
<link rel="preload" href="{u('assets/fonts/montserrat.woff2')}" as="font" type="font/woff2" crossorigin>{preload}
<script src="{u('assets/js/boot.js')}?v={VERSAO}"></script>
<link rel="stylesheet" href="{u('assets/css/site.css')}?v={VERSAO}">
<script src="{u('assets/js/site.js')}?v={VERSAO}" defer></script>
{dados}
</head>
<body class="{cls}">
{topo(ativa)}
<main id="conteudo">
{corpo}
</main>
{rodape(barra)}
</body>
</html>
'''
    arq = SAIDA / caminho
    if not caminho.endswith('.html'):
        arq = arq / 'index.html'
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(t, encoding='utf-8')


# ------------------------------------------------------------------ capa
def capa():
    dest = [POR_ID[i] for i in D['capa']['destaques'] if i in POR_ID] or N[:4]
    usados = {n['id'] for n in dest}

    def pega(ed, q):
        r = [n for n in N if n['editoria'] == ed and n['id'] not in usados][:q]
        usados.update(n['id'] for n in r)
        return r
    slides = ''.join(f'''<article class="palco__item manchete{' ativo' if i == 0 else ''}"><a href="{link(n)}" data-nota><span class="foto">{foto(n, '(max-width:1000px) 100vw, 820px', i == 0)}</span>
<span class="manchete__t">{meta(n)}<strong class="manchete__h" role="heading" aria-level="2">{e(n['titulo'])}</strong><span class="lead">{e(lead(n, 140))}</span></span></a></article>''' for i, n in enumerate(dest))
    pontos = ''.join(f'<button type="button" data-ir="{i}" aria-label="Destaque {i + 1} de {len(dest)}"{" aria-current=true" if i == 0 else ""}><i></i></button>' for i in range(len(dest)))
    lado = [n for n in N if n['id'] not in usados][:4]
    usados.update(n['id'] for n in lado)
    hero = f'''<section class="wrap abre" aria-label="Destaques">
  <h1 class="sr">Ney Lopes: notícias de Criciúma e do Sul de Santa Catarina</h1>
  <div class="abre__palco" data-palco data-segundos="7"><div class="palco palco--manchete">{slides}</div>
    <div class="pontos">{pontos}<button type="button" class="pontos__p" data-pausa aria-pressed="false" aria-label="Pausar a troca">{ic('pausa', 'q-toca')}{ic('toca', 'q-para')}</button></div></div>
  <div class="abre__lado">{''.join(linha(n, nivel='h2') for n in lado)}</div>
</section>'''

    soc = pega('sociedade', 7)
    s_soc = f'<section class="wrap secao" data-fita-caixa>{cab("Sociedade", u("editoria/sociedade/"), com_setas=True)}{fita([cartao(n, False) for n in soc], "Notícias de Sociedade")}</section>'

    neg = pega('negocios', 5)
    s_neg = f'''<section class="wrap secao com-lado"><div>{cab("Negócios", u("editoria/negocios/"))}
<div class="um-e-lista">{cartao(neg[0], False, '(max-width:1000px) 100vw, 460px', com_lead=True, cls='cartao--g')}<div class="lista">{''.join(linha(n, False) for n in neg[1:])}</div></div></div>
<div class="lado">{mais_lidas()}</div></section>'''

    vids = [n for n in N if n.get('video')][:10]
    s_vid = f'''<section class="videos" aria-labelledby="vid-t"><div class="wrap" data-fita-caixa>{cab("Em vídeo", com_setas=True, ident="vid-t")}
{fita([reel(n, i) for i, n in enumerate(vids)], "Vídeos da coluna", "fita--reels")}</div></section>'''

    tres = ''
    for ed in ('cidade', 'poder', 'esporte'):
        r = pega(ed, 4)
        if r:
            tres += f'<div>{cab(EDS[ed]["nome"], u("editoria/" + ed + "/"))}{cartao(r[0], False, "(max-width:700px) 100vw, 400px")}<ul class="titulos">' + ''.join(f'<li><a href="{link(n)}" data-nota>{e(n["titulo"])}</a>{tempo(n)}</li>' for n in r[1:]) + '</ul></div>'
    s_tres = f'<section class="wrap secao tres" aria-label="Cidade, política e esporte">{tres}</section>'

    bas = pega('bastidores', 6)
    s_bas = f'''<section class="wrap secao com-lado"><div data-fita-caixa>{cab("Bastidores", u("editoria/bastidores/"), com_setas=True)}{fita([cartao(n, False, com_lead=True) for n in bas], "Notícias de Bastidores")}</div>
<div class="lado">{quadrado()}</div></section>'''

    lut = pega('luto', 4)
    s_lut = f'<section class="wrap secao luto">{cab("Luto", u("editoria/luto/"))}<ul>' + ''.join(f'<li><a href="{link(n)}" data-nota>{e(n["titulo"])}</a>{tempo(n)}</li>' for n in lut) + '</ul></section>'

    corpo = master() + hero + vitrine() + s_soc + f'<div class="wrap">{faixa()}</div>' + s_neg + s_vid + s_tres + f'<div class="wrap">{faixa()}</div>' + s_bas + s_lut + convite()
    ld = {'@context': 'https://schema.org', '@type': 'NewsMediaOrganization', 'name': 'Ney Lopes', 'url': DOM, 'logo': DOM + 'assets/img/apple-touch-icon.png', 'sameAs': [S['instagram']], 'areaServed': 'Sul de Santa Catarina'}
    pagina('', 'Ney Lopes: notícias de Criciúma e do Sul de Santa Catarina', S['descricao'], corpo, ld=ld, cls='p-capa')


def reel(n, i):
    prev = VIDEOS / f"{n['id']}.mp4"
    v = f'<video muted loop playsinline preload="none" data-src="{u("assets/img/videos/" + prev.name)}" aria-hidden="true" tabindex="-1"></video>' if prev.exists() else ''
    return (f'<button type="button" class="reel" data-reel="{i}" data-video="{e(n["video"])}" data-poster="{u("assets/img/notas/" + n["capa"] + "-960.webp")}" data-titulo="{e(n["titulo"])}" data-link="{link(n)}">'
            f'<span class="foto">{foto(n, "(max-width:700px) 60vw, 250px")}{v}</span><span class="reel__p">{ic("toca")}</span><span class="reel__t"><small>{nome_ed(n)}</small>{e(n["titulo"])}</span></button>')


def convite():
    href, rot = contato('Olá! Quero saber como anunciar na coluna Ney Lopes.')
    return f'''<section class="convite"><div class="wrap convite__linha"><div><h2>Sua marca entre as notícias que Criciúma lê</h2><p>Banner no topo, dentro das matérias e na vitrine de apoiadores. Veja onde sua empresa aparece antes de fechar.</p></div>
<div class="convite__b"><a class="bt bt--ouro" data-ima href="{u('anuncie/')}">Ver os espaços {ic('seta')}</a><a class="bt bt--linha" href="{e(href)}">{rot}</a></div></div></section>'''


# ------------------------------------------------------------------ matéria
def materia(n, i):
    luto = n['editoria'] == 'luto'
    ed = nome_ed(n)
    pal = sum(len(p['x'].split()) for p in n['corpo'])
    mins = max(1, round(pal / 200))
    url = DOM + n['slug'] + '/'
    fs = n['fotos']
    itens = [f'''<figure class="galeria__i"><button type="button" data-amplia="{k}" aria-label="Ampliar foto {k + 1} de {len(fs)}"><img src="{u('assets/img/notas/' + f['f'] + '-960.webp')}" width="{f['dim'][0]}" height="{f['dim'][1]}" alt="Foto {k + 1} da matéria: {e(n['titulo'])}" {'fetchpriority="high"' if k == 0 else 'loading="lazy"'} decoding="async"></button></figure>''' for k, f in enumerate(fs)]
    if n.get('video'):
        poster = u('assets/img/notas/' + n['capa'] + '-960.webp') if n.get('capa') else ''
        midia_v = f'<div class="video"><video controls playsinline preload="none" poster="{poster}" src="{e(n["video"])}"></video></div>'
    else:
        midia_v = ''
    if n.get('embed'):
        midia_v += f'<div class="video video--e"><iframe src="{e(n["embed"])}" title="Vídeo da matéria" loading="lazy" allowfullscreen></iframe></div>'
    gal = ''
    if itens:
        ctrl = f'<div class="galeria__c">{setas()}<span class="conta" data-conta>1 de {len(itens)}</span></div>' if len(itens) > 1 else ''
        gal = f'<div class="galeria{" galeria--uma" if len(itens) == 1 else ""}" data-fita-caixa data-galeria>{fita(itens, "Fotos da matéria")}{ctrl}</div>'
    pars = []
    for k, p in enumerate(n['corpo']):
        x = e(p['x'])
        pars.append(f'<h2>{x}</h2>' if p['t'] == 'h' else f'<blockquote>{x}</blockquote>' if p['t'] == 'blockquote' else f'<p>{x}</p>')
    if not luto and len(pars) > 3:
        pars.insert(2, faixa('faixa--dentro'))
    rel = [m for m in N if m['editoria'] == n['editoria'] and m['id'] != n['id']][:3]
    prox = N[i + 1] if i + 1 < len(N) else N[0]
    zap = 'https://wa.me/?text=' + urllib.parse.quote(f"{n['titulo']} {url}")
    zap_b = f'<a class="bt bt--zap" href="{e(zap)}" target="_blank" rel="noopener">{ic("whats")}Enviar no WhatsApp</a>'
    lado = mais_lidas() + ('' if luto else quadrado())
    corpo = f'''<div class="progresso" aria-hidden="true"><i data-progresso></i></div>
{'' if luto else master()}
<article class="wrap materia{' materia--luto' if luto else ''}">
  <header class="materia__cab">
    <nav class="trilha" aria-label="Você está em"><a href="{u()}">Capa</a><a href="{u('editoria/' + n['editoria'] + '/')}">{ed}</a></nav>
    <h1>{e(n['titulo'])}</h1>
    <div class="assina"><img src="{u('assets/img/ney-rosto.webp')}" alt="" width="96" height="96"><p><strong>Ney Lopes</strong><span><time datetime="{n['data']}">{quando(n, True)}</time> · {mins} min de leitura</span></p>
      <div class="ferr" role="group" aria-label="Ferramentas de leitura"><button type="button" data-letra="-1" aria-label="Diminuir a letra">A<small>−</small></button><button type="button" data-letra="1" aria-label="Aumentar a letra">A<small>+</small></button><button type="button" data-copia="{url}" aria-label="Copiar o link">{ic('elo')}</button><a href="{e(zap)}" target="_blank" rel="noopener" aria-label="Enviar no WhatsApp">{ic('whats')}</a></div></div>
  </header>
  <div class="materia__c">
    {gal}{midia_v}
    <div class="texto" data-texto>{''.join(pars)}</div>
    <div class="partilha"><p>Gostou da matéria? Envie para alguém.</p>{zap_b}<button type="button" class="bt bt--linha" data-copia="{url}">{ic('elo')}Copiar o link</button></div>
    <a class="seguinte" href="{link(prox)}" data-nota><span class="foto">{foto(prox, '140px')}</span><span><small>Próxima notícia</small><strong>{e(prox['titulo'])}</strong></span>{ic('seta')}</a>
  </div>
  <div class="lado materia__l">{lado}</div>
</article>
<section class="wrap secao">{cab('Leia também', u('editoria/' + n['editoria'] + '/'), f'Mais de {ed}')}<div class="grade">{''.join(cartao(m, False, '(max-width:700px) 100vw, 400px') for m in rel)}</div></section>
<dialog class="lupa" id="lupa" aria-label="Foto ampliada"><button type="button" class="bt-ic" data-fecha aria-label="Fechar">{ic('fecha')}</button><img alt=""><div class="lupa__c">{setas()}<span class="conta"></span></div></dialog>'''
    img = f"assets/img/notas/{n['capa']}-960.webp" if n.get('capa') else ''
    ld = {'@context': 'https://schema.org', '@type': 'NewsArticle', 'headline': n['titulo'], 'datePublished': n['data'], 'dateModified': n['data'], 'mainEntityOfPage': url, 'articleSection': ed,
          'author': {'@type': 'Person', 'name': 'Ney Lopes', 'url': DOM + 'sobre-mim/'}, 'publisher': {'@type': 'NewsMediaOrganization', 'name': 'Ney Lopes', 'url': DOM}, 'image': [DOM + img] if img else []}
    pagina(n['slug'] + '/', n['titulo'] + ' | Ney Lopes', lead(n, 155), corpo, ativa=n['editoria'], img=img, ld=ld, barra=not luto, tipo='article', cls='p-materia')


# ------------------------------------------------------------------ listas
def editoria(x):
    l = [n for n in N if n['editoria'] == x['id']]
    luto = x['id'] == 'luto'
    a, b = l[1:7], l[7:]
    corpo = f'''{'' if luto else master()}<section class="wrap lista-p"><header class="lista-p__c"><h1 data-titulo>{x['nome']}</h1><p>{x['descricao']}</p></header>
<div class="com-lado"><div>{cartao(l[0], False, '(max-width:1000px) 100vw, 820px', 'h2', True, 'cartao--g cartao--deitado')}
<div class="grade grade--2">{''.join(cartao(n, False, '(max-width:700px) 100vw, 400px', 'h2') for n in a)}</div>
{'' if luto or not b else faixa()}
<div class="grade grade--2">{''.join(cartao(n, False, '(max-width:700px) 100vw, 400px', 'h2') for n in b)}</div></div>
<div class="lado">{mais_lidas()}{'' if luto else quadrado()}</div></div></section>'''
    pagina(f'editoria/{x["id"]}/', f'{x["nome"]}: notícias de Criciúma e região | Ney Lopes', x['descricao'], corpo, ativa=x['id'], barra=not luto)


def noticias():
    fil = '<button type="button" data-filtro="" aria-pressed="true">Todas</button>' + ''.join(f'<button type="button" data-filtro="{x["id"]}" aria-pressed="false">{x["nome"]}</button>' for x in D['editorias'])
    cs = ''.join(cartao(n, True, '(max-width:700px) 100vw, 300px', 'h2', cls=f'ed-{n["editoria"]}') for n in N)
    corpo = f'''{master()}<section class="wrap lista-p"><header class="lista-p__c"><h1 data-titulo>Todas as notícias</h1><div class="filtros" role="group" aria-label="Filtrar por editoria">{fil}</div></header>
<div class="grade grade--4" data-filtravel>{cs}</div></section>'''
    pagina('noticias/', 'Todas as notícias | Ney Lopes', 'As notícias mais recentes da coluna Ney Lopes, com filtro por editoria.', corpo)


# ------------------------------------------------------------------ anuncie
FORMATOS = [
    ('master', 'Banner master', 'O primeiro espaço da página, acima das manchetes. Aparece na capa, nas editorias e nas matérias, em rodízio com ordem sorteada a cada visita.', '1245 × 237 px'),
    ('meio', 'Entre as notícias', 'Faixa larga que aparece sozinha entre uma editoria e outra, no meio da leitura.', '1245 × 237 px'),
    ('materia', 'Dentro da matéria', 'Entra depois do segundo parágrafo, quando o leitor já está envolvido com o texto.', '1245 × 237 px'),
    ('quadrado', 'Quadrado lateral', 'Ao lado do conteúdo. No computador, acompanha a leitura da matéria.', '1080 × 1080 px'),
    ('vitrine', 'Vitrine de apoiadores', 'Faixa em movimento na capa com todas as marcas que apoiam a coluna.', '1080 × 1080 px'),
    ('barra', 'Barra do rodapé', 'Fica presa ao pé da tela durante a leitura. O leitor pode fechar quando quiser.', '1245 × 237 px'),
]


def anuncie():
    href, rot = contato('Olá! Quero anunciar na coluna Ney Lopes. Minha empresa é: ')
    abas = ''.join(f'<li><button type="button" data-formato="{f[0]}" aria-pressed="{"true" if i == 0 else "false"}"><strong>{f[1]}</strong><span>{f[2]}</span><small>Arte: {f[3]}</small></button></li>' for i, f in enumerate(FORMATOS))
    f1, f2, f3 = [n for n in N if n.get('capa')][:3]
    def sua(z, q=False):
        return f'<div class="sua{" sua--q" if q else ""}" data-zona="{z}"><span>Sua marca</span></div>'
    maq = f'''<div class="maquete" data-maquete aria-label="Prévia do site com a sua marca" role="img"><div class="maq__topo"><img src="{u('assets/img/logo-escuro.webp')}" alt="" width="617" height="299"><i></i><i></i><i></i><i></i></div>
{sua('master')}<div class="maq__abre"><div class="foto">{foto(f1, '420px')}</div><div><b></b><b></b><b></b><b></b></div></div>
<div class="maq__vit">{sua('vitrine', True)}<i></i><i></i><i></i><i></i><i></i></div>
<div class="maq__3"><div class="foto">{foto(f2, '200px')}</div><div class="foto">{foto(f3, '200px')}</div><div class="foto">{foto(f1, '200px')}</div></div>
{sua('meio')}
<div class="maq__mat"><div><b class="g"></b><b></b><b></b>{sua('materia')}<b></b><b></b><b class="c"></b></div>{sua('quadrado', True)}</div>
{sua('barra')}</div>'''
    marcas = ''.join(f'<li>{peca(p, "banner")}</li>' for p in COM_BANNER) + f'<li>{casa()}</li>'
    corpo = f'''<section class="an-abre"><div class="wrap an-abre__l"><div><h1 data-titulo>Sua marca ao lado das notícias de Criciúma</h1>
<p>Há 30 anos Ney Lopes conta o que acontece no Sul catarinense, no jornal, na TV e na internet. Anuncie para quem acompanha a coluna.</p>
<div class="convite__b"><a class="bt bt--ouro" data-ima href="{e(href)}">{rot}</a><a class="bt bt--linha" href="#espacos">Ver os espaços</a></div></div>
<dl class="fatos"><div><dt>anos de coluna no Sul catarinense</dt><dd data-conta-ate="30">30</dd></div><div><dt>notas publicadas desde maio de 2025</dt><dd data-conta-ate="960">960</dd></div><div><dt>marcas apoiam a coluna hoje</dt><dd data-conta-ate="{len(PAT)}">{len(PAT)}</dd></div></dl></div></section>
<section class="wrap secao an-esp" id="espacos"><header class="lista-p__c"><h2>Veja sua marca no site</h2><p>Escolha um espaço e envie sua arte para testar. A imagem fica só no seu navegador.</p></header>
<div class="an-esp__g"><ul class="formatos">{abas}</ul><div class="an-esp__m"><div class="testar"><label class="bt bt--linha">{ic('envia')}Testar minha arte<input type="file" accept="image/*" data-arte></label><label class="nome">ou escreva o nome<input type="text" maxlength="28" placeholder="Nome da empresa" data-nome></label></div>{maq}</div></div></section>
<section class="wrap secao">{cab('Quem já anuncia')}<ul class="marcas">{marcas}</ul></section>
<section class="convite"><div class="wrap convite__linha"><div><h2>Vamos colocar sua empresa na coluna?</h2><p>Conte qual é o seu negócio e o espaço que chamou sua atenção. A resposta vem com valores e datas disponíveis.</p></div><div class="convite__b"><a class="bt bt--ouro" data-ima href="{e(href)}">{rot}</a></div></div></section>'''
    pagina('anuncie/', 'Anuncie na coluna Ney Lopes | Criciúma e Sul de SC', 'Conheça os espaços de patrocínio da coluna Ney Lopes e veja como sua marca aparece no site.', corpo, ativa='anuncie', barra=False, cls='p-anuncie')


def colunista():
    corpo = f'''<section class="wrap colunista"><div class="foto"><img src="{u('assets/img/ney.webp')}" alt="Ney Lopes sentado num banco, sorrindo, de camisa preta e jeans" width="900" height="1299" fetchpriority="high"></div>
<div class="texto"><h1 data-titulo>Ney Lopes, 30 anos de coluna</h1>
<p>Empresário na área de mídia exterior há mais de 40 anos, Ney Lopes se tornou um dos colunistas mais lidos da região Sul de Santa Catarina. Passou por Jornal da Manhã, Jornal do Dia, Tribuna do Dia, Jornal A Tribuna e Tribuna de Notícias, por mais de 20 anos.</p>
<p>Nos últimos 10 anos, levou a coluna para o mundo digital. Hoje tem coluna diária no programa Balanço Geral, da NDTV Record Criciúma, e blog no portal ND Mais.</p>
<p>O estilo continua o mesmo: informação local contada de maneira leve, descontraída e irreverente.</p>
<div class="convite__b"><a class="bt bt--ouro" href="{u('noticias/')}">Ler as notícias {ic('seta')}</a><a class="bt bt--linha" href="{S['instagram']}" target="_blank" rel="noopener">{ic('insta')}Seguir no Instagram</a></div></div></section>{convite()}'''
    pagina('sobre-mim/', 'Ney Lopes, o colunista | 30 anos de coluna no Sul catarinense', 'Conheça Ney Lopes, colunista do Sul de Santa Catarina há 30 anos.', corpo, ativa='colunista', img='assets/img/ney.webp')


def erro404():
    corpo = f'''<section class="wrap lista-p erro"><header class="lista-p__c"><h1>Esta página não foi encontrada</h1><p>O endereço pode ter mudado. Busque pelo assunto ou veja as notícias mais recentes.</p><button type="button" class="bt bt--ouro" data-abre-busca>{ic('busca')}Buscar notícias</button></header>
<div class="grade">{''.join(cartao(n, True, '400px', 'h2') for n in N[:3])}</div></section>'''
    pagina('404.html', 'Página não encontrada | Ney Lopes', 'Página não encontrada.', corpo, barra=False)


def main():
    SAIDA.mkdir(exist_ok=True)
    capa()
    for i, n in enumerate(N):
        materia(n, i)
    for x in D['editorias']:
        if any(n['editoria'] == x['id'] for n in N):
            editoria(x)
    noticias(); anuncie(); colunista(); erro404()
    ind = [dict(t=n['titulo'], l=lead(n, 110), e=nome_ed(n), d=quando(n), s=n['slug'] + '/', f=f"assets/img/notas/{n['capa']}-480.webp" if n.get('capa') else '', x=' '.join(p['x'] for p in n['corpo'])[:1500]) for n in N]
    (SAIDA / 'busca.json').write_text(json.dumps(ind, ensure_ascii=False), encoding='utf-8')
    if DEMO:
        (SAIDA / 'robots.txt').write_text('User-agent: *\nDisallow: /\n', encoding='utf-8')
        (SAIDA / '.nojekyll').write_text('', encoding='utf-8')
        shutil.copytree(RAIZ / 'assets', SAIDA / 'assets', dirs_exist_ok=True)
    else:
        urls = [''] + ['noticias/', 'anuncie/', 'sobre-mim/'] + [f'editoria/{x["id"]}/' for x in D['editorias']] + [n['slug'] + '/' for n in N]
        (SAIDA / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{DOM}{x}</loc></url>' for x in urls) + '</urlset>\n', encoding='utf-8')
        (SAIDA / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {DOM}sitemap.xml\n', encoding='utf-8')
    print(f'Pronto: {len(N)} matérias, {len(PAT)} patrocinadores' + (' (demo)' if DEMO else ''))


if __name__ == '__main__':
    main()
