"""Confronto descrittivo G11 contro G1 e F5, per anno e per mese, dal 2021 (richiesta del proprietario del 17 dicembre 2026).

Serie settimanali nette delle prove (200%): G1 prova 57, G11 prova 69, F5 con la correzione del funding (voce P44). Non è una prova:
non sceglie niente e non entra nel conto. Uso: python3 -m research.programma7.confronto_g11.confronto
"""
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).parent
R = QUI.parents[1]
FILE = {"G1": R / "programma7/risultati_prima/settimane_G1.csv.gz",
        "G11": R / "programma7/risultati_tredicesima/settimane_G11.csv.gz",
        "F5": R / "programma6/risultati_controllo_parita/settimane_F5.csv.gz"}


def serie():
    S = pd.DataFrame({k: pd.read_csv(v, index_col=0)["netto"] for k, v in FILE.items()}).dropna()
    S.index = pd.to_datetime(S.index, unit="D")
    return S


def composto(x):
    return float(np.prod(1 + x) - 1)


def numeri(x):
    eq = np.cumprod(1 + x)
    dd = float((eq / np.maximum.accumulate(eq) - 1).min())
    sh = float(x.mean() / x.std() * np.sqrt(52)) if x.std() > 0 else 0.0
    return composto(x), dd, sh


def main():
    S = serie()
    righe = []
    for anno, g in S.groupby(S.index.year):
        r = {k: composto(g[k]) for k in S}
        righe.append({"anno": anno, "settimane": len(g), **r, "G11_meno_G1": r["G11"] - r["G1"], "G11_meno_F5": r["G11"] - r["F5"]})
    anni = pd.DataFrame(righe)
    M = S.groupby(pd.Grouper(freq="MS")).apply(lambda g: pd.Series({k: composto(g[k]) for k in S.columns}))
    M = M[S.groupby(pd.Grouper(freq="MS")).size() >= 3]
    M["migliore"] = M[["G1", "G11", "F5"]].idxmax(axis=1)
    M["G11_meno_meglio_altre"] = M["G11"] - M[["G1", "F5"]].max(axis=1)
    mesi = M
    misti = []
    for nome, w in {"F5": {"F5": 1}, "G11": {"G11": 1}, "G1": {"G1": 1}, "50 F5 + 50 G11": {"F5": .5, "G11": .5},
                    "50 F5 + 50 G1": {"F5": .5, "G1": .5}, "F5, G1, G11 a terzi": {"F5": 1/3, "G1": 1/3, "G11": 1/3}}.items():
        x = sum(S[k] * v for k, v in w.items())
        for per, a, b in (("2021-2024", "2021-01-01", "2024-12-31"), ("2025-set 2026", "2025-01-01", "2026-12-31")):
            y = x[(x.index >= a) & (x.index <= b)]
            c, dd, sh = numeri(y.values)
            misti.append({"miscela": nome, "periodo": per, "composto": c, "discesa": dd, "sharpe": sh})
    misti = pd.DataFrame(misti)
    anni.to_csv(QUI / "per_anno.csv", index=False)
    mesi.to_csv(QUI / "per_mese.csv")
    misti.to_csv(QUI / "miscele.csv", index=False)
    return S, anni, mesi, misti


if __name__ == "__main__":
    S, anni, mesi, misti = main()
    pd.set_option("display.width", 200)
    print(anni.round(3).to_string(index=False))
    v = mesi["migliore"].value_counts()
    print("mesi in cui è la migliore:", dict(v), "su", len(mesi))
    w = mesi[mesi["migliore"] == "G11"]["G11_meno_meglio_altre"]
    print("quando G11 è la migliore: di quanto sopra la seconda, media", round(w.mean() * 100, 2), "punti; quando no, sotto la migliore di",
          round(mesi[mesi["migliore"] != "G11"]["G11_meno_meglio_altre"].mean() * 100, 2))
    print(misti.round(3).to_string(index=False))
