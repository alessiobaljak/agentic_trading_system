"""Prova 204 (DUECENTOQUATTRESIMA.md, regole 569576f): F5 (serie della 186) + tendenza solo in acquisto (variante A della 184), miscela ribilanciata ogni lunedi'.
Solo serie gia' calcolate (sviluppo fino al 31 dicembre 2024); il pannello solo da research/src/vault.py per il movimento settimanale di Bitcoin.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentoquattresima
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, terza as te
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquattresima"
ID = "duecentoquattresima"
SEME = 204
VARIANTI = {"A": 0.80, "B": 0.65}          # peso di F5; il resto alla tendenza


def misure(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    comp = float(eq[-1] - 1)
    n = te.numeri_settimana(x)
    return {"settimane": len(v), "rendimento_composto": comp, "annuo_composto": float((1 + comp) ** (52 / len(v)) - 1),
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_52": n["sharpe"], "asimmetria": n["asimmetria"],
            "curtosi": n["curtosi"], "per_anno_composto": ast.per_anno_composto(x)}


def main() -> int:
    f5 = pd.read_csv(QUI / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    tr = pd.read_csv(QUI / "risultati_centottantaquattresima" / "settimane_A.csv.gz", index_col=0)["netto"]
    f5 = f5[f5.index <= vault.GIORNO_FINE - 6]
    tr = tr[tr.index <= vault.GIORNO_FINE - 6]
    assert f5.index.equals(tr.index), "le due serie non hanno le stesse settimane"
    vault.controlla_serie(f5, "settimane")
    vault.controlla_serie(tr, "settimane")
    ser = {"F5": f5}
    for n, w in VARIANTI.items():
        ser[n] = w * f5 + (1 - w) * tr
    RIS.mkdir(exist_ok=True)
    for n in VARIANTI:
        ser[n].rename("netto").to_frame().to_csv(RIS / f"settimane_{n}.csv.gz")

    # movimento di Bitcoin: chiusura della domenica prima (d-1) -> chiusura della domenica dopo (d+6)
    p = vault.pannello_sviluppo()
    col = list(p["simboli"]).index("BTCUSDT")
    c = p["close"][:, col]
    t0 = int(p["t0"])
    mov = pd.Series([c[d + 6 - t0] / c[d - 1 - t0] - 1 for d in f5.index], index=f5.index)
    gruppi = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05, "altre": (mov >= -0.05) & (mov <= 0.05)}
    tab = {}
    for n, s in ser.items():
        tab[n] = {g: {"settimane": int(m.sum()), "guadagno_medio": float(s[m].mean()), "quota_positive": float((s[m] > 0).mean())} for g, m in gruppi.items()}

    cm = prove._commit()
    info = {n: misure(s) for n, s in ser.items()}
    # esame in vigore, mazzo tagliato come la 186
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ultimo] for k, s in serie_m.items()}
    nuove = {f"204 {n}": s for n, s in ser.items()}
    cand = {f"204 {n}": {**te.numeri_settimana(s), "annuo": info[n]["annuo_composto"], "per_anno": info[n]["per_anno_composto"]} for n, s in ser.items()}
    ex = ast.esame(nuove, cand, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    esame = {n: ex["candidate"][f"204 {n}"]["in_vigore"] for n in ser}

    cond = {}
    for n in VARIANTI:
        cond[n] = {"sharpe_sopra_di_0_10": info[n]["sharpe_52"] - info["F5"]["sharpe_52"] >= 0.10,
                   "discesa_non_piu_profonda": info[n]["discesa_max"] >= info["F5"]["discesa_max"],
                   "rialzo_oltre_5_sale": tab[n]["rialzo_oltre_5"]["guadagno_medio"] > tab["F5"]["rialzo_oltre_5"]["guadagno_medio"],
                   "annuo_almeno_80_per_cento": info[n]["annuo_composto"] >= 0.8 * info["F5"]["annuo_composto"]}
        cond[n]["promettente"] = all(cond[n].values())
    scala = "settimanale (lunedi' - domenica), sviluppo 2021-01-04 .. 2024-12-23"
    for n in ser:
        par = {"peso_F5": 1.0 if n == "F5" else VARIANTI[n], "peso_tendenza": 0.0 if n == "F5" else 1 - VARIANTI[n], "ribilancio": "ogni lunedi'",
               "serie": "186 riferimento netto + 184 A netto"}
        m = {k: info[n][k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")}
        m |= {"guadagno_rialzo": tab[n]["rialzo_oltre_5"]["guadagno_medio"], "guadagno_ribasso": tab[n]["ribasso_oltre_5"]["guadagno_medio"],
              "esame": {k: esame[n][k] for k in ("esito", "probabilita", "t")}}
        prove.registra(ID, n if n != "F5" else "F5_riferimento", par, scala, len(f5), m,
                       "riferimento" if n == "F5" else ("promettente" if cond[n]["promettente"] else "non promettente"),
                       note="miscela di serie gia' calcolate; ribilancio senza costo", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "misure": info, "tabella_bitcoin": tab, "condizioni": cond, "esame": esame},
                                                   indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for n in ser:
        i = info[n]
        print(f"{n}: annuo {i['annuo_composto']:+.3f} sharpe {i['sharpe_52']:.2f} disc {i['discesa_max']:.3f} anni {({a: round(v, 2) for a, v in i['per_anno_composto'].items()})} "
              f"rialzo {tab[n]['rialzo_oltre_5']['guadagno_medio']:+.4f} ribasso {tab[n]['ribasso_oltre_5']['guadagno_medio']:+.4f} esame {esame[n]['esito']} p {esame[n]['probabilita']:.2f} t {esame[n]['t']:.2f}")
    for n in VARIANTI:
        print(n, cond[n])
    print("settimane per gruppo", {g: int(m.sum()) for g, m in gruppi.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
