/* Roda antes da pintura: tema, tamanho da letra e animações (só com JavaScript e sem "reduzir movimento"). */
(function () {
  var d = document.documentElement;
  try {
    if (localStorage.getItem('nl_tema') === 'escuro') d.setAttribute('data-tema', 'escuro');
    var f = parseInt(localStorage.getItem('nl_letra') || '0', 10);
    if (f) d.style.setProperty('--fs', String(1 + f * 0.125));
  } catch (e) { /* navegação privada */ }
  if (!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) d.classList.add('js-anima');
  // abertura com a assinatura: só quando a visita começa pela capa, uma vez por visita
  try {
    var nova = !sessionStorage.getItem('nl_abertura'); sessionStorage.setItem('nl_abertura', '1');
    if (nova && d.classList.contains('js-anima') && location.pathname === d.getAttribute('data-base') && !location.hash) d.classList.add('abre');
  } catch (e) { /* sem armazenamento, sem abertura */ }
  // segurança: se o script principal falhar, nada fica escondido
  setTimeout(function () { if (!d.classList.contains('js-pronto')) d.classList.remove('js-anima'); }, 3000);
})();
