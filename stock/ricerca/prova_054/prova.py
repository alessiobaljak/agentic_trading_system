"""Prova 54: il Bitcoin del fine settimana annuncia il lunedi' dello SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_054.prova            # esegue le 8 varianti e le registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_054.prova --prova    # come sopra ma senza registrare (solo controllo del codice)
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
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
from stock.ricerca.prova_054.scarica import leggi as leggi_btc

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "d18befc"
FINESTRA_Z = 52
COSTO_LATO = 0.0001           # 0,01% per lato
TASSA_SEC = 0.0000206         # sulle vendite
N_PROVE = 8
INIZIO = pd.Timestamp("2016-01-04")
FINE = vault.FINE_SVILUPPO
SCALA = "settimane (un ordine ogni lunedi' aperto, circa 52 l'anno, all'asta d'apertura; uscita alla chiusura o, variante 6, all'apertura del giorno dopo); conto sui giorni di borsa (252)"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto8", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy",
           "anni_non_positivi", "beta", "cambi", "costo_annuo", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_R_sopra_0_comprato_o_fuori", "regola": "p=+1 se R>0 altrimenti 0, apertura->chiusura lunedi'"},
    2: {"nome": "V2_R_sopra_0_con_corto", "regola": "p=+1 se R>0 altrimenti -1, apertura->chiusura lunedi'"},
    3: {"nome": "V3_z_oltre_1_solo_forti", "regola": "p=+1 se z>+1, -1 se z<-1, altrimenti 0"},
    4: {"nome": "V4_contrario_della_2", "regola": "p=-1 se R>0 altrimenti +1"},
    5: {"nome": "V5_z_continuo", "regola": "p=clip(z/2,-1,+1)"},
    6: {"nome": "V6_come_la_2_tenuta_al_martedi", "regola": "come la 2, apertura lunedi' -> apertura giorno dopo"},
    7: {"nome": "V7_accordo_R_e_RD", "regola": "p=+1 se R>0 e RD>0, -1 se R<0 e RD<0, altrimenti 0"},
    8: {"nome": "V8_solo_ultime_24_ore_RD", "regola": "p=+1 se RD>0 altrimenti -1"},
}


# ------------------------------------------------------------------ segnali
def segnali(btc: pd.DataFrame) -> pd.DataFrame:
    """Una riga per ogni lunedi' di calendario M (indice = M). Close della riga D = prezzo alle 00:00 UTC di D+1 (VERIFICA.md 1).
    domenica = riga M-1, sabato = riga M-2, venerdi' = riga M-3 (venerdi' di calendario, anche se festa)."""
    c = btc["Close"]
    lun = [d + pd.Timedelta(days=1) for d in c.index if d.dayofweek == 6 and (d - pd.Timedelta(days=2)) in c.index]
    idx = pd.DatetimeIndex(lun)
    dom, sab, ven = (c.reindex(idx - pd.Timedelta(days=k)).to_numpy() for k in (1, 2, 3))
    s = pd.DataFrame({"R": dom / ven - 1, "RD": dom / sab - 1}, index=idx)
    r = s["R"].rolling(FINESTRA_Z)
    s["z"] = s["R"] / r.std(ddof=1)               # 52 valori che finiscono in M, M compreso
    s.loc[r.count() < FINESTRA_Z, "z"] = np.nan
    return s


def peso(v: int, r: pd.Series) -> float:
    R, RD, z = r["R"], r["RD"], r["z"]
    if v in (1,):
        return 1.0 if R > 0 else 0.0
    if v in (2, 6):
        return 1.0 if R > 0 else -1.0
    if v == 4:
        return -1.0 if R > 0 else 1.0
    if v == 3:
        if not np.isfinite(z):
            return float("nan")
        return 1.0 if z > 1 else (-1.0 if z < -1 else 0.0)
    if v == 5:
        return float(np.clip(z / 2, -1, 1)) if np.isfinite(z) else float("nan")
    if v == 7:
        return 1.0 if (R > 0 and RD > 0) else (-1.0 if (R < 0 and RD < 0) else 0.0)
    if v == 8:
        return 1.0 if RD > 0 else -1.0
    raise ValueError(v)


# ------------------------------------------------------------------ rendimenti
def prezzi_spy() -> pd.DataFrame:
    d = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    d["AdjOpen"] = d["Open"] * d["Adj Close"] / d["Close"]
    return d


def rend_lunedi(spy_df: pd.DataFrame, tenuta_martedi: bool) -> pd.Series:
    """Rendimento (lordo, p=1) assegnato alla data del lunedi'. Apertura->chiusura dello stesso giorno, oppure apertura->apertura del giorno di borsa dopo."""
    if tenuta_martedi:
        r = spy_df["AdjOpen"].shift(-1) / spy_df["AdjOpen"] - 1
    else:
        r = spy_df["Adj Close"] / spy_df["AdjOpen"] - 1
    return r


