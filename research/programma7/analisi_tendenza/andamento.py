"""L'andamento dal 2021 a oggi di G1, G1 con la tendenza (pieno e a metà), F5 e F5 con la tendenza (richiesta del proprietario del 20 dicembre 2026).

Serie già calcolate, nessun conto nuovo: il periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024) dalle prove 275, 257 e 278, il periodo chiuso
(30 dicembre 2024 - 13 dicembre 2026, aperto per decisione del proprietario) dai programmi `*_chiuso.py` delle prove 275 e 278, ordini limite al tocco come
nelle prove; motore orario al 300% con lo stop del conto vero controllato sulle chiusure orarie. Le due parti si legano moltiplicando: il periodo chiuso
riparte da 1 e il suo motore continua quello dello sviluppo (stessa corsa dal 2021).

Uso: python3 -m research.programma7.analisi_tendenza.andamento   (scrive andamento_2021_2026.png e andamento.json qui accanto)
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
P7 = QUI.parent
SERIE = {   # nome: (sviluppo, periodo chiuso, colore della dashboard)
    "G1": (P7 / "risultati_duecentocinquantasettesima/base_G1.csv.gz", P7 / "risultati_duecentosettantacinquesima_chiuso/giorni_G1_tocco.csv.gz", "#2a78d6"),
    "G1 con la tendenza": (P7 / "risultati_duecentosettantacinquesima/giorni_T1_s.csv.gz",
                           P7 / "risultati_duecentosettantacinquesima_chiuso/giorni_T1_s_tocco.csv.gz", "#0f8fa8"),
    "G1 con la tendenza a metà": (P7 / "risultati_duecentosettantacinquesima/giorni_T1_m.csv.gz",
                                  P7 / "risultati_duecentosettantacinquesima_chiuso/giorni_T1_m_tocco.csv.gz", "#7c9a1e"),
    "F5": (P7 / "risultati_duecentocinquantasettesima/base_F5.csv.gz", P7 / "risultati_duecentosettantottesima_chiuso/giorni_F5_base_tocco.csv.gz", "#e87ba4"),
    "F5 con la tendenza": (P7 / "risultati_duecentosettantottesima/giorni_F5_T1_s.csv.gz",
                           P7 / "risultati_duecentosettantottesima_chiuso/giorni_F5_T1_s_tocco.csv.gz", "#a3478f"),
}


def leggi(a: Path, b: Path) -> pd.Series:
    s = pd.read_csv(a).set_index("giorno")["rendimento"]
    c = pd.read_csv(b).set_index("giorno")["rendimento"]
    assert s.index.max() < c.index.min()
    r = pd.concat([s, c])
    r.index = pd.to_datetime(r.index.astype(int) * 86400, unit="s")
    return r


def main() -> None:
    out, curve = {}, {}
    for nome, (a, b, _) in SERIE.items():
        r = leggi(a, b)
        cap = (1 + r).cumprod()
        curve[nome] = cap
        anni = {int(y): float((1 + g).prod() - 1) for y, g in r.groupby(r.index.year)}
        dd = float((cap / cap.cummax() - 1).min())
        sd = r.std(ddof=1)
        out[nome] = {"capitale_finale_per_1": float(cap.iloc[-1]), "per_anno": anni, "discesa_fine_giorno": dd,
                     "sharpe_365": float(r.mean() / sd * np.sqrt(365)) if sd > 0 else 0.0, "dal": str(r.index[0].date()), "al": str(r.index[-1].date()),
                     "sviluppo_fino_al_2024": float((1 + r[r.index.year <= 2024]).prod()), "chiuso_2025_2026": float((1 + r[r.index.year >= 2025]).prod())}
    (QUI / "andamento.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    fig, ax = plt.subplots(figsize=(9, 6.2), dpi=200)
    for nome, (_, _, col) in SERIE.items():
        c = curve[nome]
        ax.plot(c.index, c.values, color=col, lw=2 if "tendenza" in nome else 1.6, ls="-" if "tendenza" in nome else "--", label=nome)
        ax.annotate(f"{nome}  ×{c.iloc[-1]:,.0f}".replace(",", "."), (c.index[-1], c.iloc[-1]), xytext=(6, 0), textcoords="offset points",
                    color="#333", fontsize=7.5, va="center")
    ax.set_yscale("log")
    from matplotlib.ticker import FuncFormatter
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", ".") if v >= 1 else f"{v:g}"))
    ax.axvline(pd.Timestamp("2024-12-30"), color="#999", lw=1, ls=":")
    ax.text(pd.Timestamp("2025-01-15"), ax.get_ylim()[0] * 1.4, "2025-2026: dati mai usati\nper scegliere (periodo chiuso)", fontsize=7.5, color="#555")
    ax.set_title("Quanto diventa 1 euro dal 4 gennaio 2021 al 13 dicembre 2026 (scala logaritmica)", fontsize=10)
    ax.set_ylabel("capitale (1 = partenza)")
    ax.grid(True, which="major", color="#e8ecf1", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper left", fontsize=8, frameon=False)
    ax.set_xlim(curve["G1"].index[0], curve["G1"].index[-1] + pd.Timedelta(days=330))
    fig.text(0.01, 0.005, "Motore orario al 300% con lo stop del conto vero (controllato ogni ora), costi e funding veri; prove 257, 275, 278. "
             "Non sono risultati del paper.", fontsize=6.5, color="#666")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(QUI / "andamento_2021_2026.png")
    for nome, v in out.items():
        print(f"{nome}: ×{v['capitale_finale_per_1']:.1f}, discesa {v['discesa_fine_giorno']:.1%}, " +
              ", ".join(f"{a} {x:+.0%}" for a, x in v["per_anno"].items()))


if __name__ == "__main__":
    main()
