"""Baixa series historicas do FRED (Federal Reserve Economic Data, EUA) via CSV publico
(sem necessidade de API key) e salva em data/raw/*.csv.

Series usadas:
  CPIAUCSL - CPI (indice de precos ao consumidor, urbano, EUA), mensal, desde 1947
  FEDFUNDS - Fed Funds Effective Rate (% a.a.), mensal, desde 1954
  M1SL     - Oferta monetaria M1 (US$ bi), mensal
  M2SL     - Oferta monetaria M2 (US$ bi), mensal
"""
import csv
import time
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd=1995-01-01&coed=2026-09-01"


def fetch_csv(series_id: str) -> str:
    url = BASE.format(sid=series_id)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8")
        except Exception as e:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
    return ""


def save(name: str, text: str):
    path = RAW / f"{name}.csv"
    path.write_text(text, encoding="utf-8")
    n = max(0, text.count("\n") - 1)
    print(f"{name}: ~{n} linhas -> {path}")


def main():
    save("us_cpi_mensal", fetch_csv("CPIAUCSL"))
    save("us_fedfunds_mensal", fetch_csv("FEDFUNDS"))
    save("us_m1_mensal", fetch_csv("M1SL"))
    save("us_m2_mensal", fetch_csv("M2SL"))


if __name__ == "__main__":
    main()
