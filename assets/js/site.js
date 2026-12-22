/* Portal Ney Lopes · interações (JS puro).
   Ideias do React Bits e do Transitions.dev refeitas sem biblioteca: título palavra a palavra, contador, luz que segue o mouse,
   botão magnético, pílula do menu, aviso (toast). Movimento segundo Emil Kowalski: curto, ease-out, hover só com mouse. */
(function () {
  'use strict';
  var d = document, html = d.documentElement, base = html.getAttribute('data-base') || '/';
  var anima = html.classList.contains('js-anima');
  var mouse = matchMedia('(hover: hover) and (pointer: fine)').matches;
  function $(s, r) { return (r || d).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); }
  function guarda(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* sem armazenamento */ } }
  function le(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function evento(nome, extra) { window.dataLayer = window.dataLayer || []; window.dataLayer.push(Object.assign({ event: nome, pagina: location.pathname }, extra || {})); }

  /* ---------- anúncio com data para sair ---------- */
  var agora = new Date(), hoje = agora.getFullYear() + '-' + ('0' + (agora.getMonth() + 1)).slice(-2) + '-' + ('0' + agora.getDate()).slice(-2);
  $$('[data-ate]').forEach(function (p) {
    if (p.getAttribute('data-ate') >= hoje) return;
    (p.closest('.palco__item, .faixa, .quadrado, li') || p).remove();
  });

  /* ---------- aviso ---------- */
  var aviso = $('[data-aviso]'), tAviso;
  function avisa(t) { aviso.textContent = t; aviso.classList.add('mostra'); clearTimeout(tAviso); tAviso = setTimeout(function () { aviso.classList.remove('mostra'); }, 2400); }

  /* ---------- topo e progresso ---------- */
  var topo = $('[data-topo]'), prog = $('[data-progresso]'), materia = $('.materia__c'), barra = $('[data-barra]');
  var antes = 0, pedido = false, barraFechada = false;
  try { barraFechada = sessionStorage.getItem('nl_barra') === '1'; } catch (e) { /* segue */ }
  function aoRolar() {
    pedido = false;
    var y = scrollY;
    if (Math.abs(y - antes) > 6 || y < 300) { topo.classList.toggle('some', y > 420 && y > antes && !topo.contains(d.activeElement)); antes = y; }
    if (prog && materia) {
      var r = materia.getBoundingClientRect(), tot = r.height - innerHeight * 0.6;
      prog.style.transform = 'scaleX(' + Math.max(0, Math.min(1, (innerHeight * 0.3 - r.top) / Math.max(1, tot))) + ')';
    }
    if (barra && !barraFechada && barra.hidden && y > innerHeight * 1.4) {
      barra.hidden = false; barra.offsetWidth; barra.classList.add('mostra'); d.body.classList.add('com-barra');
    }
  }
  addEventListener('scroll', function () { if (!pedido) { pedido = true; requestAnimationFrame(aoRolar); } }, { passive: true });
  if (barra) $('[data-fecha-barra]').addEventListener('click', function () {
    barraFechada = true; barra.classList.remove('mostra'); d.body.classList.remove('com-barra');
    try { sessionStorage.setItem('nl_barra', '1'); } catch (e) { /* segue */ }
    setTimeout(function () { barra.hidden = true; }, 450);
  });

  /* ---------- menu, pílula e tema ---------- */
  var mb = $('[data-menu-bt]');
  function menu(abre) {
    html.classList.toggle('menu-aberto', abre); mb.setAttribute('aria-expanded', String(abre)); mb.setAttribute('aria-label', abre ? 'Fechar menu' : 'Abrir menu');
  }
  mb.addEventListener('click', function () { menu(!html.classList.contains('menu-aberto')); });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && html.classList.contains('menu-aberto')) { menu(false); mb.focus(); } });
  d.addEventListener('click', function (e) { if (html.classList.contains('menu-aberto') && !e.target.closest('.nav, [data-menu-bt]')) menu(false); });
  var lista = $('[data-menu]');
  if (lista && mouse) {
    var pil = d.createElement('span'); pil.className = 'pilula'; lista.appendChild(pil);
    $$('a', lista).forEach(function (a) {
      a.addEventListener('mouseenter', function () { pil.style.width = a.offsetWidth + 'px'; pil.style.transform = 'translateX(' + a.offsetLeft + 'px)'; pil.style.opacity = '1'; });
    });
    lista.addEventListener('mouseleave', function () { pil.style.opacity = '0'; });
  }
  var tema = $('[data-tema][aria-pressed]');
  function pintaTema() { tema.setAttribute('aria-pressed', String(html.getAttribute('data-tema') === 'escuro')); }
  pintaTema();
  tema.addEventListener('click', function () {
    var esc = html.getAttribute('data-tema') !== 'escuro';
    function troca() { if (esc) html.setAttribute('data-tema', 'escuro'); else html.removeAttribute('data-tema'); pintaTema(); }
    guarda('nl_tema', esc ? 'escuro' : 'claro');
    if (d.startViewTransition && anima) d.startViewTransition(troca); else troca();
  });

  /* ---------- faixas contínuas ---------- */
  $$('[data-correia]').forEach(function (c) {
    var ul = $('ul', c); c.style.setProperty('--dur', Math.round(ul.scrollWidth / (c.classList.contains('correia--texto') ? 55 : 45)) + 's');
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { c.classList.toggle('fora', !es[0].isIntersecting); }).observe(c);
  });
  var pc = $('[data-pausa-correia]');
  pc.addEventListener('click', function () {
    var p = $('.ultimas .correia').classList.toggle('parada'); pc.setAttribute('aria-pressed', String(p)); pc.setAttribute('aria-label', p ? 'Continuar as últimas notícias' : 'Pausar as últimas notícias');
  });

  /* ---------- palco: destaques e patrocinadores em rodízio ---------- */
  $$('[data-palco]').forEach(function (p) {
    var itens = $$('.palco__item', p), pontos = $$('[data-ir]', p), tempo = $('[data-tempo]', p), conta = $('[data-conta]', p), pausa = $('[data-pausa]', p);
    if (itens.length < 2) return;
    var dur = (+p.getAttribute('data-segundos') || 7) * 1000, i = 0, passou = 0, ult = 0, parado = !anima, sobre = false, visivel = true, banner = !!$('.palco--banner', p);
    function mostra(k, seco) {
      k = (k + itens.length) % itens.length;
      if (k !== i) {
        itens.forEach(function (x) { x.classList.remove('saindo'); });
        if (banner && !seco) itens[i].classList.add('saindo');
        itens[i].classList.remove('ativo'); i = k; itens[i].classList.add('ativo');
        if (banner && !seco) { var velho = $('.saindo', p); setTimeout(function () { if (velho) velho.classList.remove('saindo'); }, 720); }
      }
      // a próxima arte já fica baixada
      [i, (i + 1) % itens.length].forEach(function (n) { var im = $('img', itens[n]); if (im) im.loading = 'eager'; });
      passou = 0; if (conta) conta.textContent = (i + 1) + ' de ' + itens.length;
      pontos.forEach(function (b, n) { if (n === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); $('i', b).style.setProperty('--p', n < i ? '100%' : n === i && parado ? '100%' : '0%'); });
      if (visivel) ve(itens[i]);
    }
    function ve(x) { var b = $('[data-banner]', x); if (b && !b._visto) { b._visto = true; evento('banner_visto', { patrocinador: b.getAttribute('data-banner') }); } }
    function quadro(t) {
      var dt = ult ? Math.min(100, t - ult) : 0; ult = t;
      if (!parado && !sobre && visivel && !d.hidden && !p.closest('[hidden]')) {
        passou += dt; var f = Math.min(1, passou / dur);
        if (tempo) tempo.style.transform = 'scaleX(' + f + ')';
        if (pontos[i]) $('i', pontos[i]).style.setProperty('--p', f * 100 + '%');
        if (f >= 1) mostra(i + 1);
      }
      requestAnimationFrame(quadro);
    }
    // ordem justa: cada visita começa num patrocinador diferente
    p.classList.add('seco'); requestAnimationFrame(function () { requestAnimationFrame(function () { p.classList.remove('seco'); }); });
    if (p.hasAttribute('data-sorteio')) mostra(Math.floor(Math.random() * (itens.length - ($('.peca--casa', p) ? 1 : 0))), true); else mostra(0, true);
    var a = $('[data-ant]', p), n = $('[data-prox]', p);
    if (a) a.addEventListener('click', function () { mostra(i - 1); });
    if (n) n.addEventListener('click', function () { mostra(i + 1); });
    pontos.forEach(function (b, k) { b.addEventListener('click', function () { mostra(k); }); });
    function pintaPausa() { if (pausa) { pausa.setAttribute('aria-pressed', String(parado)); pausa.setAttribute('aria-label', parado ? 'Continuar a troca' : 'Pausar a troca'); } }
    pintaPausa();
    if (pausa) pausa.addEventListener('click', function () { parado = !parado; pintaPausa(); });
    var palco = $('.palco', p);
    if (mouse) { palco.addEventListener('mouseenter', function () { sobre = true; }); palco.addEventListener('mouseleave', function () { sobre = false; }); }
    p.addEventListener('focusin', function (e) { if (e.target.matches(':focus-visible')) sobre = true; });
    p.addEventListener('focusout', function () { sobre = false; });
    var x0 = null, y0 = 0;
    palco.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
    palco.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.4) mostra(i + (dx < 0 ? 1 : -1));
    }, { passive: true });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visivel = es[0].isIntersecting; if (visivel) ve(itens[i]); }, { threshold: 0.4 }).observe(palco);
    requestAnimationFrame(quadro);
  });

  /* ---------- fita: carrossel de arrastar ---------- */
  $$('[data-fita-caixa]').forEach(function (c) {
    var t = $('.fita__trilho', c), a = $('[data-ant]', c), n = $('[data-prox]', c), conta = $('[data-conta]', c); if (!t) return;
    function passo() { var f = t.children[0], g = parseFloat(getComputedStyle(t).columnGap) || 0; var w = f.getBoundingClientRect().width + g; return w * Math.max(1, Math.floor((t.clientWidth + g) / w)); }
    function vai(s) { t.scrollBy({ left: s * passo(), behavior: anima ? 'smooth' : 'auto' }); }
    function estado() {
      if (a) a.disabled = t.scrollLeft < 8;
      if (n) n.disabled = t.scrollLeft > t.scrollWidth - t.clientWidth - 8;
      if (conta) conta.textContent = (Math.round(t.scrollLeft / t.clientWidth) + 1) + ' de ' + t.children.length;
    }
    if (a) { a.addEventListener('click', function () { vai(-1); }); n.addEventListener('click', function () { vai(1); }); }
    t.addEventListener('scroll', estado, { passive: true }); addEventListener('resize', estado); estado();
    t.addEventListener('keydown', function (e) { if (e.target !== t) return; if (e.key === 'ArrowRight') { e.preventDefault(); vai(1); } if (e.key === 'ArrowLeft') { e.preventDefault(); vai(-1); } });
    if (!mouse) return;
    var x0 = null, s0 = 0, moveu = false;
    t.addEventListener('dragstart', function (e) { e.preventDefault(); });
    t.addEventListener('mousedown', function (e) { if (e.button === 0) { x0 = e.clientX; s0 = t.scrollLeft; moveu = false; } });
    addEventListener('mousemove', function (e) {
      if (x0 === null) return;
      if (Math.abs(e.clientX - x0) > 6) { moveu = true; t.classList.add('arrasta'); }
      if (moveu) t.scrollLeft = s0 - (e.clientX - x0);
    });
    addEventListener('mouseup', function (e) {
      if (x0 === null) return;
      var dx = e.clientX - x0; x0 = null;
      if (!moveu) return;
      var f = t.children[0].getBoundingClientRect().width + (parseFloat(getComputedStyle(t).columnGap) || 0);
      var alvo = (dx < 0 ? Math.ceil((t.scrollLeft - f * 0.15) / f) : Math.floor((t.scrollLeft + f * 0.15) / f)) * f;
      t.scrollTo({ left: alvo, behavior: 'smooth' });
      setTimeout(function () { t.classList.remove('arrasta'); }, 380);
    });
    t.addEventListener('click', function (e) { if (moveu) { e.preventDefault(); e.stopPropagation(); moveu = false; } }, true);
  });

  /* ---------- foto do cartão vira a foto da matéria ---------- */
  d.addEventListener('click', function (e) {
    var a = e.target.closest('a[data-nota]'); if (!a || e.ctrlKey || e.metaKey) return;
    $$('[style*="view-transition-name"]').forEach(function (x) { x.style.viewTransitionName = ''; });
    var im = $('.foto img', a), g = $('.galeria__i:first-child img');
    if (g) g.style.viewTransitionName = 'none';
    if (im) im.style.viewTransitionName = 'foto';
  });
  addEventListener('pageshow', function (e) { if (e.persisted) $$('.foto img').forEach(function (x) { x.style.viewTransitionName = ''; }); });

  /* ---------- cliques em patrocinador ---------- */
  d.addEventListener('click', function (e) { var b = e.target.closest('a[data-banner], a[data-copia]'); if (b && b.classList.contains('peca')) evento('banner_clique', { patrocinador: b.getAttribute('data-banner') || b.getAttribute('data-copia') }); });

  /* ---------- letra, copiar ---------- */
  var nivel = parseInt(le('nl_letra') || '0', 10) || 0, letras = $$('[data-letra]');
  function letra() {
    if (nivel) html.style.setProperty('--fs', String(1 + nivel * 0.125)); else html.style.removeProperty('--fs');
    letras.forEach(function (b) { b.disabled = +b.getAttribute('data-letra') > 0 ? nivel >= 4 : nivel <= -1; });
  }
  letras.forEach(function (b) { b.addEventListener('click', function () { nivel = Math.max(-1, Math.min(4, nivel + +b.getAttribute('data-letra'))); guarda('nl_letra', String(nivel)); letra(); }); });
  if (letras.length) letra();
  $$('button[data-copia]').forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.getAttribute('data-copia');
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { avisa('Link copiado'); }, function () { avisa('Não foi possível copiar'); }); else avisa('Não foi possível copiar');
    });
  });

  /* ---------- foto ampliada ---------- */
  var lupa = $('#lupa');
  if (lupa) {
    var fotos = $$('[data-amplia] img'), li = $('img', lupa), lc = $('.conta', lupa), k = 0;
    var poe = function (n) { k = (n + fotos.length) % fotos.length; li.src = fotos[k].currentSrc || fotos[k].src; li.alt = fotos[k].alt; lc.textContent = (k + 1) + ' de ' + fotos.length; };
    $$('[data-amplia]').forEach(function (b, n) { b.addEventListener('click', function () { poe(n); lupa.showModal(); }); });
    $('[data-ant]', lupa).addEventListener('click', function () { poe(k - 1); });
    $('[data-prox]', lupa).addEventListener('click', function () { poe(k + 1); });
    $('.lupa__c', lupa).style.display = fotos.length > 1 ? '' : 'none';
    $('[data-fecha]', lupa).addEventListener('click', function () { lupa.close(); });
    lupa.addEventListener('click', function (e) { if (e.target === lupa || e.target === li) lupa.close(); });
    lupa.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') poe(k + 1); if (e.key === 'ArrowLeft') poe(k - 1); });
  }

  /* ---------- vídeos: prévia no cartão e tela cheia estilo Reels ---------- */
  var reels = $$('[data-reel]');
  if (reels.length) {
    if (anima && 'IntersectionObserver' in window && !(navigator.connection && navigator.connection.saveData)) {
      var ov = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          var v = e.target;
          if (e.isIntersecting) {
            if (!v.src) { v.src = v.getAttribute('data-src'); v.addEventListener('playing', function () { v.classList.add('on'); }, { once: true }); }
            var r = v.play(); if (r) r.catch(function () { /* o celular pode bloquear; fica a foto */ });
          } else v.pause();
        });
      }, { threshold: 0.6 });
      $$('.reel video').forEach(function (v) { ov.observe(v); });
    }
    var dlg = null;
    var cria = function () {
      dlg = d.createElement('dialog'); dlg.className = 'assiste'; dlg.setAttribute('aria-label', 'Vídeos da coluna');
      var seta = $('[data-ant]').innerHTML, prox = $('[data-prox]').innerHTML, fecha = $('#busca .bt-ic').innerHTML;
      dlg.innerHTML = '<div class="assiste__trilho"></div><button type="button" class="bt-ic" data-fecha aria-label="Fechar vídeos">' + fecha + '</button><button type="button" class="bt-ic" data-sobe aria-label="Vídeo anterior">' + seta + '</button><button type="button" class="bt-ic" data-desce aria-label="Próximo vídeo">' + prox + '</button>';
      var tr = $('.assiste__trilho', dlg);
      reels.forEach(function (r) {
        var s = d.createElement('section'); s.className = 'assiste__i';
        var v = d.createElement('video'); v.controls = true; v.playsInline = true; v.preload = 'none'; v.poster = r.getAttribute('data-poster'); v.setAttribute('data-src', r.getAttribute('data-video'));
        var t = d.createElement('div'); t.className = 'assiste__t'; t.innerHTML = '<div><strong></strong><a>Ler a matéria</a></div>';
        $('strong', t).textContent = r.getAttribute('data-titulo'); $('a', t).href = r.getAttribute('data-link');
        v.addEventListener('play', function () { t.style.opacity = '0'; t.style.transition = 'opacity .4s 2s'; }); v.addEventListener('pause', function () { t.style.transition = 'opacity .2s'; t.style.opacity = '1'; });
        s.appendChild(v); s.appendChild(t); tr.appendChild(s);
      });
      d.body.appendChild(dlg);
      $$('.assiste__i', dlg).forEach(function (s) { obs.observe(s); });
      function anda(s) { tr.scrollBy({ top: s * tr.clientHeight, behavior: anima ? 'smooth' : 'auto' }); }
      $('[data-sobe]', dlg).addEventListener('click', function () { anda(-1); });
      $('[data-desce]', dlg).addEventListener('click', function () { anda(1); });
      $('[data-fecha]', dlg).addEventListener('click', function () { dlg.close(); });
      dlg.addEventListener('close', function () { $$('video', dlg).forEach(function (v) { v.pause(); }); });
      dlg.addEventListener('keydown', function (e) { if (e.key === 'ArrowDown') { e.preventDefault(); anda(1); } if (e.key === 'ArrowUp') { e.preventDefault(); anda(-1); } });
    };
    var obs = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = $('video', e.target);
        if (e.isIntersecting && dlg && dlg.open) { if (!v.src) v.src = v.getAttribute('data-src'); var r = v.play(); if (r) r.catch(function () { /* espera o toque */ }); } else v.pause();
      });
    }, { threshold: 0.6 });
    reels.forEach(function (r, n) {
      r.addEventListener('click', function () {
        if (!dlg) cria();
        dlg.showModal(); var s = $$('.assiste__i', dlg)[n]; $('.assiste__trilho', dlg).scrollTop = s.offsetTop;
        evento('video_aberto', { titulo: r.getAttribute('data-titulo') });
      });
    });
  }

  /* ---------- busca ---------- */
  var busca = $('#busca'), q = $('#busca-q'), res = $('#busca-r'), info = $('#busca-i'), dados = null;
  function limpo(t) { return t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }
  function esc(t) { var s = d.createElement('span'); s.textContent = t; return s.innerHTML; }
  function marca(t, termos) {
    var l = limpo(t), cortes = [];
    if (l.length !== t.length) return esc(t);
    termos.forEach(function (x) { var p = l.indexOf(x); if (p >= 0) cortes.push([p, p + x.length]); });
    cortes.sort(function (a, b) { return a[0] - b[0]; });
    var o = '', f = 0; cortes.forEach(function (c) { if (c[0] < f) return; o += esc(t.slice(f, c[0])) + '<mark>' + esc(t.slice(c[0], c[1])) + '</mark>'; f = c[1]; });
    return o + esc(t.slice(f));
  }
  function procura() {
    if (!dados) return;
    var termos = limpo(q.value).split(/\s+/).filter(function (x) { return x.length > 1; }), l;
    if (!termos.length) { l = dados.slice(0, 5); info.textContent = 'Notícias mais recentes'; }
    else {
      l = dados.map(function (n) {
        var pt = 0, ok = termos.every(function (x) { var a = n._t.indexOf(x) >= 0, b = n._x.indexOf(x) >= 0; pt += a ? 3 : b ? 1 : 0; return a || b; });
        return ok ? { n: n, p: pt } : null;
      }).filter(Boolean).sort(function (a, b) { return b.p - a.p; }).map(function (r) { return r.n; });
      info.textContent = l.length ? l.length + (l.length === 1 ? ' notícia encontrada' : ' notícias encontradas') : 'Nada encontrado. Tente outro nome ou uma palavra mais curta.';
      l = l.slice(0, 12);
    }
    res.innerHTML = l.map(function (n) { return '<a href="' + base + n.s + '">' + (n.f ? '<img src="' + base + n.f + '" alt="" width="84" height="60" loading="lazy">' : '<span></span>') + '<span><strong>' + marca(n.t, termos) + '</strong><small>' + esc(n.e) + ', ' + esc(n.d) + '</small></span></a>'; }).join('');
  }
  function abreBusca() {
    menu(false); busca.showModal(); q.focus(); q.select();
    if (dados) return procura();
    info.textContent = 'Carregando notícias';
    fetch(base + 'busca.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { dados = j; j.forEach(function (n) { n._t = limpo(n.t + ' ' + n.e); n._x = limpo(n.l + ' ' + n.x); }); procura(); })
      .catch(function () { info.textContent = 'A busca não carregou. Verifique a conexão e abra de novo.'; });
  }
  $$('[data-abre-busca]').forEach(function (b) { b.addEventListener('click', abreBusca); });
  q.addEventListener('input', procura);
  q.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); var a = $('a', res); if (a && q.value.trim()) a.click(); } if (e.key === 'ArrowDown') { var b = $('a', res); if (b) { e.preventDefault(); b.focus(); } } });
  res.addEventListener('keydown', function (e) {
    var a = d.activeElement; if (e.key === 'ArrowDown' && a.nextElementSibling) { e.preventDefault(); a.nextElementSibling.focus(); }
    if (e.key === 'ArrowUp') { e.preventDefault(); (a.previousElementSibling || q).focus(); }
  });
  busca.addEventListener('click', function (e) { if (e.target === busca) busca.close(); });
  d.addEventListener('keydown', function (e) { if (e.key === '/' && !/input|textarea/i.test(d.activeElement.tagName) && !$('dialog[open]')) { e.preventDefault(); abreBusca(); } });

  /* ---------- filtro por editoria ---------- */
  var filtros = $$('[data-filtro]');
  filtros.forEach(function (b) {
    b.addEventListener('click', function () {
      function aplica() {
        filtros.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        $$('[data-filtravel] > *').forEach(function (c) { c.hidden = !!b.getAttribute('data-filtro') && !c.classList.contains('ed-' + b.getAttribute('data-filtro')); c.classList.add('visto'); });
      }
      if (d.startViewTransition && anima) d.startViewTransition(aplica); else aplica();
    });
  });

  /* ---------- anuncie: prévia da marca ---------- */
  var maq = $('[data-maquete]');
  if (maq) {
    var zonas = $$('.sua', maq), fmts = $$('[data-formato]'), zAtual = 'master', arte = '';
    var pinta = function () {
      zonas.forEach(function (z) {
        var on = z.getAttribute('data-zona') === zAtual; z.classList.toggle('on', on);
        z.classList.toggle('arte', on && !!arte); z.style.backgroundImage = on && arte ? 'url(' + arte + ')' : '';
      });
      fmts.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-formato') === zAtual)); });
    };
    fmts.forEach(function (b) { b.addEventListener('click', function () { zAtual = b.getAttribute('data-formato'); pinta(); if (innerWidth <= 1000) $('.sua.on', maq).scrollIntoView({ block: 'center', behavior: anima ? 'smooth' : 'auto' }); }); });
    $('[data-nome]').addEventListener('input', function (e) { arte = ''; var t = e.target.value.trim() || 'Sua marca'; zonas.forEach(function (z) { $('span', z).textContent = t; }); pinta(); });
    $('[data-arte]').addEventListener('change', function (e) {
      var f = e.target.files[0]; if (!f) return;
      if (!/^image\//.test(f.type)) { avisa('Escolha um arquivo de imagem'); return; }
      if (arte) URL.revokeObjectURL(arte); arte = URL.createObjectURL(f); pinta(); avisa('Sua arte está na prévia');
    });
    pinta();
  }

  /* ---------- movimento de entrada ---------- */
  if (anima) {
    var h = $('h1[data-titulo]');
    if (h) {
      var pal = h.textContent.trim().split(/\s+/); h.setAttribute('aria-label', h.textContent.trim());
      h.innerHTML = pal.map(function (w, n) { return '<span class="pal" aria-hidden="true"><span style="--k:' + n + '">' + esc(w) + '</span></span>'; }).join(' ');
    }
    var alvos = $$('.secao .fita__trilho > *, .grade > *, .tres > *, .um-e-lista > *, .luto li, .marcas li, .lidas, .faixa:not(.faixa--dentro), .videos .fita__trilho > *, .quadrado').filter(function (x) { return x.getBoundingClientRect().top > innerHeight; });
    alvos.forEach(function (x) { x.setAttribute('data-entra', ''); x.style.setProperty('--at', Math.min(Array.prototype.indexOf.call(x.parentNode.children, x) % 5, 4) * 0.055 + 's'); });
    var oe = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting || e.boundingClientRect.top < 0) { e.target.classList.add('visto'); oe.unobserve(e.target); } }); }, { rootMargin: '0px 9999px -6% 9999px', threshold: 0 });
    alvos.forEach(function (x) { oe.observe(x); });

    $$('[data-conta-ate]').forEach(function (x) {
      var fim = +x.getAttribute('data-conta-ate');
      new IntersectionObserver(function (es, o) {
        if (!es[0].isIntersecting) return; o.disconnect(); var t0 = 0;
        requestAnimationFrame(function f(t) { t0 = t0 || t; var p = Math.min(1, (t - t0) / 1100); x.textContent = Math.round(fim * (1 - Math.pow(1 - p, 4))); if (p < 1) requestAnimationFrame(f); });
      }).observe(x);
    });
    if (mouse) {
      $$('[data-ima]').forEach(function (b) {
        b.addEventListener('mousemove', function (e) { var r = b.getBoundingClientRect(); b.style.transform = 'translate(' + (e.clientX - r.left - r.width / 2) * 0.14 + 'px,' + (e.clientY - r.top - r.height / 2) * 0.22 + 'px)'; });
        b.addEventListener('mouseleave', function () { b.style.transform = ''; });
      });
      $$('.convite').forEach(function (c) { c.addEventListener('mousemove', function (e) { var r = c.getBoundingClientRect(); c.style.setProperty('--mx', e.clientX - r.left + 'px'); c.style.setProperty('--my', e.clientY - r.top + 'px'); }); });
    }
  }
  html.classList.add('js-pronto'); aoRolar();
})();
