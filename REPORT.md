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

- **Juro real Brasil (definição convencional)**: `(1+CDI mensal) / (1+IPCA
  mensal) - 1`, mês a mês, de jan/1995 a hoje (séries SGS 4391 e 433).
- **Juro real Brasil (definição do autor)**: o autor rejeita o IPCA como medida
  de "inflação de verdade" — segue Mises e argumenta que a inflação real é o
  crescimento da base monetária (M1/M2), não a variação de preços. Refizemos o
  mesmo cálculo trocando o IPCA por: (a) M1 encadeado (série longa, 1995-hoje)
  e (b) M2 (janela contínua sem quebra metodológica, 2018-hoje).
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

## O teste decisivo: usando a definição de inflação do próprio autor

O teste mais comum de "juro real" (juro menos IPCA) usa exatamente a medida de
inflação que o autor do artigo **rejeita**. Para ser justo com a tese dele,
refizemos o cálculo deflacionando o CDI pelo crescimento da base monetária
(M1/M2) em vez do IPCA — e o resultado muda bastante:

| Deflator | Período | Meses c/ juro real negativo | R$1 no CDI hoje vale |
|---|---|---|---|
| IPCA (oficial) | 1995-2025 | 12,4% | R$10,88 (+987,9%) |
| M1 (definição do autor) | 1995-2025 | **41,4%** | R$2,57 (+156,6%) |
| M2 (definição do autor, janela sem quebra) | 2018-2025 | **61,8%** | **R$0,69 (-31,1%)** |

Ou seja: **usando a própria régua do autor, quem ficou no CDI desde 2018 perdeu
poder de compra real** (-31%) frente à expansão de M2, e o juro "real" (CDI menos
crescimento de M1) foi negativo em 4 a cada 10 meses desde 1995 — bem mais
frequente do que os 12,4% que aparecem usando o IPCA. Esse é o achado que mais
sustenta a tese do artigo em toda esta análise.

Um detalhe importante, porém: sob a métrica de M1, a frequência de juro real
negativo é parecida antes e depois de set/2008 (43,6% vs. 39,7%) — ou seja,
**pela própria definição do autor, o fenômeno não é claramente "pós-2008"**;
ele parece ter sido uma característica praticamente constante desde 1995. Isso
contraria especificamente o recorte temporal do título do artigo, mesmo
reforçando sua tese de fundo (de que o dinheiro perde valor rápido frente à
expansão monetária).

Veja `charts/br_cdi_real_ipca_vs_monetario.png`: a diferença entre a linha
azul (CDI deflacionado por IPCA, sobe ~11x) e a vermelha (CDI deflacionado por
M1, sobe só ~2,6x e cai bastante em vários trechos) mostra o quanto a escolha
do "deflator" muda a conclusão.

## O que os dados mostram A FAVOR da tese do artigo

1. **Pela definição do próprio autor (M1/M2 em vez de IPCA), o resultado é
   forte**: juro real negativo em 41,4% dos meses (M1, 1995-2025) e em 61,8%
   dos meses (M2, 2018-2025), com perda real acumulada de -31,1% no CDI
   deflacionado por M2 desde 2018. Essa é a evidência mais favorável à tese em
   todo o relatório.

2. **A frequência de juro real negativo no Brasil (usando IPCA) mais que
   octuplicou depois de set/2008.** Antes da crise, apenas 2,4% dos meses
   (jan/1995-ago/2008) tiveram CDI real negativo. Depois, 19,9% dos meses. Na
   pandemia (2020-2021), 75% dos meses.

3. **O mesmo padrão aparece nos EUA, com força ainda maior.** Juro real
   aproximado dos Fed Funds negativo em 28,3% dos meses antes de set/2008 e em
   70,2% depois.

4. **Na década seguinte à crise (2008-set/2019), o Ibovespa não bateu nem a
   inflação oficial, nem a expansão de M1**: Ibovespa +76,1%, IPCA +88,0%, M1
   +85,3%. Dinheiro na bolsa perdeu poder de compra na prática nesse recorte.

5. **M2 cresceu muito mais rápido que a inflação oficial recentemente**: de
   jul/2018 a jul/2026, M2 cresceu 187,9% contra 51,3% do IPCA — sustentando
   diretamente o argumento de que o IPCA subestima a diluição monetária real.

## O que os dados mostram CONTRA a tese do artigo (na sua forma forte)

1. **Pela definição convencional (IPCA), o juro real no Brasil segue positivo
   na maioria absoluta do tempo, mesmo depois de 2008.** De 380 meses
   (1995-2025), 87,6% tiveram CDI real positivo; mesmo só olhando pós-2008,
   80,1% dos meses ainda tiveram juro real positivo.

2. **Mesmo pela definição do autor (M1), o CDI ainda venceu a expansão
   monetária no acumulado**: quem ficou nele desde 1995 teria +156,6% de
   ganho real (deflacionado por M1) — positivo, ainda que bem mais modesto que
   os +987,9% medidos pelo IPCA. "Perda total e permanente" não se confirma
   nessa métrica de longo prazo, só na janela mais recente (M2, 2018-2025).

3. **Mesmo partindo exatamente de set/2008 (o marco do artigo) e usando o
   IPCA, o CDI real ainda rendeu +104,6%** até hoje.

4. **O período mais recente (2022-2025) desmente a ideia de que o juro real
   positivo nunca mais vai voltar** (medido pelo IPCA): 89,1% dos meses de
   2022 a 2025 tiveram juro real positivo, média de +0,618% ao mês (~7,7% ao
   ano).

