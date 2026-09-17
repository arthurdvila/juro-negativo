"""Analisa juro real Brasil/EUA e compara ativos vs. agregados monetarios.

Le os CSVs em data/raw/ (gerados por fetch_bcb.py e fetch_fred.py) e produz:
  - data/processed/br_juro_real_mensal.csv
  - data/processed/us_juro_real_mensal.csv
  - data/processed/br_ativos_vs_moeda.csv
  - charts/*.png
  - um resumo impresso no terminal com os numeros centrais do relatorio
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
CHARTS = ROOT / "charts"
PROC.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)


def read_bcb(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / f"{name}.csv")
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df.dropna(subset=["valor"]).sort_values("data").reset_index(drop=True)


def read_fred(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / f"{name}.csv")
    df.columns = ["data", "valor"]
    df["data"] = pd.to_datetime(df["data"])
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df.dropna(subset=["valor"]).sort_values("data").reset_index(drop=True)


def monthly_from_daily_index(df: pd.DataFrame) -> pd.Series:
    s = df.set_index("data")["valor"]
    return s.resample("MS").last()


# ---------------------------------------------------------------------------
# 1) Juro real mensal - Brasil (CDI vs IPCA) e (Selic realizada vs IPCA)
# ---------------------------------------------------------------------------

def build_br_real_rate():
    cdi = read_bcb("br_cdi_mensal").set_index("data")["valor"].rename("cdi_mensal_pct")
    ipca = read_bcb("br_ipca_mensal").set_index("data")["valor"].rename("ipca_mensal_pct")
    selic = read_bcb("br_selic_realizada").set_index("data")["valor"].rename("selic_aa_pct")

    df = pd.concat([cdi, ipca], axis=1).dropna()
    df.index.name = "mes"

    # juro real mensal (aprox. de Fisher): (1+i)/(1+pi) - 1
    df["juro_real_cdi_mensal_pct"] = ((1 + df["cdi_mensal_pct"] / 100) / (1 + df["ipca_mensal_pct"] / 100) - 1) * 100

    df["cdi_indice"] = (1 + df["cdi_mensal_pct"] / 100).cumprod()
    df["ipca_indice"] = (1 + df["ipca_mensal_pct"] / 100).cumprod()
    df["real_indice_cdi"] = df["cdi_indice"] / df["ipca_indice"]

    df["ano"] = df.index.year
    df["negativo"] = df["juro_real_cdi_mensal_pct"] < 0

    df.to_csv(PROC / "br_juro_real_mensal.csv")
    return df, selic


def build_br_real_rate_monetary():
    """Juro real segundo a definicao do PROPRIO AUTOR do artigo: ele rejeita o
    IPCA como medida de inflacao e defende que a inflacao real e' o crescimento
    da base monetaria (M1/M2). Aqui deflacionamos o CDI pelo crescimento de M1
    (serie longa, encadeada, 1995-presente) e pelo crescimento de M2 (janela
    continua sem quebra metodologica, 2018-presente)."""
    cdi = read_bcb("br_cdi_mensal").set_index("data")["valor"].rename("cdi_mensal_pct")
    m1 = build_m1_chained()
    m2 = read_bcb("br_m2_novo").set_index("data")["valor"].rename("m2")

    m1_growth = (m1.pct_change() * 100).rename("m1_mensal_pct")
    df_m1 = pd.concat([cdi, m1_growth], axis=1).dropna()
    df_m1.index.name = "mes"
    df_m1["juro_real_m1_mensal_pct"] = ((1 + df_m1["cdi_mensal_pct"] / 100) / (1 + df_m1["m1_mensal_pct"] / 100) - 1) * 100
    df_m1["cdi_indice"] = (1 + df_m1["cdi_mensal_pct"] / 100).cumprod()
    df_m1["m1_indice"] = (1 + df_m1["m1_mensal_pct"] / 100).cumprod()
    df_m1["real_indice_cdi_m1"] = df_m1["cdi_indice"] / df_m1["m1_indice"]
    df_m1["negativo"] = df_m1["juro_real_m1_mensal_pct"] < 0
    df_m1.to_csv(PROC / "br_juro_real_m1_mensal.csv")

    m2_growth = (m2.pct_change() * 100).rename("m2_mensal_pct")
    df_m2 = pd.concat([cdi, m2_growth], axis=1).dropna()
    df_m2.index.name = "mes"
    df_m2["juro_real_m2_mensal_pct"] = ((1 + df_m2["cdi_mensal_pct"] / 100) / (1 + df_m2["m2_mensal_pct"] / 100) - 1) * 100
    df_m2["cdi_indice"] = (1 + df_m2["cdi_mensal_pct"] / 100).cumprod()
    df_m2["m2_indice"] = (1 + df_m2["m2_mensal_pct"] / 100).cumprod()
    df_m2["real_indice_cdi_m2"] = df_m2["cdi_indice"] / df_m2["m2_indice"]
    df_m2["negativo"] = df_m2["juro_real_m2_mensal_pct"] < 0
    df_m2.to_csv(PROC / "br_juro_real_m2_mensal.csv")

    return df_m1, df_m2


def build_us_real_rate():
    fed = read_fred("us_fedfunds_mensal").set_index("data")["valor"].rename("fedfunds_aa_pct")
    cpi = read_fred("us_cpi_mensal").set_index("data")["valor"].rename("cpi_indice")

    df = pd.concat([fed, cpi], axis=1).dropna()
    df.index.name = "mes"
    df["inflacao_yoy_pct"] = df["cpi_indice"].pct_change(12) * 100
    df = df.dropna()
    # juro real aproximado: fed funds (a.a.) - inflacao YoY (%)
    df["juro_real_aprox_pct"] = df["fedfunds_aa_pct"] - df["inflacao_yoy_pct"]
    df["ano"] = df.index.year
    df["negativo"] = df["juro_real_aprox_pct"] < 0

    df.to_csv(PROC / "us_juro_real_mensal.csv")
    return df


# ---------------------------------------------------------------------------
# 2) Ativos vs. moeda - Brasil
#    A serie de Ibovespa publicada pelo BCB (SGS 7) foi descontinuada em set/2019,
#    entao usamos dois recortes:
#    (a) 1995-2019, com Ibovespa + M1 encadeado (metodologia antiga 1827 ate
#        jun/2018, encadeada por variacao percentual com a nova 27788)
#    (b) 2018-presente, com USD/BRL + M1 + M2 (mesma metodologia, sem quebra)
# ---------------------------------------------------------------------------

def build_m1_chained() -> pd.Series:
    old = read_bcb("br_m1_antigo").set_index("data")["valor"]
    new = read_bcb("br_m1_novo").set_index("data")["valor"]
    # encadeia pela variacao % no mes de sobreposicao (jul/2018), nao pelo nivel,
    # pois a mudanca de metodologia do BCB em 2018 quebra o nivel da serie
    overlap_ratio = new.iloc[0] / old.iloc[-1]
    old_scaled = old * overlap_ratio
    chained = pd.concat([old_scaled.iloc[:-1], new])
    return chained.rename("m1_encadeado")


def build_br_assets_hist_vs_money():
    ibov = monthly_from_daily_index(read_bcb("br_ibovespa_diario")).rename("ibovespa")
    m1 = build_m1_chained()
    ipca = read_bcb("br_ipca_mensal").set_index("data")["valor"].rename("ipca_mensal_pct")

    df = pd.concat([ibov, m1, ipca], axis=1).dropna()
    df.index.name = "mes"
    for col in ["ibovespa", "m1_encadeado"]:
        df[f"{col}_idx"] = df[col] / df[col].iloc[0] * 100
    df["ipca_idx"] = (1 + df["ipca_mensal_pct"] / 100).cumprod()
    df["ipca_idx"] = df["ipca_idx"] / df["ipca_idx"].iloc[0] * 100
    df.to_csv(PROC / "br_ativos_vs_moeda_historico.csv")
    return df


def build_br_assets_recent_vs_money():
    usdbrl = monthly_from_daily_index(read_bcb("br_usdbrl_diario")).rename("usdbrl")
    m1 = read_bcb("br_m1_novo").set_index("data")["valor"].rename("m1")
    m2 = read_bcb("br_m2_novo").set_index("data")["valor"].rename("m2")
    ipca = read_bcb("br_ipca_mensal").set_index("data")["valor"].rename("ipca_mensal_pct")

    df = pd.concat([usdbrl, m1, m2, ipca], axis=1).dropna()
    df.index.name = "mes"
    for col in ["usdbrl", "m1", "m2"]:
        df[f"{col}_idx"] = df[col] / df[col].iloc[0] * 100
    df["ipca_idx"] = (1 + df["ipca_mensal_pct"] / 100).cumprod()
    df["ipca_idx"] = df["ipca_idx"] / df["ipca_idx"].iloc[0] * 100
    df.to_csv(PROC / "br_ativos_vs_moeda_recente.csv")
    return df


def pct_change_between(series: pd.Series, d0: str, d1: str) -> float:
    v0 = series.loc[:d0].iloc[-1]
    v1 = series.loc[:d1].iloc[-1]
    return (v1 / v0 - 1) * 100


def summarize(df_br, selic, df_us, df_m1, df_m2, df_assets_hist, df_assets_recent):
    print("=" * 70)
    print("BRASIL - juro real (CDI vs IPCA), mensal, 1995-presente")
    print("=" * 70)
    total_meses = len(df_br)
    neg_meses = int(df_br["negativo"].sum())
    print(f"Meses analisados: {total_meses}")
    print(f"Meses com juro real NEGATIVO: {neg_meses} ({neg_meses/total_meses*100:.1f}%)")
    print(f"Meses com juro real POSITIVO: {total_meses-neg_meses} ({(total_meses-neg_meses)/total_meses*100:.1f}%)")

    pre2008 = df_br[df_br.index < "2008-09-01"]
    pos2008 = df_br[df_br.index >= "2008-09-01"]
    print(f"\n-- Pre-set/2008 --  meses={len(pre2008)}  % negativos={pre2008['negativo'].mean()*100:.1f}%  juro real medio a.m.={pre2008['juro_real_cdi_mensal_pct'].mean():.3f}%")
    print(f"-- Pos-set/2008 --  meses={len(pos2008)}  % negativos={pos2008['negativo'].mean()*100:.1f}%  juro real medio a.m.={pos2008['juro_real_cdi_mensal_pct'].mean():.3f}%")

    for label, start, end in [
        ("2008-2018 (decada pos-crise)", "2008-09-01", "2018-09-01"),
        ("2020-2021 (pandemia/juro no chao)", "2020-01-01", "2021-12-01"),
        ("2022-2025 (aperto monetario)", "2022-01-01", None),
    ]:
        sub = df_br.loc[start:end] if end else df_br.loc[start:]
        print(f"-- {label} --  meses={len(sub)}  % negativos={sub['negativo'].mean()*100:.1f}%  juro real medio a.m.={sub['juro_real_cdi_mensal_pct'].mean():.3f}%")

    r1995 = df_br["real_indice_cdi"].iloc[0]
    rlast = df_br["real_indice_cdi"].iloc[-1]
    print(f"\nR$1 aplicado no CDI em {df_br.index[0]:%m/%Y}, corrigido pelo IPCA, valeria hoje: R${rlast/r1995:.2f}")
    print(f"  (ganho real acumulado de {(rlast/r1995-1)*100:.1f}% em {len(df_br)/12:.0f} anos)")

    r2008 = df_br["real_indice_cdi"].loc["2008-09-01":].iloc[0]
    print(f"R$1 aplicado no CDI em set/2008, corrigido pelo IPCA, valeria hoje: R${rlast/r2008:.2f}"
          f"  (ganho real de {(rlast/r2008-1)*100:.1f}%)")

    print("\n" + "=" * 70)
    print("BRASIL - juro real do CDI usando a DEFINICAO DO AUTOR do artigo")
    print("(inflacao = crescimento da base monetaria, nao o IPCA)")
    print("=" * 70)
    print("-- CDI deflacionado por M1 (encadeado, 1995-presente) --")
    total_m1 = len(df_m1)
    neg_m1 = int(df_m1["negativo"].sum())
    print(f"  meses={total_m1}  % negativos={neg_m1/total_m1*100:.1f}%")
    pre_m1 = df_m1[df_m1.index < "2008-09-01"]
    pos_m1 = df_m1[df_m1.index >= "2008-09-01"]
    print(f"  pre-set/2008: % negativos={pre_m1['negativo'].mean()*100:.1f}%   pos-set/2008: % negativos={pos_m1['negativo'].mean()*100:.1f}%")
    r0 = df_m1["real_indice_cdi_m1"].iloc[0]
    r1 = df_m1["real_indice_cdi_m1"].iloc[-1]
    print(f"  R$1 no CDI desde {df_m1.index[0]:%m/%Y}, deflacionado por M1, vale hoje: R${r1/r0:.2f} ({(r1/r0-1)*100:+.1f}%)")

    print("\n-- CDI deflacionado por M2 (janela continua, 2018-presente) --")
    total_m2 = len(df_m2)
    neg_m2 = int(df_m2["negativo"].sum())
    print(f"  meses={total_m2}  % negativos={neg_m2/total_m2*100:.1f}%")
    r0 = df_m2["real_indice_cdi_m2"].iloc[0]
    r1 = df_m2["real_indice_cdi_m2"].iloc[-1]
    print(f"  R$1 no CDI desde {df_m2.index[0]:%m/%Y}, deflacionado por M2, vale hoje: R${r1/r0:.2f} ({(r1/r0-1)*100:+.1f}%)")

    print("\n" + "=" * 70)
    print("EUA - juro real aproximado (Fed Funds - inflacao CPI YoY), 1995-presente")
    print("=" * 70)
    total_us = len(df_us)
    neg_us = int(df_us["negativo"].sum())
    print(f"Meses analisados: {total_us}")
    print(f"Meses com juro real NEGATIVO: {neg_us} ({neg_us/total_us*100:.1f}%)")
    pre = df_us[df_us.index < "2008-09-01"]
    pos = df_us[df_us.index >= "2008-09-01"]
    print(f"-- Pre-set/2008 --  % negativos={pre['negativo'].mean()*100:.1f}%")
    print(f"-- Pos-set/2008 --  % negativos={pos['negativo'].mean()*100:.1f}%")

    print("\n" + "=" * 70)
    print("BRASIL - Ibovespa vs. M1 (encadeado) vs. IPCA, 1995-set/2019")
    print("(serie de Ibovespa do BCB foi descontinuada em set/2019)")
    print("=" * 70)
    for label, start, end in [
        ("jan/1998-jan/2008 (pre-crise, igual ao artigo)", "1998-01-01", "2008-01-01"),
        ("jan/2008-set/2019 (pos-crise, ate onde a serie existe)", "2008-01-01", "2019-09-01"),
        ("jan/1995-set/2019 (periodo completo disponivel)", "1995-01-01", "2019-09-01"),
    ]:
        print(f"\n-- {label} --")
        for lab, col in [("Ibovespa", "ibovespa"), ("M1 (encadeado)", "m1_encadeado"), ("IPCA", "ipca_idx")]:
            var = pct_change_between(df_assets_hist[col], start, end)
            print(f"  {lab:16s}: {var:+.1f}%")

    print("\n" + "=" * 70)
    print("BRASIL - USD/BRL vs. M1 vs. M2 vs. IPCA, janela continua 2018-presente")
    print("(sem quebra metodologica; Ibovespa indisponivel nessa janela)")
    print("=" * 70)
    d0 = df_assets_recent.index[0].strftime("%Y-%m-%d")
    d1 = df_assets_recent.index[-1].strftime("%Y-%m-%d")
    print(f"Periodo: {d0} a {d1}")
    for label, col in [("USD/BRL", "usdbrl"), ("M1", "m1"), ("M2", "m2"), ("IPCA", "ipca_idx")]:
        var = pct_change_between(df_assets_recent[col], d0, d1)
        print(f"  {label:10s}: {var:+.1f}%")


def make_charts(df_br, df_us, df_m1, df_m2, df_assets_hist, df_assets_recent):
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.axhline(0, color="#888", lw=1)
    ax.plot(df_br.index, df_br["juro_real_cdi_mensal_pct"], color="#2f6f4f", lw=1)
    ax.axvline(pd.Timestamp("2008-09-01"), color="#c0392b", ls="--", lw=1, label="set/2008 (Lehman)")
    ax.set_title("Brasil: juro real mensal do CDI (CDI descontado do IPCA)")
    ax.set_ylabel("% ao mes")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "br_juro_real_mensal.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(df_br.index, df_br["real_indice_cdi"] / df_br["real_indice_cdi"].iloc[0], color="#1f77b4")
    ax.axhline(1, color="#888", lw=1)
    ax.axvline(pd.Timestamp("2008-09-01"), color="#c0392b", ls="--", lw=1, label="set/2008")
    ax.set_title("Brasil: poder de compra de R$1 aplicado no CDI desde 1995 (corrigido pelo IPCA)")
    ax.set_ylabel("indice (base = 1 em jan/1995)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "br_cdi_real_indice.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.axhline(0, color="#888", lw=1)
    ax.plot(df_br.index, df_br["real_indice_cdi"] / df_br["real_indice_cdi"].iloc[0], color="#1f77b4", label="CDI real (deflator: IPCA)")
    m1_norm = df_m1["real_indice_cdi_m1"] / df_m1["real_indice_cdi_m1"].iloc[0]
    ax.plot(df_m1.index, m1_norm, color="#c0392b", label="CDI real (deflator: M1 - definicao do autor)")
    # M2 so tem serie continua a partir de 2018; plotado com seu proprio indice
    # (base 1 no inicio da propria janela) para nao herdar a quebra metodologica do M1/M2.
    m2_norm = df_m2["real_indice_cdi_m2"] / df_m2["real_indice_cdi_m2"].iloc[0]
    ax.plot(df_m2.index, m2_norm, color="#e67e22", ls="--", label="CDI real (deflator: M2 - definicao do autor, base 1 em 2018)")
    ax.axhline(1, color="#888", lw=1)
    ax.set_yscale("log")
    ax.set_title("Brasil: poder de compra de R$1 no CDI - IPCA vs. M1 vs. M2 como deflator")
    ax.set_ylabel("indice (log, base = 1 no inicio de cada serie)")
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(CHARTS / "br_cdi_real_ipca_vs_monetario.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.axhline(0, color="#888", lw=1)
    ax.plot(df_us.index, df_us["juro_real_aprox_pct"], color="#7b3f9e", lw=1)
    ax.axvline(pd.Timestamp("2008-09-01"), color="#c0392b", ls="--", lw=1, label="set/2008 (Lehman)")
    ax.set_title("EUA: juro real aproximado (Fed Funds - CPI YoY)")
    ax.set_ylabel("% ao ano")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "us_juro_real_mensal.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5))
    for label, col, color in [
        ("Ibovespa", "ibovespa_idx", "#e67e22"),
        ("M1 (encadeado)", "m1_encadeado_idx", "#2980b9"),
        ("IPCA", "ipca_idx", "#7f8c8d"),
    ]:
        ax.plot(df_assets_hist.index, df_assets_hist[col], label=label, color=color, lw=1.6)
    ax.set_yscale("log")
    ax.axvline(pd.Timestamp("2008-09-01"), color="#c0392b", ls="--", lw=1, label="set/2008")
    ax.set_title("Brasil 1995-set/2019: Ibovespa vs. M1 vs. IPCA (escala log, base 100)")
    ax.set_ylabel("indice (log, base 100 no inicio)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "br_ativos_vs_moeda_historico.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 5))
    for label, col, color in [
        ("USD/BRL", "usdbrl_idx", "#16a085"),
        ("M1", "m1_idx", "#2980b9"),
        ("M2", "m2_idx", "#8e44ad"),
        ("IPCA", "ipca_idx", "#7f8c8d"),
    ]:
        ax.plot(df_assets_recent.index, df_assets_recent[col], label=label, color=color, lw=1.6)
    ax.set_title("Brasil 2018-presente: USD/BRL vs. M1/M2 vs. IPCA (base 100)")
    ax.set_ylabel("indice (base 100 no inicio da serie)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "br_ativos_vs_moeda_recente.png", dpi=140)
    plt.close(fig)


def main():
    df_br, selic = build_br_real_rate()
    df_m1, df_m2 = build_br_real_rate_monetary()
    df_us = build_us_real_rate()
    df_assets_hist = build_br_assets_hist_vs_money()
    df_assets_recent = build_br_assets_recent_vs_money()
    summarize(df_br, selic, df_us, df_m1, df_m2, df_assets_hist, df_assets_recent)
    make_charts(df_br, df_us, df_m1, df_m2, df_assets_hist, df_assets_recent)
    print("\nGraficos salvos em charts/. CSVs processados salvos em data/processed/.")


if __name__ == "__main__":
    main()
