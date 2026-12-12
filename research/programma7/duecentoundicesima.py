"""Prova 211 (DUECENTOUNDICESIMA.md, regole 3316de9): il funding di Bitcoin ed Ether coperto a pronti, da solo e in miscela 75/25 con F5.
Solo sviluppo (fino al 31 dicembre 2024). Uso (radice del repo):  python3 -m research.programma7.duecentoundicesima
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, terza as te
from research.programma7 import trentacinquesima as t35
from research.programma7.duecentocinquesima import misure
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoundicesima"
ID = "duecentoundicesima"
SEME = 211
PESO_F5 = 0.75
SOGLIA = 0.0001                 # funding a 8 ore (livello di base di Binance)
MONETE = ["BTCUSDT", "ETHUSDT"]
CAP = t35.CAPITALE


def carry(p: dict, lunedi: pd.Index, solo_alto: bool):
    t0 = int(p["t0"])
    cols = [list(p["simboli"]).index(s) for s in MONETE]
    O, F = p["open"][:, cols], np.nan_to_num(p["funding"][:, cols])
    Op = t35.tabella_pronti([t35.pronti(s) for s in MONETE], t0, p["close"].shape[0])
    costo = sc.costi_moneta(MONETE)
    cg = 0.5 * (costo + t35.COSTO_PRONTI).sum()          # costo di un giro intero del nozionale (una gamba entrata o uscita)
    dentro = []
    for d in lunedi:
        i = int(d) - t0
        if not solo_alto:
            dentro.append(True)
        else:
            dentro.append(float(F[i - 7:i].mean()) / 3 > SOGLIA)
    righe = []
    for k, d in enumerate(lunedi):
        i = int(d) - t0
        if not dentro[k]:
            righe.append((0.0, 0.0, 0.0, 0.0))
            continue
        rs = Op[i + 7] / Op[i] - 1
        rp = O[i + 7] / O[i] - 1
        if not (np.isfinite(rs).all() and np.isfinite(rp).all()):
            raise RuntimeError(f"prezzo mancante alla settimana {d}")
        fund = float(0.5 * sum((F[i + j] * O[i + j] / O[i]).sum() for j in range(7)))
        base = float(0.5 * (rs - rp).sum())
        prima = dentro[k - 1] if k > 0 else False
        dopo = dentro[k + 1] if k + 1 < len(dentro) else False
        spese = cg * (int(not prima) + int(not dopo))
        righe.append((base + fund - spese, fund, base, spese))
    df = pd.DataFrame(righe, index=lunedi, columns=["netto", "funding", "base", "spese"]) / CAP
    df["in_posizione"] = dentro
    return df


def main() -> int:
    f5 = pd.read_csv(QUI / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    f5 = f5[f5.index <= vault.GIORNO_FINE - 6]
    vault.controlla_serie(f5, "settimane")
    p = vault.pannello_sviluppo()
    t0 = int(p["t0"])
    c = p["close"][:, list(p["simboli"]).index("BTCUSDT")]
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)  # noqa: E731
    mov = pd.Series([c[d + 6 - t0] / c[d - 1 - t0] - 1 for d in f5.index], index=f5.index)
    gr = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05, "altre": (mov >= -0.05) & (mov <= 0.05)}
    car, mis, ser = {}, {"F5": f5}, {"F5": f5}
    for n, alto in (("A", False), ("B", True)):
        try:
            car[n] = carry(p, f5.index, alto)
            ser[n] = car[n]["netto"]
            ser[f"miscela_{n}"] = PESO_F5 * f5 + (1 - PESO_F5) * ser[n]
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, n, {"solo_alto": alto}, "settimanale", 0, {}, "errore", note=str(e), seme=SEME, commit=cm)
            raise
    for n, s in ser.items():
        if n != "F5":
            s.rename("netto").to_frame().to_csv(RIS / (f"settimane_{n}.csv.gz" if len(n) == 1 else f"settimane_{n}.csv.gz".replace("miscela_", "miscela_")))
        vault.controlla_serie(s, "settimane")
    info = {n: misure(s) for n, s in ser.items()}
    tab = {n: {g: {"settimane": int(m.sum()), "guadagno_medio": float(s[m].mean())} for g, m in gr.items()} for n, s in ser.items()}
    corr = {n: float(np.corrcoef(ser[n], mov)[0, 1]) for n in ("A", "B")}
    anni = pd.to_datetime(f5.index.to_numpy() * 86400, unit="s").year
    per = {n: {int(a): {k: float(car[n][k][anni == a].sum()) for k in ("funding", "base", "spese", "netto")} for a in sorted(set(anni))} for n in car}
    # t robusto e esame in vigore
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ultimo] for k, s in serie_m.items()}
    nuove = {f"211 {n}": ser[n] for n in ("A", "B")} | {f"211 miscela {n}": ser[f"miscela_{n}"] for n in ("A", "B")}
    cand = {k: {**te.numeri_settimana(s), "annuo": misure(s)["annuo_composto"], "per_anno": misure(s)["per_anno_composto"]} for k, s in nuove.items()}
    ex = ast.esame(nuove, cand, base=(serie_m, soli))
    esame = {k: ex["candidate"][k]["in_vigore"] for k in nuove}
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=dj))
    cond = {}
    for n in ("A", "B"):
        m = f"miscela_{n}"
        cond[n] = {"1_netto_positivo_t_robusto_2": bool(info[n]["rendimento_composto"] > 0 and esame[f"211 {n}"]["t"] >= 2),
                   "2_correlazione_btc_fra_-0,2_e_0,2": bool(-0.2 <= corr[n] <= 0.2),
                   "3_rialzo_oltre_5_miscela_sopra_F5": bool(tab[m]["rialzo_oltre_5"]["guadagno_medio"] > tab["F5"]["rialzo_oltre_5"]["guadagno_medio"]),
                   "4_sharpe_non_sotto_F5_e_discesa_non_piu_profonda": bool(info[m]["sharpe_52"] >= info["F5"]["sharpe_52"] and info[m]["discesa_max"] >= info["F5"]["discesa_max"])}
        cond[n]["promettente"] = all(cond[n].values())
    scala = "settimanale (lunedi' - domenica), sviluppo 2021-01-04 .. 2024-12-23"
    for n in ("A", "B"):
        par = {"solo_funding_alto": n == "B", "soglia_funding_8h": SOGLIA if n == "B" else None, "monete": MONETE, "peso_F5_miscela": PESO_F5,
               "costo_pronti_per_lato": t35.COSTO_PRONTI, "capitale_su_nozionale": CAP}
        m = {"carry": {k: info[n][k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")},
             "miscela": {k: info[f"miscela_{n}"][k] for k in ("annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")},
             "t_robusto_carry": esame[f"211 {n}"]["t"], "correlazione_btc": corr[n], "condizioni": cond[n],
             "guadagno_rialzo_miscela": tab[f"miscela_{n}"]["rialzo_oltre_5"]["guadagno_medio"], "guadagno_rialzo_F5": tab["F5"]["rialzo_oltre_5"]["guadagno_medio"]}
        prove.registra(ID, n, par, scala, len(f5), m, "promettente" if cond[n]["promettente"] else "non promettente",
                       note="carry da solo e miscela 75/25 con F5; ribilancio senza costo", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "misure": info, "tabella_bitcoin": tab, "condizioni": cond, "correlazione_btc": corr,
                                                    "per_anno_carry": per, "esame": esame,
                                                    "settimane_in_posizione": {n: int(car[n]["in_posizione"].sum()) for n in car}}, indent=1, default=dj))
    for n in ser:
        i = info[n]
        print(f"{n}: composto/anno {i['annuo_composto']:+.3f} sharpe {i['sharpe_52']:.2f} disc {i['discesa_max']:.3f} anni {({a: round(v, 3) for a, v in i['per_anno_composto'].items()})} "
              f"su {tab[n]['rialzo_oltre_5']['guadagno_medio']:+.4f} giu {tab[n]['ribasso_oltre_5']['guadagno_medio']:+.4f}")
    for n in car:
        print(n, "corr", round(corr[n], 3), "t", round(esame[f"211 {n}"]["t"], 2), "sett.", int(car[n]["in_posizione"].sum()), {a: {k: round(v, 3) for k, v in d.items()} for a, d in per[n].items()})
        print(n, cond[n])
    return 0


if __name__ == "__main__":
    sys.exit(main())
