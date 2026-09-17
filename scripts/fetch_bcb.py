"""Baixa series historicas do SGS/BCB (Banco Central do Brasil) e salva em data/raw/*.csv.

Series usadas:
  432   - Meta Selic definida pelo Copom (% a.a.)
  1178  - Selic acumulada no mes, anualizada (% a.a.) - taxa efetivamente realizada
  433   - IPCA - variacao mensal (%)
  4391  - CDI acumulado no mes (% a.m.)
  1827  - M1 (saldo em fim de periodo, metodologia antiga, ate jun/2018)
  27788 - M1 (saldo em fim de periodo, metodologia nova, a partir de 2018)
  27810 - M2 (saldo em fim de periodo, metodologia nova, a partir de 2018)
  7     - Ibovespa, fechamento diario
  1     - Taxa de cambio USD/BRL, venda, fim de periodo diario
"""
import csv
import json
import time
import urllib.request
from datetime import date
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

BASE = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json"


def _fetch_window(code: int, start: str, end: str) -> list[dict]:
    url = BASE.format(code=code) + f"&dataInicial={start}&dataFinal={end}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []  # janela sem dados (ex.: antes do inicio da serie)
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
    return []


def _brdate(d: date) -> str:
    return d.strftime("%d/%m/%Y")


def fetch_series(code: int, start: str, end: str) -> list[dict]:
    """Busca uma serie do SGS, dividindo em janelas de <=9 anos (limite da API para
    series diarias e' de 10 anos por consulta)."""
    d0 = date(*reversed(list(map(int, start.split("/")))))
    d1 = date(*reversed(list(map(int, end.split("/")))))
    rows: list[dict] = []
    cur = d0
    while cur <= d1:
        window_end = min(date(cur.year + 9, cur.month, cur.day), d1)
        rows.extend(_fetch_window(code, _brdate(cur), _brdate(window_end)))
        cur = date(window_end.year, window_end.month, window_end.day)
        cur = date.fromordinal(cur.toordinal() + 1)
    return rows


def save_csv(name: str, rows: list[dict]):
    seen = {}
    for row in rows:
        seen[row["data"]] = row["valor"]  # dedup (janelas de busca podem se sobrepor em 1 dia)
    path = RAW / f"{name}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["data", "valor"])
        for data, valor in seen.items():
            w.writerow([data, valor])
    print(f"{name}: {len(seen)} linhas -> {path}")


def main():
    end = "17/09/2026"
    save_csv("br_selic_meta", fetch_series(432, "01/01/1995", end))
    save_csv("br_selic_realizada", fetch_series(1178, "01/01/1995", end))
    save_csv("br_ipca_mensal", fetch_series(433, "01/01/1995", end))
    save_csv("br_cdi_mensal", fetch_series(4391, "01/01/1995", end))
    save_csv("br_m1_antigo", fetch_series(1827, "01/01/1995", "30/06/2018"))
    save_csv("br_m1_novo", fetch_series(27788, "01/07/2018", end))
    save_csv("br_m2_novo", fetch_series(27810, "01/01/2018", end))
    save_csv("br_ibovespa_diario", fetch_series(7, "01/01/1995", end))
    save_csv("br_usdbrl_diario", fetch_series(1, "01/01/1995", end))


if __name__ == "__main__":
    main()
