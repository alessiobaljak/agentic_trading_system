"""Prova 205 (DUECENTOCINQUESIMA.md, regole 06d5b5b/f4caa14): quota di Bitcoin accanto a F5, miscela 80/20 ribilanciata ogni lunedi'.
Solo sviluppo (fino al 31 dicembre 2024), pannello da research/src/vault.py.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentocinquesima
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast, terza as te
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquesima"
ID = "duecentocinquesima"
SEME = 205
PESO_F5 = 0.80
MEDIA = 100
COSTO = m5.TAKER + m5.scarto("BTCUSDT")       # a ogni apertura o chiusura


def quota(p: dict, lunedi: pd.Index, interruttore: bool, riapri_ogni_lunedi: bool = False) -> pd.Series:
    col = list(p["simboli"]).index("BTCUSDT")
    O, C, F = p["open"][:, col], p["close"][:, col], np.nan_to_num(p["funding"][:, col])
    t0 = int(p["t0"])
    lunga = []
    for d in lunedi:
        i = int(d) - t0
        lunga.append((C[i - 1] > C[i - MEDIA:i].mean()) if interruttore else True)
    lunga = np.array(lunga)
    out = []
    for k, d in enumerate(lunedi):
        i = int(d) - t0
        if not lunga[k]:
            out.append(0.0)
            continue
        lordo = O[i + 7] / O[i] - 1
        fund = float(sum(F[i + j] * O[i + j] / O[i] for j in range(7)))
        prima = lunga[k - 1] if k > 0 else False
        dopo = lunga[k + 1] if k + 1 < len(lunga) else False
        apre = riapri_ogni_lunedi or not prima
        chiude = riapri_ogni_lunedi or not dopo
        out.append(lordo - fund - COSTO * (int(apre) + int(chiude)))
    return pd.Series(out, index=lunedi)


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
    f5 = f5[f5.index <= vault.GIORNO_FINE - 6]
    vault.controlla_serie(f5, "settimane")
    p = vault.pannello_sviluppo()
    t0 = int(p["t0"])
    col = list(p["simboli"]).index("BTCUSDT")
    c = p["close"][:, col]
    RIS.mkdir(exist_ok=True)
    qs = {"A": quota(p, f5.index, False), "B": quota(p, f5.index, True)}
    qalt = {"A": quota(p, f5.index, False, True), "B": quota(p, f5.index, True, True)}
    ser = {"F5": f5} | {n: PESO_F5 * f5 + (1 - PESO_F5) * q for n, q in qs.items()}
    for n in qs:
        ser[n].rename("netto").to_frame().to_csv(RIS / f"settimane_{n}.csv.gz")
        vault.controlla_serie(ser[n], "settimane")
    sens = {n: {f"{int(round((1 - w) * 100))}": misure(w * f5 + (1 - w) * q) for w in (0.90, 0.65)} for n, q in qs.items()}
    mov = pd.Series([c[d + 6 - t0] / c[d - 1 - t0] - 1 for d in f5.index], index=f5.index)
    gruppi = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05, "altre": (mov >= -0.05) & (mov <= 0.05)}
    tab = {n: {g: {"settimane": int(m.sum()), "guadagno_medio": float(s[m].mean()), "quota_positive": float((s[m] > 0).mean())}
               for g, m in gruppi.items()} for n, s in ser.items()}
    tab |= {f"quota_{n}": {g: {"settimane": int(m.sum()), "guadagno_medio": float(q[m].mean())} for g, m in gruppi.items()} for n, q in qs.items()}
    cm = prove._commit()
    info = {n: misure(s) for n, s in ser.items()}
    info |= {f"quota_{n}": misure(q) for n, q in qs.items()}
    corr = {n: float(np.corrcoef(f5, q)[0, 1]) for n, q in qs.items()}
    # confronto con la 204 A sugli stessi lunedi'
    a204 = pd.read_csv(QUI / "risultati_duecentoquattresima" / "settimane_A.csv.gz", index_col=0)["netto"].reindex(f5.index)
    vs204 = {n: {"differenza_media_settimanale": float((ser[n] - a204).mean()), "sharpe_204A": te.numeri_settimana(a204)["sharpe"],
                 "annuo_204A": misure(a204)["annuo_composto"]} for n in qs}
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ultimo] for k, s in serie_m.items()}
    nuove = {f"205 {n}": ser[n] for n in qs}
    cand = {f"205 {n}": {**te.numeri_settimana(ser[n]), "annuo": info[n]["annuo_composto"], "per_anno": info[n]["per_anno_composto"]} for n in qs}
    ex = ast.esame(nuove, cand, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1,
                                               default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    esame = {n: ex["candidate"][f"205 {n}"]["in_vigore"] for n in qs}
    cond = {}
    for n in qs:
        meglio = qs[n].idxmax()
        senza = f5.index != meglio
        sh = lambda s: te.numeri_settimana(s[senza])["sharpe"]
        cond[n] = {"1_sharpe_sopra_di_0_10": info[n]["sharpe_52"] - info["F5"]["sharpe_52"] >= 0.10,
                   "2_discesa_non_piu_profonda": info[n]["discesa_max"] >= info["F5"]["discesa_max"],
                   "3_rialzo_oltre_5_sale": tab[n]["rialzo_oltre_5"]["guadagno_medio"] > tab["F5"]["rialzo_oltre_5"]["guadagno_medio"],
                   "4_annuo_almeno_80_per_cento": info[n]["annuo_composto"] >= 0.8 * info["F5"]["annuo_composto"],
                   "5_ogni_anno_positivo": all(v > 0 for v in info[n]["per_anno_composto"].values()),
                   "6_senza_settimana_migliore_sopra_F5": sh(ser[n]) > sh(f5)}
        cond[n]["promettente"] = all(cond[n].values())
        cond[n]["settimana_migliore_quota"] = int(meglio)
    scala = "settimanale (lunedi' - domenica), sviluppo 2021-01-04 .. 2024-12-23"
    for n in ser:
        par = {"peso_F5": 1.0 if n == "F5" else PESO_F5, "quota_bitcoin": 0.0 if n == "F5" else 1 - PESO_F5, "interruttore_media_giorni": MEDIA if n == "B" else None,
               "ribilancio": "ogni lunedi'", "serie": "186 riferimento netto + quota BTCUSDT senza leva"}
        m = {k: info[n][k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")}
        m |= {"guadagno_rialzo": tab[n]["rialzo_oltre_5"]["guadagno_medio"], "guadagno_ribasso": tab[n]["ribasso_oltre_5"]["guadagno_medio"]}
        if n != "F5":
            m |= {"esame": {k: esame[n][k] for k in ("esito", "probabilita", "t")}, "settimane_lunghe": int((qs[n] != 0).sum())}
        prove.registra(ID, n if n != "F5" else "F5_riferimento", par, scala, len(f5), m,
                       "riferimento" if n == "F5" else ("promettente" if cond[n]["promettente"] else "non promettente"),
                       note="miscela di serie; ribilancio senza costo", seme=SEME, commit=cm)
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "misure": info, "tabella_bitcoin": tab, "condizioni": cond, "esame": esame,
                                                    "correlazione_F5_quota": corr, "sensibilita_10_35": sens, "contro_204A": vs204,
                                                    "costo_se_riapre_ogni_lunedi": {n: misure(PESO_F5 * f5 + (1 - PESO_F5) * q)["annuo_composto"] for n, q in qalt.items()},
                                                    "settimane_lunghe": {n: int((q != 0).sum()) for n, q in qs.items()}}, indent=1, default=dj))
    for n in ser:
        i = info[n]
        print(f"{n}: annuo {i['annuo_composto']:+.3f} sharpe {i['sharpe_52']:.2f} disc {i['discesa_max']:.3f} anni {({a: round(v, 2) for a, v in i['per_anno_composto'].items()})} "
              f"rialzo {tab[n]['rialzo_oltre_5']['guadagno_medio']:+.4f} ribasso {tab[n]['ribasso_oltre_5']['guadagno_medio']:+.4f}" + (f" esame {esame[n]['esito']} p {esame[n]['probabilita']:.2f} t {esame[n]['t']:.2f}" if n != "F5" else ""))
    for n in qs:
        print(n, {k: v for k, v in cond[n].items()}, "corr", round(corr[n], 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
