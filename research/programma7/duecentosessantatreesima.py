"""Prova 263 (DUECENTOSESSANTATREESIMA.md, regole f16ecbd): Bitcoin ed Ether in acquisto quando i conti di Bybit sono in maggioranza venditori.
Solo periodo di sviluppo (research/VAULT.md): file di Bybit 2020-2024 soli, prezzi e funding da vault.pannello_sviluppo().

Uso (dalla radice del repo):
    python3 -m research.programma7.duecentosessantatreesima cancello    # copertura del dato (cancello 0)
    python3 -m research.programma7.duecentosessantatreesima varianti    # A e B, esame, confronti, a mercato fermo
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7.duecentosessantunesima import (costo_giro, discesa, gambe, misure_sett, per_anno_comp, settimanale, sharpe365)

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_duecentosessantatreesima"
BYBIT = RADICE / "ops" / "results" / "bybit"
ID = "duecentosessantatreesima"
SEME = 263
MONETE = ("BTCUSDT", "ETHUSDT")
ANNI = (2020, 2021, 2022, 2023, 2024)      # i file 2025 e 2026 sono il periodo chiuso: non si aprono
FINESTRA = 365
SOGLIA_RANGO = 2 / 3                       # il terzo piu' alto
PARITA_F5 = QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz"


def commit() -> str:
    from research.src import prove
    return prove._commit()


def quota_vendita(s: str) -> pd.Series:
    """Quota di conti in vendita per giorno (indice = giorni dall'epoca), giorni mancanti = NaN, calendario dal primo giorno al 31 dicembre 2024."""
    from research.src import vault
    parti = []
    for a in ANNI:
        d = pd.read_csv(BYBIT / f"rapporto_{a}.csv.gz", usecols=["simbolo", "ts", "quota_vendita"])
        parti.append(d[d["simbolo"] == s])
    x = pd.concat(parti)
    assert (x["ts"] % 86400000 == 0).all() and not x["ts"].duplicated().any()
    g = (x["ts"] // 86400000).astype(int)
    q = pd.Series(x["quota_vendita"].to_numpy(float), index=g.to_numpy()).sort_index()
    q = q[q.index <= vault.GIORNO_FINE]
    return q.reindex(pd.RangeIndex(int(q.index.min()), vault.GIORNO_FINE + 1))


def rango(x: pd.Series) -> pd.Series:
    """Rango del valore del giorno nei 365 giorni che finiscono quel giorno (compreso): quota dei valori sotto + meta' dei pari; NaN se la finestra non e' piena."""
    def f(w):
        v = w[-1]
        return ((w < v).sum() + 0.5 * (w == v).sum()) / len(w)
    return x.rolling(FINESTRA, min_periods=FINESTRA).apply(f, raw=True)


def segnale_grezzo(q: pd.Series) -> dict:
    return {"A": q, "B": q.rolling(3, min_periods=3).mean()}


def cancello() -> dict:
    from research.programma6 import seconda as sc
    res = {"per_moneta": {}}
    pronto = {}
    for s in MONETE:
        q = quota_vendita(s)
        gg = q.index.to_numpy()
        anni = pd.to_datetime(gg * 86400, unit="s").year
        ok = q.notna().to_numpy()
        mancanti = [sc.data(int(g)) for g in gg[(~ok) & (gg >= gg[np.flatnonzero(ok)[0]])]]
        r = {"primo_giorno": sc.data(int(gg[np.flatnonzero(ok)[0]])),
             "giorni_per_anno": {int(a): int(ok[anni == a].sum()) for a in sorted(set(anni))},
             "giorni_attesi_per_anno": {int(a): int((anni == a).sum()) for a in sorted(set(anni))},
             "giorni_mancanti_dopo_il_primo": mancanti}
        for v, x in segnale_grezzo(q).items():
            rg = rango(x)
            pronto[(s, v)] = rg.notna().to_numpy()
            r[f"primo_giorno_con_finestra_piena_{v}"] = sc.data(int(gg[np.flatnonzero(pronto[(s, v)])[0]]))
        res["per_moneta"][s] = r
    gg = np.arange(int(quota_vendita("BTCUSDT").index.min()), int(quota_vendita("BTCUSDT").index.max()) + 1)
    res["periodo_comune"] = {}
    for v in ("A", "B"):
        zok = np.logical_and.reduce([pronto[(s, v)][: len(gg)] if len(pronto[(s, v)]) >= len(gg) else np.concatenate([np.zeros(len(gg) - len(pronto[(s, v)]), bool), pronto[(s, v)]]) for s in MONETE])
        i0 = int(np.flatnonzero(zok)[0])
        res["periodo_comune"][v] = {"primo_giorno_segnale_valido": sc.data(int(gg[i0])), "giorni_validi": int(zok.sum()), "buchi_dopo_l_inizio": int((~zok[i0:]).sum()),
                                    "anni": float(zok.sum() / 365.25)}
    return res


def main_cancello() -> int:
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    r = cancello()
    (RIS / "cancello0.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    for s in MONETE:
        p = r["per_moneta"][s]
        print(f"[cancello] {s}: dal {p['primo_giorno']}, giorni per anno {p['giorni_per_anno']}, mancanti {p['giorni_mancanti_dopo_il_primo']}, finestra piena A dal {p['primo_giorno_con_finestra_piena_A']}")
    print("[cancello] periodo comune", r["periodo_comune"])
    prove.registra(ID, "cancello0", {"dato": "quota_vendita Bybit, rapporto 2020-2024", "finestra": FINESTRA, "regola_finestra": "piena (365 giorni validi), come z90 della 261"}, "giornaliera",
                   r["periodo_comune"]["A"]["giorni_validi"], {"periodo_comune": r["periodo_comune"], "mancanti": {s: r["per_moneta"][s]["giorni_mancanti_dopo_il_primo"] for s in MONETE}},
                   "cancello 0: vedi rapporto", note="cancello 0, non variante", seme=SEME, commit=commit())
    return 0


def segnali(giorni: np.ndarray) -> dict:
    """pos[var][moneta] = booleano per giorno: il giorno d legge il rango del giorno d-1 (rango nel terzo piu' alto)."""
    out = {"A": {}, "B": {}}
    for s in MONETE:
        for v, x in segnale_grezzo(quota_vendita(s)).items():
            rg = rango(x).reindex(giorni - 1)
            assert rg.notna().all(), f"rango mancante {s} {v}"
            out[v][s] = (rg >= SOGLIA_RANGO).to_numpy()
    return out


def pesi(pos: dict) -> dict:
    k = sum(pos[s].astype(float) for s in MONETE)
    return {s: np.where(k > 0, pos[s] / np.maximum(k, 1), 0.0) for s in MONETE}


def conta(w: dict, g: dict, costo: float) -> tuple:
    """Peso w per moneta (100% se una sola, 50/50 se due). Ogni variazione di peso costa `costo` sulla variazione; l'ultimo giorno si chiude."""
    n = len(next(iter(g.values())))
    netto, spese = np.zeros(n), np.zeros(n)
    for s in MONETE:
        p = np.asarray(w[s], float)
        sp = costo * np.abs(np.diff(np.concatenate([[0.0], p])))
        sp[-1] += costo * p[-1]
        netto += p * g[s] - sp
        spese += sp
    return netto, spese


def main_varianti() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    cm = commit()
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    c0 = json.loads((RIS / "cancello0.json").read_text())
    from research.programma6 import seconda as sc
    g0 = max(sc.data_a_giorno(c0["periodo_comune"][v]["primo_giorno_segnale_valido"]) if hasattr(sc, "data_a_giorno") else
             int(pd.Timestamp(c0["periodo_comune"][v]["primo_giorno_segnale_valido"]).value // 86400 // 10**9) for v in ("A", "B")) + 1
    giorni = np.arange(g0, vault.GIORNO_FINE + 1)
    n = len(giorni)
    costo = costo_giro()
    cfg = {"periodo": f"{g0}..{vault.GIORNO_FINE}", "finestra": FINESTRA, "soglia_rango": SOGLIA_RANGO, "peso": "100% una moneta, 50/50 due", "leva": 1, "costo_giro": costo, "monete": "BTC, ETH"}
    scala = "giornaliera (apertura 00:00 UTC, segnale con i dati del giorno prima); esame sulle settimane lunedi'-domenica come F5"
    g = gambe(pan, giorni)
    assert all(np.isfinite(g[s]).all() for s in MONETE)
    pos = segnali(giorni)
    pos["R0"] = {s: np.ones(n, bool) for s in MONETE}
    W = {"R0": {s: np.full(n, 0.5) for s in MONETE}, "A": pesi(pos["A"]), "B": pesi(pos["B"]),
         "BTC": {"BTCUSDT": np.ones(n), "ETHUSDT": np.zeros(n)}, "ETH": {"BTCUSDT": np.zeros(n), "ETHUSDT": np.ones(n)}}
    netto, spese, ser = {}, {}, {}
    for v, w in W.items():
        netto[v], spese[v] = conta(w, g, costo)
        ser[v] = pd.Series(netto[v], index=giorni)
        vault.controlla_serie(ser[v], "giorni")
        pd.DataFrame({"netto": netto[v], "spese": spese[v], "peso_BTC": w["BTCUSDT"], "peso_ETH": w["ETHUSDT"]}, index=giorni).to_csv(RIS / f"giorni_{v}.csv.gz")
    f5 = pd.read_csv(PARITA_F5, index_col=0)["netto"]
    lun = np.array([L for L in f5.index if L >= g0 and L + 6 <= vault.GIORNO_FINE])
    f5 = f5.loc[lun]
    sett = {v: settimanale(ser[v], lun) for v in ser}
    for v in sett:
        sett[v].rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        vault.controlla_serie(sett[v], "settimane")
    anni_tot = n / 365.25
    info = {}
    for v in W:
        x = netto[v]
        info[v] = {"giorni": n, "rendimento_composto": float(np.prod(1 + x) - 1), "annuo_composto": float(np.prod(1 + x) ** (1 / anni_tot) - 1), "discesa_max_giorni": discesa(x),
                   "sharpe_365": sharpe365(x), "quota_giorni_in_mercato": float((W[v]["BTCUSDT"] + W[v]["ETHUSDT"] > 0).mean()),
                   "quota_giorni_BTC": float((W[v]["BTCUSDT"] > 0).mean()), "quota_giorni_ETH": float((W[v]["ETHUSDT"] > 0).mean()),
                   "per_anno_composto": per_anno_comp(ser[v]), "spese_annue": float(spese[v].sum() / anni_tot), "costo_medio_per_giro": costo,
                   "movimento_di_peso_annuo": float(sum(np.abs(np.diff(np.concatenate([[0.0], W[v][s]]))).sum() for s in MONETE) / anni_tot),
                   "settimane": misure_sett(sett[v])}
        perde = f5 < 0
        info[v]["con_F5"] = {"correlazione_settimane": float(np.corrcoef(sett[v].to_numpy(), f5.to_numpy())[0, 1]), "media_nelle_settimane_F5_perde": float(sett[v][perde].mean())}
    # a mercato fermo: z = netto del giorno - e * m, e = 1 se in mercato, m = media giornaliera della gamba di Bitcoin (netta di funding) nel periodo
    m_btc = float(g["BTCUSDT"].mean())
    fermo = {}
    for v in ("A", "B"):
        e = (W[v]["BTCUSDT"] + W[v]["ETHUSDT"] > 0).astype(float)
        zd = pd.Series(netto[v] - e * m_btc, index=giorni)
        zs = settimanale(zd, lun)
        sh = float(zs.mean() / zs.std(ddof=1) * math.sqrt(52))
        rb = ast._robusto(zs, len(zs), sh, ast.RITARDI)
        fermo[v] = {"m_btc_giornaliero": m_btc, "quota_giorni_in_mercato": float(e.mean()), "media_giornaliera": float(zd.mean()), "media_annua_semplice": float(zd.mean() * 365),
                    "t_robusto": float(rb["t"]), "settimane_efficaci": int(rb["settimane_efficaci"]), "t_semplice_settimane": float(zs.mean() / zs.std(ddof=1) * math.sqrt(len(zs))),
                    "condizione": bool(zs.mean() > 0 and rb["t"] >= 2)}
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k_: s_[s_.index <= ultimo] for k_, s_ in serie_m.items()}
    nome = lambda k: f"263 {k}"
    cand = {nome(k): {**te.numeri_settimana(sett[k]), "annuo": float((1 + info[k]["settimane"]["rendimento_composto"]) ** (52 / len(lun)) - 1), "per_anno": info[k]["settimane"]["per_anno_composto"]} for k in ("A", "B")}
    ex = ast.esame({nome(k): sett[k] for k in ("A", "B")}, cand, base=(serie_m, soli))
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=dj))
    out = {}
    r0 = info["R0"]
    for v in ("A", "B"):
        iv = ex["candidate"][nome(v)]["in_vigore"]
        cr = {"esame_in_vigore": {q: iv.get(q) for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
              "t_robusto_da_3": bool(iv.get("t", 0) >= 3), "probabilita_da_0_80": bool(iv.get("probabilita", 0) >= 0.80),
              "nessun_anno_negativo_giorni": bool(all(val > 0 for val in info[v]["per_anno_composto"].values())),
              "a_mercato_fermo": fermo[v], "a_mercato_fermo_ok": fermo[v]["condizione"],
              "sharpe_sopra_BTC_ETH_sempre_tenuti": bool(info[v]["sharpe_365"] > r0["sharpe_365"]),
              "rendimento_sopra_BTC_ETH_sempre_tenuti": bool(info[v]["rendimento_composto"] > r0["rendimento_composto"]), "corr_F5": info[v]["con_F5"]["correlazione_settimane"]}
        cr["promettente"] = bool(str(iv.get("esito", "")).startswith("PROMETT") and cr["a_mercato_fermo_ok"])
        out[v] = cr
        prove.registra(ID, v, cfg | {"variante": v}, scala, n,
                       {"rend": info[v]["rendimento_composto"], "dd": info[v]["discesa_max_giorni"], "sharpe": info[v]["sharpe_365"], "t": iv.get("t"), "p": iv.get("probabilita"),
                        "t_fermo": fermo[v]["t_robusto"], "quota_mercato": info[v]["quota_giorni_in_mercato"], "spese_annue": info[v]["spese_annue"], "corr_F5": cr["corr_F5"]},
                       f"{iv.get('esito')}; a mercato fermo {'si' if cr['a_mercato_fermo_ok'] else 'no'}; {'promettente' if cr['promettente'] else 'non promettente'}",
                       note="solo sviluppo; finestra piena a 365 giorni, periodo comune alle due monete", seme=SEME, commit=cm)
    for v in ("R0", "BTC", "ETH"):
        prove.registra(ID, v, cfg | {"variante": v}, scala, n, {"rend": info[v]["rendimento_composto"], "dd": info[v]["discesa_max_giorni"], "sharpe": info[v]["sharpe_365"]},
                       "riferimento (sempre tenuti, non variante)", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "giorni": n, "primo_giorno": g0, "misure": info, "criteri": out}, indent=1, default=dj))
    for v in ("R0", "BTC", "ETH", "A", "B"):
        i = info[v]
        print(f"{v:3} giorni {n} rend {i['rendimento_composto']:+.1%} dd {i['discesa_max_giorni']:.1%} sh365 {i['sharpe_365']:.2f} mercato {i['quota_giorni_in_mercato']:.2f} spese/a {i['spese_annue']:.4f} anni {({a: round(x, 3) for a, x in i['per_anno_composto'].items()})}")
    for v in ("A", "B"):
        print(v, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in out[v]["esame_in_vigore"].items() if k != "per_anno"}, "fermo t", round(fermo[v]["t_robusto"], 2), "media/g", round(fermo[v]["media_giornaliera"], 5),
              "ok", out[v]["a_mercato_fermo_ok"], "sharpe>tenuti", out[v]["sharpe_sopra_BTC_ETH_sempre_tenuti"], "prom", out[v]["promettente"])
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    raise SystemExit({"cancello": main_cancello, "varianti": main_varianti}.get(cmd, lambda: print(__doc__) or 2)())