def serie_variante(v: int, sig: pd.DataFrame, spy_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    r = rend_lunedi(spy_df, v == 6)
    giorni = spy_df.index
    p = pd.Series(np.nan, index=giorni)
    for M in giorni:
        if M.dayofweek == 0 and M >= INIZIO and M in sig.index:
            p.loc[M] = peso(v, sig.loc[M])
    p = p.where(p.notna())
    prima = p.first_valid_index()
    idx = giorni[(giorni >= prima) & (giorni <= FINE)]
    p = p.reindex(idx)
    peso_ = p.fillna(0.0)
    lordo = (peso_ * r.reindex(idx)).fillna(0.0)          # l'ultimo lunedi' 30/12/2024 con tenuta martedi' guarda il 31/12: dentro il periodo
    costo = peso_.abs() * (2 * COSTO_LATO + TASSA_SEC)
    return pd.DataFrame({"lordo": lordo, "costo": costo, "netto": lordo - costo, "peso": peso_}), p.dropna()


# ------------------------------------------------------------------ esame
def anni_non_positivi(df: pd.DataFrame) -> tuple[list, list]:
    neg, zero = [], []
    for a, g in df.groupby(df.index.year):
        if not (g["peso"].abs() > 0).any():
            zero.append(int(a))
        elif not g["netto"].mean() > 0:
            neg.append(int(a))
    return neg, zero


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1)


def notte_spy(spy_df: pd.DataFrame) -> pd.Series:
    """Prova 1 ricalcolata (VERIFICA.md 9): lordo chiusura(t) -> apertura(t+1), datato alla data dell'apertura."""
    return (spy_df["AdjOpen"] / spy_df["Adj Close"].shift(1) - 1).dropna()