5. **Nem sempre os ativos perderam para a moeda**: entre 1998 e 2008 (período
   pré-crise usado pelo próprio artigo), o Ibovespa subiu 512% contra 346,5%
   do M1 — a bolsa superou a expansão monetária com folga. "Ativo perder para
   moeda" é característica de janelas específicas, não uma lei permanente.

6. **A quebra em set/2008 não aparece de forma clara quando se usa a própria
   métrica do autor (M1)**: a frequência de juro real negativo é praticamente
   igual antes (43,6%) e depois (39,7%) da crise — o recorte temporal
   "pós-2008" do título parece vir da escolha do IPCA como deflator, não de
   uma mudança estrutural visível na métrica que o próprio autor defende.

## Veredito: quem está "mais certo"?

Depende de qual das duas afirmações do artigo se está avaliando — e elas não
se sustentam igualmente:

- **A afirmação de fundo — "o dinheiro perde valor real rápido demais para se
  confiar apenas no juro nominal, porque a inflação oficial subestima a
  expansão monetária" — é bem sustentada pelos dados**, principalmente quando
  testada com a própria régua do autor: juro real negativo em 4 a 6 de cada 10
  meses (conforme M1 ou M2), e perda real de -31% no CDI deflacionado por M2
  desde 2018. Esse é o ponto mais forte do artigo, e a análise convencional
  (via IPCA) o subestima.
- **A afirmação temporal específica — "isso é um fenômeno que começou em
  2008 e é permanente e irreversível" — não se sustenta bem.** Pela definição
  convencional (IPCA), o juro real segue positivo na maior parte do tempo
  mesmo pós-2008, inclusive voltando a ser solidamente positivo em 2022-2025.
  E, pela própria definição do autor (M1), a frequência de juro negativo é
  parecida antes e depois de 2008 — ou seja, não há uma "virada" nítida em
  2008 nem mesmo na métrica que ele defende; o que muda de fato é a escolha do
  deflator (IPCA vs. M1/M2), não o ano de corte.

Em resumo: **o autor está mais certo sobre a magnitude do problema (a
inflação oficial esconde perda real de poder de compra que a métrica de M1/M2
capta melhor) do que sobre a narrativa histórica (um "antes e depois de 2008"
permanente e irreversível)**. Se o critério for "existe erosão real de
riqueza que o IPCA não mostra", a resposta dos dados é sim. Se o critério for
"isso é impossível de reverter e começou exatamente em 2008", a resposta dos
dados é não.

## Números-chave (resumo)

| Métrica | Valor |
|---|---|
| Meses com CDI real negativo (IPCA), 1995-2025 | 12,4% |
| Meses com CDI real negativo (IPCA), pré-set/2008 | 2,4% |
| Meses com CDI real negativo (IPCA), pós-set/2008 | 19,9% |
| Meses com CDI real negativo (IPCA), 2020-2021 | 75,0% |
| Meses com CDI real negativo (IPCA), 2022-2025 | 8,9% |
| Meses com CDI real negativo (M1, definição do autor), 1995-2025 | 41,4% |
| Meses com CDI real negativo (M1), pré-set/2008 vs. pós | 43,6% vs. 39,7% |
| Meses com CDI real negativo (M2, definição do autor), 2018-2025 | 61,8% |
| Meses com juro real (Fed Funds) negativo, pré-2008 vs. pós-2008 | 28,3% vs. 70,2% |
| R$1 no CDI (jan/1995) hoje, deflacionado por IPCA | R$10,88 (+987,9%) |
| R$1 no CDI (set/2008) hoje, deflacionado por IPCA | R$2,05 (+104,6%) |
| R$1 no CDI (1995) hoje, deflacionado por M1 | R$2,57 (+156,6%) |
| R$1 no CDI (2018) hoje, deflacionado por M2 | R$0,69 (-31,1%) |
| Ibovespa vs. M1 vs. IPCA, 1998-2008 | +512,0% / +346,5% / +90,1% |
| Ibovespa vs. M1 vs. IPCA, 2008-set/2019 | +76,1% / +85,3% / +88,0% |
| USD/BRL vs. M1 vs. M2 vs. IPCA, 2018-2026 | +35,2% / +77,4% / +187,9% / +51,3% |

## Gráficos

- `charts/br_juro_real_mensal.png` — juro real mensal do CDI (deflator IPCA), 1995-2025
- `charts/br_cdi_real_indice.png` — poder de compra de R$1 no CDI desde 1995 (deflator IPCA)
- `charts/br_cdi_real_ipca_vs_monetario.png` — comparação IPCA vs. M1 vs. M2 como deflator (o gráfico mais importante do relatório)
- `charts/us_juro_real_mensal.png` — juro real aproximado dos EUA
- `charts/br_ativos_vs_moeda_historico.png` — Ibovespa vs. M1 vs. IPCA, 1995-2019
- `charts/br_ativos_vs_moeda_recente.png` — USD/BRL vs. M1/M2 vs. IPCA, 2018-2026

## Fontes

- Banco Central do Brasil, Sistema Gerenciador de Séries Temporais (SGS):
  séries 432, 1178, 433, 4391, 1827, 27788, 27810, 7, 1.
- Federal Reserve Economic Data (FRED): séries CPIAUCSL, FEDFUNDS, M1SL, M2SL.
