# juro-negativo

Verificação, com dados oficiais (BCB e FRED), da tese de que o juro real
ficou negativo/impossível de reverter após a crise de 2008 —
[artigo original](https://amoedo.substack.com/p/o-juro-e-negativo-apos-2008).

Veja o relatório completo em [`REPORT.md`](REPORT.md).

## Estrutura

- `scripts/fetch_bcb.py` — baixa séries do Banco Central (Selic, CDI, IPCA, M1,
  M2, Ibovespa, câmbio) via API pública do SGS.
- `scripts/fetch_fred.py` — baixa séries dos EUA (CPI, Fed Funds, M1, M2) via
  FRED.
- `scripts/analysis.py` — calcula juro real mensal e compara ativos vs.
  agregados monetários; gera `data/processed/*.csv` e `charts/*.png`.
- `data/raw/` — dados brutos baixados.
- `data/processed/` — séries calculadas usadas no relatório.
- `charts/` — gráficos gerados.

## Reproduzir

```
pip install pandas numpy matplotlib
python3 scripts/fetch_bcb.py
python3 scripts/fetch_fred.py
python3 scripts/analysis.py
```
