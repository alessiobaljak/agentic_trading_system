"""Prova 60: lo SPY con la quota dosata dalla volatilita' degli ultimi giorni. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_060.prova --controllo   # controllo dei dati (nessun rendimento), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_060.prova               # 5 varianti, registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_060.prova --prova       # come sopra senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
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
from stock.ricerca.prova_060 import scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "096bedc"
COSTO = 0.0001            # 0,01% per lato
TASSA_SEC = 0.0000206     # sul valore venduto
SPREAD_PRESTITO = 0.01    # DFF + 1,0% l'anno sulla parte oltre 1
BANDA = 0.10
MINIMO = 0.25
MIN_RENDIMENTI = 63
N_PROVE = 7               # VERIFICA.md 7 (confermato dalla sessione principale)
N_ALTRO = {"N=5 (solo questa prova)": 5}
SCALA = "settimane: decisione all'ultima chiusura della settimana, ordine all'apertura del giorno dopo; conto su giorni apertura-apertura, 252 l'anno"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "quota_media",
           "sharpe_netto", "sharpe_lordo", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto7", "prob_senza_sconto", "prob_battere_spy",
           "sharpe_spy", "anni_non_positivi", "rotazione_annua", "costo_bp_giorno", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_21g_target15_tetto1,5", "modo": "fin", "finestre": [21], "target": 0.15, "tetto": 1.5},
    2: {"nome": "V2_21g_target15_tetto1,0", "modo": "fin", "finestre": [21], "target": 0.15, "tetto": 1.0},
    3: {"nome": "V3_esponenziale_0,94_target15_tetto1,5", "modo": "exp", "lambda": 0.94, "partenza": 60, "target": 0.15, "tetto": 1.5},
    4: {"nome": "V4_max21_63_target15_tetto1,5", "modo": "fin", "finestre": [21, 63], "target": 0.15, "tetto": 1.5},
    5: {"nome": "V5_21g_target20_tetto2,0", "modo": "fin", "finestre": [21], "target": 0.20, "tetto": 2.0},
}


# ------------------------------------------------------------------ dati
def carica() -> dict:
    spy = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(spy)
    spy = spy.rename(columns={"Adj Close": "AdjClose"})
    spy["AdjOpen"] = spy["Open"] * spy["AdjClose"] / spy["Close"]
    return {"SPY": spy, "DFF": scarica.tasso("DFF"), "DTB3": scarica.tasso("DTB3")}


def controllo_dati(d: dict) -> str:
    spy = d["SPY"]
    x = spy.loc["2016-01-04":]
    gap_r = x["Open"] / x["Close"].shift(1) - 1
    gap_a = x["AdjOpen"] / x["AdjClose"].shift(1) - 1
    stacchi = (gap_r - gap_a).dropna()
    stacchi = stacchi[stacchi.abs() > 0.0005]
    oo = (x["AdjOpen"] / x["AdjOpen"].shift(1) - 1).dropna()
    r = ["# Prova 60: controllo dei dati (15 dicembre 2026, prima di ogni rendimento della strategia)", ""]
    r.append(f"SPY (`dati/SPY.csv`): {len(spy)} giorni dal {spy.index[0].date()} al {spy.index[-1].date()}; dal 2016-01-04: {len(x)} giorni; vuoti Open/Close/AdjClose: "
             f"{int(spy[['Open', 'Close', 'AdjClose']].isna().sum().sum())}; non positivi: {int((spy[['Open', 'Close']] <= 0).sum().sum())}.")
    r.append(f"AdjOpen = Open x AdjClose / Close. Giorni di stacco (salto grezzo contro corretto, differenza sopra 0,05%): {len(stacchi)}. "
             f"Salto apertura-apertura corretto: minimo {oo.min()*100:.2f}%, massimo {oo.max()*100:.2f}%, giorni con |salto| sopra 8%: {int((oo.abs()>0.08).sum())}. "
             "Nessun salto falso: la prova usa solo l'apertura corretta; il dividendo e' dentro il rendimento apertura-apertura.")
    for s in ("DFF", "DTB3"):
        t = d[s]
        r.append(f"{s} (`dati/p61_fred_{s}.csv`, letto in sola lettura, scaricato dalla prova 61): {len(t)} righe {t.index[0].date()} - {t.index[-1].date()}, vuoti {int(t.isna().sum())} "
                 f"(riempiti col valore precedente), minimo {t.min():.2f} massimo {t.max():.2f} (percento annuo). Fine entro il 31/12/2024: {t.index[-1] <= vault.FINE_SVILUPPO}.")
    r.append("Nessun dato dal 1 gennaio 2025 (`vault.taglia`, `vault.controlla_serie`). Non e' stato calcolato nessun rendimento della strategia.")
    return "\n".join(r) + "\n"


# ------------------------------------------------------------------ segnale (solo rendimenti fino alla chiusura di t)
def sigma(ret: pd.Series, p: dict) -> pd.Series:
    """Deviazione standard annualizzata ai rendimenti fino a t compreso (t incluso: la decisione e' alla chiusura di t)."""
    if p["modo"] == "exp":
        v = ret.fillna(0.0).to_numpy()[1:]               # il primo giorno non ha rendimento
        out = np.full(len(v), np.nan)
        n0 = p["partenza"]
        if len(v) >= n0:
            h = float(np.var(v[:n0], ddof=1))
            out[n0 - 1] = h
            for k in range(n0, len(v)):
                h = p["lambda"] * h + (1 - p["lambda"]) * v[k] ** 2
                out[k] = h
        return pd.Series(np.concatenate([[np.nan], np.sqrt(out) * math.sqrt(252)]), index=ret.index)
    return pd.concat([ret.rolling(w).std(ddof=1) for w in p["finestre"]], axis=1).max(axis=1, skipna=False) * math.sqrt(252)


def decisioni(idx: pd.DatetimeIndex) -> list:
    """Posizioni (in idx) dell'ultimo giorno di borsa di ogni settimana (anno e settimana ISO)."""
    iso = idx.isocalendar()
    chiave = pd.Series(list(zip(iso["year"], iso["week"])), index=idx)
    ultimo = chiave != chiave.shift(-1)
    return [i for i in range(len(idx)) if ultimo.iloc[i]]


def quote(sig: pd.Series, p: dict, dec: list, minimo_rend: int = MIN_RENDIMENTI) -> dict:
    """{posizione del giorno in cui la quota vale (apertura di i+1 -> apertura di i+2): indicata a i+2} con la banda; la prima apre sempre."""
    out, attuale = {}, None
    sv = sig.to_numpy()
    for i in dec:
        if i + 2 >= len(sig) or i < minimo_rend or not np.isfinite(sv[i]) or sv[i] <= 0:
            continue
        nuova = float(np.clip(p["target"] / sv[i], MINIMO, p["tetto"]))
        if attuale is None or abs(nuova - attuale) >= BANDA - 1e-12:
            attuale = nuova
        out[i + 2] = attuale
    return out


def conto(p: dict, spy: pd.DataFrame, dff: pd.Series, dtb3: pd.Series) -> pd.DataFrame:
    """Serie giornaliera apertura-apertura. Colonne: E (quota tenuta nel giorno), lordo, costo_scambio, prestito, interesse, netto, spy, giorno_cal."""
    idx = spy.index
    ret = spy["AdjClose"].pct_change()
    sig = sigma(ret, p)
    dec = [i for i in decisioni(idx) if idx[i] >= pd.Timestamp("2016-01-04")]     # prima decisione: primo ultimo-giorno-di-settimana dal 2016
    # il primo rendimento utile e' il secondo giorno (il primo non ha rendimento): 63 rendimenti = posizione >= 63
    q = quote(sig, p, dec)
    E_hold = pd.Series(np.nan, index=idx)
    for pos, e in q.items():
        E_hold.iloc[pos] = e
    prime = min(q)
    # la quota resta quella dell'ultima decisione fino alla prossima: si riempie in avanti
    E_hold = E_hold.ffill()
    oo = spy["AdjOpen"] / spy["AdjOpen"].shift(1) - 1
    dE = E_hold.diff()
    dE.iloc[prime] = E_hold.iloc[prime]                # prima apertura
    gc = pd.Series((idx - idx.to_series().shift(1)).dt.days, index=idx)
    d_prec = idx.to_series().shift(1)
    f = dff.reindex(dff.index.union(idx)).ffill().reindex(d_prec.dropna().values)
    t = dtb3.reindex(dtb3.index.union(idx)).ffill().reindex(d_prec.dropna().values)
    dffg = pd.Series(np.nan, index=idx); dffg.iloc[1:] = f.to_numpy() / 100
    dtbg = pd.Series(np.nan, index=idx); dtbg.iloc[1:] = t.to_numpy() / 100
    prest = (E_hold - 1).clip(lower=0) * (dffg + SPREAD_PRESTITO) * gc / 365
    inter = (1 - E_hold).clip(lower=0) * dtbg * gc / 365
    scambio = COSTO * dE.abs() + TASSA_SEC * (-dE).clip(lower=0)
    lordo = E_hold * oo
    df = pd.DataFrame({"E": E_hold, "dE": dE, "lordo": lordo, "costo_scambio": scambio, "prestito": prest, "interesse": inter, "spy": oo, "giorno_cal": gc})
    df["netto"] = df["lordo"] + df["interesse"] - df["prestito"] - df["costo_scambio"]
    df = df.iloc[prime:]
    df = df.loc[df.index >= "2016-01-04"]
    return df


# ------------------------------------------------------------------ valutazione
def anni_neg(x: pd.Series) -> list:
    return [int(a) for a, g in x.groupby(x.index.year) if not g.mean() > 0]


def valuta(v: int, df: pd.DataFrame, tutti: list, p36: pd.Series | None) -> dict:
    x, spy = df["netto"], df["spy"]
    ex = E.esame(x, spy)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    vl = C.v_simmetrica(tutti)
    tutte = len(vl) < 2
    sr_prove = [g["sharpe"] for g in tutti] if tutte else vl
    pN = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    pAlt = {k: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, n) for k, n in N_ALTRO.items()}
    batte = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    neg = anni_neg(x)
    anni = len(x) / 252
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("netto non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN < E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N={N_PROVE} {pN:.2f} sotto 0,80")
    if not batte:
        motivi.append(f"non batte lo SPY (probabilita' {cs['probabilita_di_battere_lo_spy']:.2f})")
    crollo = x[spy < -0.02]
    g = lambda s: s.groupby(s.index.year)
    per_anno = lambda c: {int(a): float(z.mean() * 252) for a, z in g(df[c])}
    rot = {int(a): float(z.abs().sum()) for a, z in g(df["dE"])}
    prest_anno = {int(a): float(z.sum()) for a, z in g(df["prestito"])}
    prima, seconda = x[x.index.year <= 2019], x[x.index.year >= 2020]
    feb = df["E"].loc[:"2020-02-14"].iloc[-1]
    corr36 = float("nan")
    if p36 is not None:
        c = pd.concat([x, p36], axis=1).dropna()
        corr36 = float(c.corr().iloc[0, 1]) if len(c) > 30 else float("nan")
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "quota_media": float(df["E"].mean()), "giorni_oltre_1": int((df["E"] > 1).sum()),
            "sharpe": m["sharpe"], "sharpe_lordo": E.sharpe(df["lordo"]), "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"],
            "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto7": pN, "prob_altri_N": pAlt, "v_con_tutte": tutte,
            "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto_dello_spy": bool(cs["sharpe_piu_alto"]),
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_somma_spy": cs["misure"]["annuo_somma"], "annuo_composto_spy": cs["misure"]["annuo_composto"],
            "discesa_max_spy": cs["misure"]["discesa_max"],
            "per_anno_netto": ex["per_anno"], "per_anno_lordo": per_anno("lordo"), "per_anno_spy": per_anno("spy"), "rotazione_per_anno": rot, "prestito_per_anno": prest_anno,
            "rotazione_annua": float(df["dE"].abs().sum() / anni), "anni_non_positivi": neg, "costo_bp_giorno": float((df["costo_scambio"] + df["prestito"]).mean() * 1e4),
            "interesse_annuo": float(df["interesse"].sum() / anni),
            "sharpe_2016_2019": E.sharpe(prima), "sharpe_2020_2024": E.sharpe(seconda), "giorni_spy_sotto_2pct": int(len(crollo)),
            "rend_medio_giorni_spy_sotto_2pct_bp": float(crollo.mean() * 1e4) if len(crollo) else float("nan"),
            "quota_14_feb_2020": float(feb), "correlazione_prova36": corr36, "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()),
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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 60, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "quota_media", "sharpe_lordo", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto7",
                                              "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "rotazione_annua", "costo_bp_giorno")}}
    riga["sharpe_netto"] = _f(r["sharpe"])
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["esito"] = "passa esame" if r["passa"] else "non promettente"
    riga["note"] = "; ".join(r["motivi"])
    return riga