def correlazioni(x: pd.Series, spy_df: pd.DataFrame) -> dict:
    altre = {"1_notte": notte_spy(spy_df)}
    d = pd.read_csv(QUI.parent / "prova_036/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)
    for c in d.columns:
        altre[f"36:{c}"] = d[c]
    out = {}
    for n, s in altre.items():
        c = pd.concat([x, s], axis=1).dropna()
        out[n] = float(c.corr().iloc[0, 1]) if len(c) > 250 and c.iloc[:, 0].std() > 0 and c.iloc[:, 1].std() > 0 else float("nan")
    return out


def valuta(v: int, df: pd.DataFrame, p: pd.Series, spy: pd.Series, sig: pd.DataFrame, spy_df: pd.DataFrame, tutti: list) -> dict:
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv = ex["misure"], ex["in_vigore"]
    neg, zero = anni_non_positivi(df)
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [g["sharpe"] for g in tutti] if usate_tutte else v_lista
    p8 = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    cs = ex["confronto_spy"]
    batte_prob = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte = batte_prob or bool(cs["sharpe_piu_alto"])             # tutte le varianti sono «con corto o fuori» (VERIFICA.md 8)
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("netto non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if p8 < E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=8 {p8:.2f} sotto 0,80")
    if not batte:
        motivi.append(f"non batte lo SPY (probabilita' {cs['probabilita_di_battere_lo_spy']:.2f}, Sharpe {'piu alto' if cs['sharpe_piu_alto'] else 'piu basso'})")
    s = spy.reindex(x.index)
    beta = float(np.cov(x, s)[0, 1] / np.var(s, ddof=1))
    lordo_anno = {int(a): float(g.mean() * 252) for a, g in df["lordo"].groupby(df.index.year)}
    netto_anno = {int(a): float(g.mean() * 252) for a, g in x.groupby(x.index.year)}
    prima, dopo = x[x.index.year <= 2019], x[x.index.year >= 2020]
    sh = lambda y: E.sharpe(y) if len(y) > 20 and y.std() > 0 else float("nan")
    # lunedi' dopo un fine settimana di Bitcoin in calo di oltre il 5%
    cal = sig.index[(sig["R"] < -0.05)]
    cal = cal.intersection(df.index)
    r1 = rend_lunedi(spy_df, v == 6).reindex(cal)
    anni = len(x) / 252
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "ordini": len(p), "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"],
            "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto8": p8, "soglia_sharpe_sconto8": C.soglia_sharpe(sr_prove, N_PROVE),
            "v_con_tutte_e_8": usate_tutte, "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto_dello_spy": bool(cs["sharpe_piu_alto"]),
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_composto_spy": cs["misure"]["annuo_composto"], "discesa_spy": cs["misure"]["discesa_max"],
            "batte_secondo_regola": bool(batte), "batte_per_probabilita": bool(batte_prob),
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "lordo_annuo_per_anno": lordo_anno, "netto_annuo_per_anno": netto_anno,
            "anni_non_positivi": neg, "anni_senza_peso": zero, "beta": beta,
            "sharpe_2016_2019": sh(prima), "sharpe_2020_2024": sh(dopo), "annuo_somma_2016_2019": float(prima.mean() * 252), "annuo_somma_2020_2024": float(dopo.mean() * 252),
            "lunedi_dopo_btc_sotto_meno5": {"n": int(len(cal)), "spy_media_lunedi": float(r1.mean()) if len(cal) else float("nan"),
                                            "variante_media_netta": float(x.reindex(cal).mean()) if len(cal) else float("nan")},
            "cambi": int((p.diff().abs().iloc[1:] > 1e-12).sum()), "peso_medio": float(p.mean()), "ordini_a_zero": int((p == 0).sum()), "ordini_corti": int((p < 0).sum()),
            "costo_per_ordine": float(df["costo"].sum() / max(int((p.abs() > 0).sum()), 1)), "costo_annuo": float(df["costo"].sum() / anni),
            "sharpe_senza_costi": E.sharpe(df["lordo"]), "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()),
            "motivi": motivi, "passa": not motivi}


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 54, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    return {**base, **{k: _f(r[k]) for k in ("giorni", "ordini", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto8",
                                             "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "beta", "cambi", "costo_annuo")},
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
            "esito": "passa esame" if r["passa"] else "non promettente", "note": "; ".join(r["motivi"])}


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    spy_df = prezzi_spy()
    spy = spy_df["Adj Close"].pct_change().dropna()
    btc = leggi_btc()
    vault.controlla_serie(btc)
    sig = segnali(btc)
    sim, falliti = {}, {}
    for v in VARIANTI:
        try:
            df, p = serie_variante(v, sig, spy_df)
            vault.controlla_serie(df)
            sim[v] = (df, p)
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v][0]["netto"]), "giorni": len(sim[v][0])} for v in sim]
    out = []
    for v in VARIANTI:
        r = None
        if v not in falliti:
            try:
                df, p = sim[v]
                r = valuta(v, df, p, spy, sig, spy_df, tutti)
                r["correlazioni"] = correlazioni(df["netto"], spy_df)
            except Exception as e:
                falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
                r = None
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
    pd.DataFrame({v: sim[v][0]["netto"] for v in ok} | {"SPY": spy.reindex(sim[ok[0]][0].index)}).to_csv(RIS / "rendimenti_giornalieri.csv")
    pd.concat({v: sim[v][1] for v in ok}, axis=1).to_csv(RIS / "pesi_per_ordine.csv")
    sig.to_csv(RIS / "segnali_lunedi.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("giorni", {v: len(sim[v][0]) for v in ok}, "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100])
            continue
        print(f"{r['variante']}: sh {r['sharpe']:.2f} (SPY {r['sharpe_spy']:.2f}) annuo {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} p8 {r['prob_sconto8']:.2f} "
              f"vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} beta {r['beta']:.2f} dd {r['discesa_max']*100:.0f}% ord {r['ordini']} -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
