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
| Artes dos patrocinadores (originais) | `artes/`, depois rode `python tools/artes.py` |
| O Giro, a abertura e a página do Ney | `assets/js/giro.js` |
| Aparência | `assets/css/site.css` |
| Movimento e carrosséis | `assets/js/site.js` |
| Estrutura das páginas | `tools/montar.py` |

Depois de mudar os dados ou o `montar.py`, rode `python tools/montar.py`.

## Trocar ou incluir um banner

1. Salve a arte original em `artes/`, em PNG de preferência. Banner largo: 1245 × 237 (ou 2490 × 474, que fica mais nítido). Quadrado: 1080 × 1080, com nome terminado em `-q`.
2. Rode `python tools/artes.py nome-da-arte`. Ele cria todos os tamanhos em `assets/img/patrocinio/` (não edite essa pasta à mão).
3. Coloque o nome da arte em `dados/site.json` e rode `python tools/montar.py`.

## O Giro e a abertura

- **O Giro** mostra as 12 notícias mais recentes em tela cheia, com um patrocinador a cada 4. Notícias de Luto não entram. Link direto: `/#giro`.
- **Abertura**: a assinatura é escrita letra por letra quando a visita começa pela capa, uma vez por visita. Um toque pula. Quem chega direto em uma matéria não vê. O traço está em `dados/assinatura.json`.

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

- `tools/artes.py`: prepara as artes dos patrocinadores em todos os tamanhos (precisa do Pillow).
- `tools/importar.py`: traz as notas recentes do site atual, uma por vez (o site limita consultas seguidas).
- `tools/previas.py`: cria as prévias mudas dos vídeos da capa.
- `tools/montar.py --demo`: versão do GitHub Pages, sem indexação no Google.
