"""Prova 57: il contrario delle ultime 24 ore di Bitcoin prima della riapertura della borsa. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_057.prova            # 4 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_057.prova --prova    # senza registrare
Riusa (senza modificarli) i dati e il codice della prova 54. Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_054 import prova as P54

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "98897e3"
COSTO_LATO, TASSA_SEC = P54.COSTO_LATO, P54.TASSA_SEC
N_PROVE = 12
INIZIO = pd.Timestamp("2016-01-04")
FINE = vault.FINE_SVILUPPO
SCALA = "eventi (un ordine a ogni riapertura della borsa: ~52 lunedi' l'anno piu' ~8 giorni dopo feste, all'asta d'apertura, uscita alla chiusura); conto sui giorni di borsa (252)"
COLONNE = P54.COLONNE

VARIANTI = {
    1: {"nome": "V1_SPY_solo_lunedi", "strumento": "SPY", "eventi": "lunedi", "regola": "p=-1 se RD>0, +1 se RD<0, 0 se RD=0; apertura->chiusura"},
    2: {"nome": "V2_SPY_solo_dopo_feste_in_settimana", "strumento": "SPY", "eventi": "feste", "regola": "come V1 sulle riaperture non di lunedi'"},
    3: {"nome": "V3_SPY_tutte_le_riaperture", "strumento": "SPY", "eventi": "tutte", "regola": "come V1 su tutte le riaperture"},
    4: {"nome": "V4_QQQ_tutte_le_riaperture", "strumento": "QQQ", "eventi": "tutte", "regola": "come V1 su tutte le riaperture, su QQQ"},
}


# ------------------------------------------------------------------ calendario e segnali
def riaperture(giorni: pd.DatetimeIndex, btc: pd.DataFrame) -> pd.DataFrame:
    """Una riga per ogni giorno di borsa M (da INIZIO) il cui giorno di calendario precedente non e' un giorno di borsa.
    RD = Close(M-1)/Close(M-2) - 1 (Close(D) = prezzo alle 00:00 UTC di D+1: la riga M-1 finisce a mezzanotte UTC, 13,5-14,5 ore prima dell'asta)."""
    g = set(giorni)
    uno, due = pd.Timedelta(days=1), pd.Timedelta(days=2)
    M = [m for m in giorni if m >= INIZIO and (m - uno) not in g]
    idx = pd.DatetimeIndex(M)
    c = btc["Close"]
    RD = c.reindex(idx - uno).to_numpy() / c.reindex(idx - due).to_numpy() - 1
    s = pd.DataFrame({"RD": RD}, index=idx)
    s["giorno"] = idx.day_name()
    s["tipo"] = np.where(idx.dayofweek == 0, "lunedi", "feste")
    s["precedente_calendario"] = idx - uno
    s["peso"] = np.where(s["RD"] > 0, -1.0, np.where(s["RD"] < 0, 1.0, 0.0))
    s.loc[s["RD"].isna(), "peso"] = np.nan
    return s


def prezzi(simbolo: str) -> pd.DataFrame:
    d = vault.taglia(pd.read_csv(DATI / f"{simbolo}.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    d["AdjOpen"] = d["Open"] * d["Adj Close"] / d["Close"]
    return d


def serie_variante(v: int, ev: pd.DataFrame, px: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    par = VARIANTI[v]
    e = ev if par["eventi"] == "tutte" else ev[ev["tipo"] == par["eventi"]]
    giorni = px.index
    idx = giorni[(giorni >= INIZIO) & (giorni <= FINE)]
    p = pd.Series(0.0, index=idx)
    p.loc[e.index] = e["peso"].to_numpy()
    if p.isna().any():
        raise ValueError("peso mancante (Bitcoin senza prezzo)")
    r = (px["Adj Close"] / px["AdjOpen"] - 1).reindex(idx)
    lordo = (p * r).fillna(0.0)
    costo = p.abs() * (2 * COSTO_LATO + TASSA_SEC)
    ordini = p[e.index]
    return pd.DataFrame({"lordo": lordo, "costo": costo, "netto": lordo - costo, "peso": p}), ordini


def serie_54() -> dict:
    """Le 8 varianti della prova 54, ricalcolate col suo codice (non modificato) per V e per la correlazione con la V8."""
    spy_df = P54.prezzi_spy()
    btc = P54.leggi_btc(); vault.controlla_serie(btc)
    sig = P54.segnali(btc)
    return {v: P54.serie_variante(v, sig, spy_df)[0] for v in P54.VARIANTI}


# ------------------------------------------------------------------ esame
def valuta(v: int, df: pd.DataFrame, ordini: pd.Series, spy: pd.Series, tutti: list, ev: pd.DataFrame, px: pd.DataFrame, spy_px: pd.DataFrame, s8: pd.Series) -> dict:
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv = ex["misure"], ex["in_vigore"]
    neg, zero = P54.anni_non_positivi(df)
    v_lista = C.v_simmetrica(tutti)
    sr_prove = v_lista if len(v_lista) >= 2 else [g["sharpe"] for g in tutti]
    p12 = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    cs = ex["confronto_spy"]
    batte_prob = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte = batte_prob or bool(cs["sharpe_piu_alto"])
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("netto non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if p12 < E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=12 {p12:.2f} sotto 0,80")
    if not batte:
        motivi.append(f"non batte lo SPY (probabilita' {cs['probabilita_di_battere_lo_spy']:.2f}, Sharpe {'piu alto' if cs['sharpe_piu_alto'] else 'piu basso'})")
    s = spy.reindex(x.index)
    beta = float(np.cov(x, s)[0, 1] / np.var(s, ddof=1))
    lordo_anno = {int(a): float(g.mean() * 252) for a, g in df["lordo"].groupby(df.index.year)}
    netto_anno = {int(a): float(g.mean() * 252) for a, g in x.groupby(x.index.year)}
    prima, dopo = x[x.index.year <= 2019], x[x.index.year >= 2020]
    sh = lambda y: E.sharpe(y) if len(y) > 20 and y.std() > 0 else float("nan")
    ev_ord = ordini.index[ordini.abs() > 0]
    nete = x.reindex(ev_ord)
    anni = len(x) / 252
    corr = {"V8_della_54": float(pd.concat([x, s8], axis=1).corr().iloc[0, 1]), **{k: val for k, val in P54.correlazioni(x, spy_px).items()}}
    qqq_tenuto = None
    if VARIANTI[v]["strumento"] == "QQQ":
        qqq_tenuto = E.misure(px["Adj Close"].pct_change().dropna().reindex(x.index).dropna())["sharpe"]
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "ordini": int(len(ordini)), "ordini_a_zero": int((ordini == 0).sum()),
            "ordini_corti": int((ordini < 0).sum()), "ordini_lunghi": int((ordini > 0).sum()),
            "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto12": p12, "soglia_sharpe_sconto12": C.soglia_sharpe(sr_prove, N_PROVE), "n_in_v": len(v_lista),
            "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto_dello_spy": bool(cs["sharpe_piu_alto"]),
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_composto_spy": cs["misure"]["annuo_composto"], "discesa_spy": cs["misure"]["discesa_max"],
            "sharpe_qqq_tenuto": qqq_tenuto, "batte_secondo_regola": bool(batte), "batte_per_probabilita": bool(batte_prob),
            "t_controllo_65": ex["controllo_65_ritardi"]["t_robusto"],
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "lordo_annuo_per_anno": lordo_anno, "netto_annuo_per_anno": netto_anno,
            "anni_non_positivi": neg, "anni_senza_peso": zero, "beta": beta,
            "sharpe_2016_2019": sh(prima), "sharpe_2020_2024": sh(dopo), "annuo_somma_2016_2019": float(prima.mean() * 252), "annuo_somma_2020_2024": float(dopo.mean() * 252),
            "sharpe_lordo": E.sharpe(df["lordo"]), "sharpe_lordo_2016_2019": sh(df["lordo"][df.index.year <= 2019]), "sharpe_lordo_2020_2024": sh(df["lordo"][df.index.year >= 2020]),
            "rend_medio_per_evento_netto": float(nete.mean()), "errore_standard_per_evento": float(nete.std(ddof=1) / np.sqrt(len(nete))) if len(nete) > 2 else float("nan"),
            "eventi_con_ordine": int(len(nete)), "correlazioni": corr,
            "cambi": int((ordini.diff().abs().iloc[1:] > 1e-12).sum()), "peso_medio": float(ordini.mean()),
            "costo_per_ordine": float(df["costo"].sum() / max(int((ordini.abs() > 0).sum()), 1)), "costo_annuo": float(df["costo"].sum() / anni),
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi}


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(v: int, r: dict | None, errore: str | None = None) -> dict:
    par = VARIANTI[v]
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 57, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    # la colonna storica della 54 si chiama prob_sconto8: qui contiene la probabilita' con sconto N=12
    f = lambda x: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)
    vals = {k: f(r[k]) for k in ("giorni", "ordini", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_senza_sconto",
                                 "prob_battere_spy", "sharpe_spy", "beta", "cambi", "costo_annuo")}
    vals["prob_sconto8"] = f(r["prob_sconto12"])
    return {**base, **vals, "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
            "esito": "passa esame" if r["passa"] else "non promettente", "note": "prob_sconto8 = probabilita' con sconto N=12; " + "; ".join(r["motivi"])}


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    spy_px, qqq_px = prezzi("SPY"), prezzi("QQQ")
    spy = spy_px["Adj Close"].pct_change().dropna()
    btc = P54.leggi_btc(); vault.controlla_serie(btc)
    ev = riaperture(spy_px.index, btc)
    ev_q = riaperture(qqq_px.index, btc)
    ev.to_csv(RIS / "riaperture.csv")
    s54 = serie_54()
    s8 = s54[8]["netto"]
    sim, falliti = {}, {}
    for v in VARIANTI:
        try:
            px = qqq_px if VARIANTI[v]["strumento"] == "QQQ" else spy_px
            df, ordini = serie_variante(v, ev_q if px is qqq_px else ev, px)
            vault.controlla_serie(df)
            sim[v] = (df, ordini, px)
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(d["netto"]), "giorni": len(d)} for d in (sim[v][0] for v in sim)] + \
            [{"sharpe": E.sharpe(d["netto"]), "giorni": len(d)} for d in s54.values()]
    out = []
    for v in VARIANTI:
        r = None
        if v not in falliti:
            try:
                df, ordini, px = sim[v]
                r = valuta(v, df, ordini, spy, tutti, ev, px, spy_px, s8)
            except Exception as e:
                falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
        if r is None:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(v, r))
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = [v for v in sim if v not in falliti]
    pd.DataFrame({v: sim[v][0]["netto"] for v in ok} | {"SPY": spy.reindex(sim[ok[0]][0].index), "V8_54": s8}).to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("giorni", {v: len(sim[v][0]) for v in ok}, "falliti", list(falliti), "eventi SPY", len(ev), "QQQ", len(ev_q))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"{r['variante']}: sh {r['sharpe']:.2f} (lordo {r['sharpe_lordo']:.2f}; SPY {r['sharpe_spy']:.2f}) t {r['t_robusto']:.2f} p12 {r['prob_sconto12']:.2f} "
              f"vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} beta {r['beta']:.2f} dd {r['discesa_max']*100:.0f}% ord {r['ordini']} -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