def serie_prova36() -> pd.Series | None:
    f = QUI.parent / "prova_036" / "risultati" / "serie_nette.csv.gz"
    if not f.exists():
        return None
    return pd.read_csv(f, index_col=0, parse_dates=True)["V1_media_dei_voti"]


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    d = carica()
    (RIS / "controllo_dati.md").write_text(controllo_dati(d), encoding="utf-8")
    sim, falliti = {}, {}
    for v, p in VARIANTI.items():
        try:
            df = conto(p, d["SPY"], d["DFF"], d["DTB3"])
            vault.controlla_serie(df)
            sim[v] = df
        except Exception as ex:
            falliti[v] = f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v]["netto"]), "giorni": len(sim[v])} for v in sim]
    p36 = serie_prova36()
    out = []
    for v in VARIANTI:
        if v in falliti:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            continue
        try:
            r = valuta(v, sim[v], tutti, p36)
        except Exception as ex:
            out.append({"variante": v, "errore": f"{ex!r}"})
            if registrare:
                registra(riga_da(v, None, f"{ex!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(v, r))
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = list(sim)
    pd.DataFrame({f"V{v}": sim[v]["netto"] for v in ok} | {"SPY": sim[ok[0]]["spy"]}).to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("inizio", sim[ok[0]].index[0].date(), "fine", sim[ok[0]].index[-1].date(), "giorni", len(sim[ok[0]]), "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100]); continue
        print(f"V{r['variante']}: netto {r['sharpe']:.2f} lordo {r['sharpe_lordo']:.2f} (SPY {r['sharpe_spy']:.2f}) annuo {r['annuo_composto']*100:.1f}% (SPY {r['annuo_composto_spy']*100:.1f}%) "
              f"t {r['t_robusto']:.2f} p7 {r['prob_sconto7']:.2f} vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        RIS.mkdir(exist_ok=True)
        (RIS / "controllo_dati.md").write_text(controllo_dati(carica()), encoding="utf-8")
        print((RIS / "controllo_dati.md").read_text(encoding="utf-8")[:2500])
    else:
        principale(registrare="--prova" not in sys.argv)
