# O juro é negativo após 2008? Testando a tese com dados oficiais

Este relatório testa, com séries históricas oficiais (Banco Central do Brasil / SGS
e Federal Reserve / FRED), a tese do artigo ["O Juro é Negativo após 2008"](https://amoedo.substack.com/p/o-juro-e-negativo-apos-2008)
segundo a qual, desde a crise de 2008, deixou de existir juro real positivo e,
portanto, deixou de existir "investimento genuíno" no sistema financeiro
convencional.

Todo o código e os dados brutos usados aqui estão em `scripts/` e `data/`. Para
reproduzir: `python3 scripts/fetch_bcb.py && python3 scripts/fetch_fred.py &&
python3 scripts/analysis.py`.

## Metodologia

- **Juro real Brasil**: `(1+CDI mensal) / (1+IPCA mensal) - 1`, mês a mês, de
  jan/1995 a hoje (séries SGS 4391 e 433).
- **Juro real EUA (aproximado)**: Fed Funds Effective Rate (% a.a., mensal) menos
  inflação do CPI em 12 meses (FRED `FEDFUNDS`, `CPIAUCSL`). É uma aproximação
  (não usa breakeven de TIPS), mas suficiente para captar o sinal e a magnitude.
- **Ativos vs. moeda (Brasil)**: comparação de Ibovespa, M1 e IPCA de 1995 a
  set/2019 (quando a série de Ibovespa do BCB é descontinuada), e de USD/BRL,
  M1 e M2 de 2018 a hoje (janela sem quebra metodológica).
- **Ressalvas técnicas**: (1) o BCB reformulou a metodologia dos agregados
  monetários em 2018 — por isso o M1 histórico é "encadeado" por variação
  percentual, não por nível, entre a série antiga (SGS 1827) e a nova (SGS
  27788); (2) a série de Ibovespa do BCB (SGS 7) tem uma quebra técnica de
  rebase visível no gráfico em 1997, então as comparações usam jan/1998 em
  diante (mesmo corte que o próprio artigo usa); (3) juro real dos EUA é uma
  aproximação, não a medida "oficial" (TIPS breakeven).

## O que os dados mostram A FAVOR da tese do artigo

1. **A frequência de juro real negativo no Brasil mais que octuplicou depois
   de set/2008.** Antes da crise, apenas 2,4% dos meses (jan/1995-ago/2008)
   tiveram CDI real negativo. Depois, esse número saltou para 19,9% dos meses.
   Na pandemia (2020-2021), 75% dos meses tiveram juro real negativo — um
   regime qualitativamente diferente do pré-crise.

2. **O mesmo padrão aparece nos EUA, com força ainda maior.** O juro real
   aproximado dos Fed Funds foi negativo em 28,3% dos meses antes de set/2008
   e em 70,2% dos meses depois — ou seja, na maior parte do tempo pós-2008 os
   EUA operaram com juro real negativo.

3. **Na década seguinte à crise (2008-set/2019), o Ibovespa não bateu nem a
   inflação oficial, nem a expansão de M1**: Ibovespa +76,1%, IPCA +88,0%, M1
   +85,3%. Quem só olhou o "juro nominal" ou a bolsa nominal nesse período
   perdeu poder de compra na prática — exatamente o argumento central do
   autor.

4. **M2 cresceu muito mais rápido que a inflação oficial recentemente**: de
   jul/2018 a jul/2026, M2 cresceu 187,9% contra 51,3% do IPCA — sustentando o
   argumento de que a inflação "oficial" subestima a diluição monetária de
   fato.

## O que os dados mostram CONTRA a tese do artigo (na sua forma forte)

1. **O juro real no Brasil segue positivo na maioria absoluta do tempo, mesmo
   depois de 2008.** De 380 meses (1995-2025), 87,6% tiveram CDI real
   positivo. Mesmo só olhando pós-set/2008, a maioria dos meses (80,1%) ainda
   teve juro real positivo — negativo é a exceção recorrente, não a regra.

2. **Quem investiu no CDI desde 1995 quase multiplicou por 11 o poder de
   compra do dinheiro.** R$1 aplicado no CDI em jan/1995, descontada toda a
   inflação (IPCA) até hoje, vale **R$10,88** — um ganho real de **987,9%**.
   Isso contradiz diretamente a afirmação de que "não existe mais forma de
   acumular riqueza via mercado financeiro convencional".

3. **Mesmo partindo exatamente do ponto que o artigo aponta como o início da
   era do juro negativo (set/2008), o CDI real ainda rendeu +104,6%** até
   hoje — ou seja, dobrou o poder de compra de quem investiu, mesmo já
   "dentro" do período que a tese descreve como estruturalmente perdedor.

4. **O período mais recente (2022-2025) desmente a ideia de que o juro real
   positivo nunca mais vai voltar.** Com a Selic em patamar elevado e a
   inflação sob controle, 89,1% dos meses de 2022 a 2025 tiveram juro real
   positivo, com média de +0,618% ao mês (~7,7% ao ano) — juro real
   robustamente positivo, não uma anomalia marginal.

5. **Nem sempre os ativos perderam para a moeda**: entre 1998 e 2008 (o
   período pré-crise usado pelo próprio artigo), o Ibovespa subiu 512% contra
   346,5% do M1 — a bolsa **superou** a expansão monetária com folga. Isso
   mostra que "ativo perder para moeda" é uma característica de uma janela
   específica (2008-2019, ou a pandemia), não uma lei universal e permanente
   do sistema.

## Veredito: quem está "mais certo"?

Os dados dão razão a uma leitura **moderada e temporal** do argumento, e
desmentem sua versão **forte e permanente**.

- **Está certo** que 2008 marca uma mudança estrutural na política monetária:
  juro real negativo passou a ser uma ferramenta usada com muito mais
  frequência (por bancos centrais no Brasil e nos EUA) durante crises agudas
  — a crise de 2008 em si e, principalmente, a pandemia de 2020-2021. Nesses
  episódios a tese descreve bem a realidade.
- **Está errado** ao tratar isso como um estado permanente e irreversível.
  Na maior parte dos meses, inclusive na maior parte do período pós-2008, o
  juro real no Brasil continuou positivo; quem manteve dinheiro aplicado no
  CDI desde 1995 — ou mesmo desde a própria crise de 2008 — teve ganho real
  expressivo; e assim que os bancos centrais voltaram a apertar a política
  monetária (2022-2025), o juro real voltou a ser solidamente positivo. Isso
  é incompatível com a ideia de "não existe mais retorno real possível".

Em resumo: **juro real negativo pós-2008 é real, mas é episódico (ligado a
respostas de emergência a crises), não uma lei permanente do sistema
financeiro.** A frequência subiu de forma clara e mensurável, mas a normalidade
histórica — inclusive no período pós-2008 como um todo — ainda é de juro real
positivo.

## Números-chave (resumo)

| Métrica | Valor |
|---|---|
| Meses com CDI real negativo, 1995-2025 | 12,4% |
| Meses com CDI real negativo, pré-set/2008 | 2,4% |
| Meses com CDI real negativo, pós-set/2008 | 19,9% |
| Meses com CDI real negativo, 2020-2021 | 75,0% |
| Meses com CDI real negativo, 2022-2025 | 8,9% |
| Meses com juro real (Fed Funds) negativo, pré-2008 | 28,3% |
| Meses com juro real (Fed Funds) negativo, pós-2008 | 70,2% |
| R$1 no CDI (jan/1995) hoje, em termos reais | R$10,88 (+987,9%) |
| R$1 no CDI (set/2008) hoje, em termos reais | R$2,05 (+104,6%) |
| Ibovespa vs. M1 vs. IPCA, 1998-2008 | +512,0% / +346,5% / +90,1% |
| Ibovespa vs. M1 vs. IPCA, 2008-set/2019 | +76,1% / +85,3% / +88,0% |
| USD/BRL vs. M1 vs. M2 vs. IPCA, 2018-2026 | +35,2% / +77,4% / +187,9% / +51,3% |

## Gráficos

- `charts/br_juro_real_mensal.png` — juro real mensal do CDI, 1995-2025
- `charts/br_cdi_real_indice.png` — poder de compra de R$1 no CDI desde 1995
- `charts/us_juro_real_mensal.png` — juro real aproximado dos EUA
- `charts/br_ativos_vs_moeda_historico.png` — Ibovespa vs. M1 vs. IPCA, 1995-2019
- `charts/br_ativos_vs_moeda_recente.png` — USD/BRL vs. M1/M2 vs. IPCA, 2018-2026

## Fontes

- Banco Central do Brasil, Sistema Gerenciador de Séries Temporais (SGS):
  séries 432, 1178, 433, 4391, 1827, 27788, 27810, 7, 1.
- Federal Reserve Economic Data (FRED): séries CPIAUCSL, FEDFUNDS, M1SL, M2SL.
