# Portal Ney Lopes (demonstração)

Novo visual do neylopes.net: portal claro, em Montserrat, com patrocinadores em destaque.

## Abrir no computador

```
python server.py 5560
```

Depois abra http://127.0.0.1:5560/. O servidor gera as páginas ao ligar.

## Onde mexer

| O quê | Onde |
|---|---|
| Patrocinadores, links, WhatsApp, destaques e mais lidas | `dados/site.json` |
| Notícias | `dados/notas.json` |
| Artes dos patrocinadores | `assets/img/patrocinio/` |
| Aparência | `assets/css/site.css` |
| Movimento e carrosséis | `assets/js/site.js` |
| Estrutura das páginas | `tools/montar.py` |

Depois de mudar os dados ou o `montar.py`, rode `python tools/montar.py`.

## Patrocinadores

Cada item de `patrocinadores` aceita:

- `banner`: arte larga, 1245 × 237 px (topo, entre notícias, dentro da matéria, barra do rodapé)
- `quadrado`: arte 1080 × 1080 px (lateral e vitrine)
- `link`: site, WhatsApp ou telefone. Vazio = o banner não é clicável
- `ate`: último dia da campanha, no formato `2026-12-22`. Depois disso o anúncio sai sozinho

O banner do topo começa em um patrocinador sorteado a cada visita. O tempo de cada um fica em `anuncio.segundos`.
As matérias da editoria Luto não mostram anúncios.

Exibições e cliques são enviados ao `dataLayer` (`banner_visto`, `banner_clique`), prontos para o Google Tag Manager.

## O que falta para o site definitivo

- **Mais lidas** é uma lista escolhida à mão (`capa.mais_lidas`). Precisa da contagem real de acessos.
- **WhatsApp comercial**: preencher `site.whatsapp` (ex.: `5548999999999`). Enquanto estiver vazio, os botões abrem o e-mail.
- **Vídeos** completos ainda tocam a partir do neylopes.net.
- **Painel** para publicar notícias e trocar banners, e importação de todo o arquivo.

## Ferramentas

- `tools/importar.py`: traz as notas recentes do site atual, uma por vez (o site limita consultas seguidas).
- `tools/previas.py`: cria as prévias mudas dos vídeos da capa.
- `tools/montar.py --demo`: versão do GitHub Pages, sem indexação no Google.
