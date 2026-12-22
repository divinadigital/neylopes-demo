/* O Giro: as notícias mais recentes em tela cheia, num carrossel que gira em 3D.
   Também cuida da abertura (assinatura escrita) e da linha do tempo da página do Ney. JS puro. */
(function () {
  'use strict';
  var d = document, html = d.documentElement, base = html.getAttribute('data-base') || '/';
  var anima = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $(s, r) { return (r || d).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); }
  function esc(t) { var s = d.createElement('span'); s.textContent = t == null ? '' : t; return s.innerHTML.replace(/"/g, '&quot;'); }
  function evento(nome, x) { window.dataLayer = window.dataLayer || []; window.dataLayer.push(Object.assign({ event: nome, pagina: location.pathname }, x || {})); }
  function svg(p) { return '<svg class="ic" viewBox="0 0 20 20" aria-hidden="true">' + p + '</svg>'; }
  var I = {
    ant: svg('<path d="M12 4.5 6.5 10l5.5 5.5"/>'), prox: svg('<path d="M8 4.5 13.5 10 8 15.5"/>'), fecha: svg('<path d="m5 5 10 10M15 5 5 15"/>'),
    pausa: svg('<path d="M7 5v10M13 5v10"/>'), toca: svg('<path d="M7 4.5v11l8.5-5.5z" fill="currentColor"/>'), seta: svg('<path d="M4 10h11.5M11 5.5l4.5 4.5-4.5 4.5"/>')
  };

  /* ---------- abertura: a assinatura pousa no logotipo do topo ---------- */
  var ab = $('[data-abertura]');
  if (ab && html.classList.contains('abre')) {
    var saiu = false, s = $('.assinatura', ab), marca = $('.marca img.so-claro'), escuro = html.getAttribute('data-tema') === 'escuro';
    if (escuro) marca = $('.marca img.so-escuro');
    var fimEscrita = (parseFloat(s.style.getPropertyValue('--fim')) || 2.4) * 1000 + 420;
    var comecou = performance.now();
    try { var an = $('.tr', s).getAnimations()[0]; if (an && an.currentTime != null) comecou -= +an.currentTime; } catch (e) { /* sem a API, conta daqui */ }
    var sai = function (rapido) {
      if (saiu) return; saiu = true; ab.classList.add('pronta');
      var a = s.getBoundingClientRect(), b = marca.getBoundingClientRect();
      if (!rapido && b.width) {
        s.style.transform = 'translate(' + (b.left - a.left) + 'px,' + (b.top - a.top) + 'px) scale(' + b.width / a.width + ')';
        if (!escuro) ab.classList.add('clara');
        marca.style.visibility = 'hidden';
      }
      ab.classList.add('sai');
      setTimeout(function () { marca.style.visibility = ''; html.classList.remove('abre'); ab.remove(); }, rapido ? 260 : 820);
    };
    setTimeout(function () { sai(false); }, Math.max(0, fimEscrita - (performance.now() - comecou)));
    ab.addEventListener('click', function () { sai(true); });
    addEventListener('keydown', function () { sai(true); }, { once: true });
  } else if (ab) ab.remove();

  /* ---------- página do Ney: a linha do tempo se preenche ao rolar ---------- */
  var tj = $('[data-trajeto]');
  if (tj) {
    var ol = $('.etapas', tj), fio = $('.etapas__fio i', tj), ets = $$('.etapas > li:not(.etapas__fio)', tj), ped = false;
    var enche = function () {
      ped = false; var r = ol.getBoundingClientRect(), y = innerHeight * 0.62;
      fio.style.transform = 'scaleY(' + Math.max(0, Math.min(1, (y - r.top) / r.height)) + ')';
      ets.forEach(function (x) { if (x.getBoundingClientRect().top < y - 6) x.classList.add('on'); });
    };
    addEventListener('scroll', function () { if (!ped) { ped = true; requestAnimationFrame(enche); } }, { passive: true }); addEventListener('resize', enche); enche();
  }
  var ney = $('[data-ney]');
  if (ney && anima && matchMedia('(hover: hover) and (pointer: fine)').matches) ney.addEventListener('mousemove', function (e) {
    ney.style.setProperty('--px', (e.clientX / innerWidth - 0.5).toFixed(3)); ney.style.setProperty('--py', (e.clientY / innerHeight - 0.5).toFixed(3));
  });

  /* ---------- notícias já vistas: o anel perde a cor ---------- */
  var vistas = [];
  try { vistas = JSON.parse(localStorage.getItem('nl_giro') || '[]'); } catch (e) { vistas = []; }
  function pintaVistas() { $$('[data-giro]').forEach(function (b) { b.classList.toggle('vista', vistas.indexOf(+b.getAttribute('data-giro')) >= 0); }); }
  function viu(id) {
    if (vistas.indexOf(id) < 0) { vistas.push(id); vistas = vistas.slice(-60); try { localStorage.setItem('nl_giro', JSON.stringify(vistas)); } catch (e) { /* segue */ } }
    pintaVistas();
  }
  pintaVistas();

  /* ---------- o Giro ---------- */
  var dlg, palco, cs = [], barras = [], i = 0, dur = 8000, passou = 0, ult = 0, parado = !anima, segura = false, rodando = false, empurrou = false, pedido = null, totalN = 0, fundoA = 0;

  function busca() {
    return pedido || (pedido = fetch(base + 'giro.json').then(function (r) { if (!r.ok) throw new Error('giro'); return r.json(); }).catch(function (e) { pedido = null; throw e; }));
  }
  function fotoNota(n) { var b = base + 'assets/img/notas/' + n.f; return '<img src="' + b + '-960.webp" alt="" style="object-position:' + esc(n.p) + '" draggable="false" loading="lazy" decoding="async">'; }
  function cartaoNota(n) {
    return '<article class="gc" data-id="' + n.i + '" data-seg="8" data-fundo="' + esc(n.f) + '"><div class="gc__foto">' + fotoNota(n) +
      (n.v ? '<video muted loop playsinline preload="none" data-src="' + base + 'assets/img/videos/' + n.v + '" tabindex="-1"></video>' : '') + '</div>' +
      '<div class="gc__t"><p class="gc__m"><b>' + esc(n.e) + '</b><span>' + esc(n.d) + '</span></p><h2>' + esc(n.t) + '</h2><p class="gc__l">' + esc(n.l) + '</p><a class="bt bt--ouro" href="' + base + n.s + '">Ler a notícia ' + I.seta + '</a></div></article>';
  }
  function cartaoApoio(p) {
    var arte = p.k ? '<a href="' + esc(p.k) + '" target="_blank" rel="sponsored noopener" class="gc__arte" data-giro-apoio="' + esc(p.i) + '">' + p.q + '</a>' : '<div class="gc__arte">' + p.q + '</div>';
    return '<article class="gc gc--apoio" data-seg="6" data-apoio="' + esc(p.i) + '"><p class="gc__m"><b>Patrocinador</b><span>' + esc(p.n) + '</span></p>' + arte + '</article>';
  }
  function cartaoFim() {
    return '<article class="gc gc--fim" data-seg="0"><h2>Você está em dia.</h2><p class="gc__l">Foram ' + totalN + ' notícias. O restante da coluna está nas editorias.</p><div class="convite__b"><button type="button" class="bt bt--ouro" data-g-volta>Ver de novo</button><a class="bt bt--linha" href="' + base + 'noticias/">Todas as notícias</a></div></article>';
  }
  function monta(j) {
    var h = new Date(), hoje = h.getFullYear() + '-' + ('0' + (h.getMonth() + 1)).slice(-2) + '-' + ('0' + h.getDate()).slice(-2);
    var ap = j.apoio.filter(function (p) { return !p.a || p.a >= hoje; }), k = Math.floor(Math.random() * Math.max(1, ap.length)), x = '';
    totalN = j.notas.length;
    j.notas.forEach(function (n, q) { x += cartaoNota(n); if (ap.length && (q + 1) % 4 === 0 && q + 1 < totalN) x += cartaoApoio(ap[k++ % ap.length]); });
    dlg = d.createElement('dialog'); dlg.className = 'giro'; dlg.setAttribute('aria-label', 'O Giro: as notícias mais recentes');
    dlg.innerHTML = '<div class="giro__fundo" aria-hidden="true"><i></i><i></i></div><div class="giro__topo"><div class="giro__barras" aria-hidden="true"></div><div class="giro__c"><strong>O Giro</strong><span class="giro__n" aria-live="polite"></span>' +
      '<button type="button" class="bt-ic" data-g-pausa aria-pressed="false" aria-label="Pausar"><span class="q-toca">' + I.pausa + '</span><span class="q-para">' + I.toca + '</span></button><button type="button" class="bt-ic" data-g-fecha aria-label="Fechar o Giro">' + I.fecha + '</button></div></div>' +
      '<div class="giro__palco">' + x + cartaoFim() + '</div><button type="button" class="bt-ic giro__s giro__s--a" data-g-ant aria-label="Notícia anterior">' + I.ant + '</button><button type="button" class="bt-ic giro__s giro__s--p" data-g-prox aria-label="Próxima notícia">' + I.prox + '</button>';
    d.body.appendChild(dlg);
    palco = $('.giro__palco', dlg); cs = $$('.gc', palco);
    $('.giro__barras', dlg).innerHTML = cs.slice(0, -1).map(function (c) { return '<span' + (c.hasAttribute('data-apoio') ? ' class="ap"' : '') + '><i></i></span>'; }).join('');
    barras = $$('.giro__barras i', dlg);
    $('[data-g-ant]', dlg).addEventListener('click', function () { vai(i - 1); });
    $('[data-g-prox]', dlg).addEventListener('click', function () { vai(i + 1); });
    $('[data-g-fecha]', dlg).addEventListener('click', fecha);
    $('[data-g-volta]', dlg).addEventListener('click', function () { vai(0); });
    $('[data-g-pausa]', dlg).addEventListener('click', function () { pausa(!parado); });
    dlg.addEventListener('close', aoFechar);
    dlg.addEventListener('click', function (e) {
      var a = e.target.closest('[data-giro-apoio]'); if (a) evento('banner_clique', { patrocinador: a.getAttribute('data-giro-apoio'), espaco: 'giro' });
      var c = e.target.closest('.gc'); if (c && c !== cs[i] && !arrastou) { e.preventDefault(); vai(cs.indexOf(c)); }
      if (e.target === palco && !arrastou && innerWidth > 800) fecha();
    });
    dlg.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); vai(i + 1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); vai(i - 1); }
      else if (e.key === ' ' && !e.target.closest('button, a')) { e.preventDefault(); pausa(!parado); }
    });
    gestos();
  }

  /* arrastar gira o carrossel junto com o dedo; segurar pausa; puxar para baixo fecha */
  var arrastou = false;
  function gestos() {
    var x0 = 0, y0 = 0, on = false, t0 = 0;
    palco.addEventListener('dragstart', function (e) { e.preventDefault(); });
    palco.addEventListener('pointerdown', function (e) { if (e.button) return; on = true; arrastou = false; segura = true; x0 = e.clientX; y0 = e.clientY; t0 = e.timeStamp; });
    addEventListener('pointermove', function (e) {
      if (!on) return; var dx = e.clientX - x0;
      if (Math.abs(dx) > 8) { arrastou = true; palco.classList.add('arrasta'); }
      if (arrastou) posiciona(-dx / (cs[i].offsetWidth * 0.9));
    });
    function solta(e) {
      if (!on) return; on = false; segura = false; palco.classList.remove('arrasta');
      var dx = e.clientX - x0, dy = e.clientY - y0, v = Math.abs(dx) / Math.max(1, e.timeStamp - t0);
      if (e.type === 'pointerup' && e.pointerType !== 'mouse' && dy > 110 && dy > Math.abs(dx) * 1.5) { fecha(); return; }
      if (arrastou && (Math.abs(dx) > cs[i].offsetWidth * 0.22 || v > 0.45 && Math.abs(dx) > 30)) vai(i + (dx < 0 ? 1 : -1)); else posiciona(0);
      setTimeout(function () { arrastou = false; }, 0);
    }
    addEventListener('pointerup', solta); addEventListener('pointercancel', solta);
  }
  function posiciona(f) {
    cs.forEach(function (c, k) {
      var o = k - i - f, a = Math.abs(o); c.style.setProperty('--o', Math.max(-2.2, Math.min(2.2, o)).toFixed(4)); c.style.setProperty('--a', Math.min(2.2, a).toFixed(4));
      c.style.zIndex = String(20 - Math.round(a * 2)); c.style.visibility = a > 2.1 ? 'hidden' : '';
    });
  }
  function vai(k, seco) {
    k = Math.max(0, Math.min(cs.length - 1, k));
    if (seco) palco.classList.add('arrasta');
    i = k; passou = 0; var c = cs[i]; dur = (+c.getAttribute('data-seg')) * 1000;
    posiciona(0);
    if (seco) { palco.offsetWidth; palco.classList.remove('arrasta'); }
    cs.forEach(function (x, n) {
      var on = n === i; x.classList.toggle('on', on); x.inert = !on && innerWidth <= 800; x.setAttribute('aria-hidden', String(!on));
      $$('a, button', x).forEach(function (y) { y.tabIndex = on ? 0 : -1; });
      if (Math.abs(n - i) < 3) $$('img', x).forEach(function (m) { m.loading = 'eager'; });
      var v = $('video', x);
      if (v) { if (on && anima) { if (!v.src) { v.src = v.getAttribute('data-src'); v.addEventListener('playing', function () { v.classList.add('on'); }, { once: true }); } var r = v.play(); if (r) r.catch(function () { /* fica a foto */ }); } else v.pause(); }
    });
    barras.forEach(function (b, n) { b.style.transform = 'scaleX(' + (n < i ? 1 : 0) + ')'; });
    var f = c.getAttribute('data-fundo');
    if (f) { var l = $$('.giro__fundo i', dlg); fundoA = 1 - fundoA; l[fundoA].style.backgroundImage = 'url("' + base + 'assets/img/notas/' + f + '-480.webp")'; l[fundoA].classList.add('on'); l[1 - fundoA].classList.remove('on'); }
    var id = +c.getAttribute('data-id'), notas = cs.filter(function (x) { return x.hasAttribute('data-id'); });
    $('.giro__n', dlg).textContent = id ? (notas.indexOf(c) + 1) + ' de ' + totalN : c.hasAttribute('data-apoio') ? 'Patrocinador' : 'Fim';
    $('[data-g-ant]', dlg).disabled = i === 0; $('[data-g-prox]', dlg).disabled = i === cs.length - 1;
    if (id) viu(id);
    if (c.hasAttribute('data-apoio')) evento('banner_visto', { patrocinador: c.getAttribute('data-apoio'), espaco: 'giro' });
  }
  function pausa(p) { parado = p; var b = $('[data-g-pausa]', dlg); b.setAttribute('aria-pressed', String(p)); b.setAttribute('aria-label', p ? 'Continuar' : 'Pausar'); }
  function quadro(t) {
    if (!dlg.open) { rodando = false; return; }
    var dt = ult ? Math.min(100, t - ult) : 0; ult = t;
    if (!parado && !segura && !d.hidden && dur) {
      passou += dt; var f = Math.min(1, passou / dur); if (barras[i]) barras[i].style.transform = 'scaleX(' + f + ')';
      if (f >= 1) vai(i + 1);
    }
    requestAnimationFrame(quadro);
  }
  function abre(id, seta) {
    busca().then(function (j) {
      if (!dlg) monta(j);
      if (dlg.open) return;
      if (seta && location.hash !== '#giro') { history.pushState({ giro: 1 }, '', location.pathname + location.search + '#giro'); empurrou = true; }
      html.classList.add('giro-aberto'); dlg.showModal();
      var k = id ? cs.findIndex(function (c) { return +c.getAttribute('data-id') === id; }) : 0;
      pausa(!anima); vai(Math.max(0, k), true); $('[data-g-pausa]', dlg).focus({ preventScroll: true });
      ult = 0; if (!rodando) { rodando = true; requestAnimationFrame(quadro); }
      evento('giro_aberto', { nota: id || '' });
    }).catch(function () { location.href = base + 'noticias/'; });  // sem o Giro, a lista de notícias resolve
  }
  function fecha() { if (dlg && dlg.open) dlg.close(); }
  function aoFechar() {
    html.classList.remove('giro-aberto'); segura = false; $$('video', dlg).forEach(function (v) { v.pause(); });
    if (location.hash === '#giro') { if (empurrou) history.back(); else history.replaceState(null, '', location.pathname + location.search); }
    empurrou = false;
  }
  addEventListener('popstate', function () { if (location.hash !== '#giro') { empurrou = false; fecha(); } });
  addEventListener('hashchange', function () { if (location.hash === '#giro') abre(0, false); });
  d.addEventListener('click', function (e) {
    if (e.ctrlKey || e.metaKey) return;
    var b = e.target.closest('[data-giro], [data-abre-giro]'); if (!b) return;
    e.preventDefault(); html.classList.remove('menu-aberto'); abre(+b.getAttribute('data-giro') || 0, true);
  });
  if (location.hash === '#giro') abre(0, false);
})();
