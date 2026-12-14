"""Prova 55: l'ampiezza del mercato (quante azioni salgono) per decidere lo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_055.prova --ampiezza   # solo l'ampiezza e il controllo sul dato (nessun rendimento), scrive risultati/ampiezza.csv
    python3 -m stock.ricerca.prova_055.prova              # esegue le 8 varianti e le registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_055.prova --prova      # come sopra ma senza registrare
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
from stock.ricerca.dati_comuni import DATI, giornalieri_universo, universo_mensile
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "d18befc"
STORIA = 252                  # giorni di storia minimi per entrare nell'ampiezza di un giorno
COSTO_LATO = 0.0001           # 0,01% per lato (regole della prova 55)
TASSA_SEC = 0.0000206         # sulle vendite (come la prova 53)
N_PROVE = 8
FINE = vault.FINE_SVILUPPO
TENUTA_V6, TENUTA_V7 = 63, 5
GAP_EVENTO = {6: 63, 7: 21}   # giorni fra due segnali per contarli come eventi diversi (lettura mia, VERIFICA.md)
SCALA = "giorni di borsa (252 l'anno): segnale alla chiusura di t, ordine all'asta di chiusura di t+1, posizione da t+1 a t+2; ampiezza ricalcolata ogni giorno"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto8", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy",
           "anni_non_positivi", "beta", "cambi", "costo_annuo", "eventi", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_B200_sopra_05_comprato_o_fuori", "regola": "p=+1 se B200>0,5 altrimenti 0"},
    2: {"nome": "V2_B200_sopra_05_con_corto", "regola": "p=+1 se B200>0,5 altrimenti -1"},
    3: {"nome": "V3_B50_sopra_05_comprato_o_fuori", "regola": "p=+1 se B50>0,5 altrimenti 0"},
    4: {"nome": "V4_NHL_sopra_0_comprato_o_fuori", "regola": "p=+1 se NHL>0 altrimenti 0"},
    5: {"nome": "V5_ampiezza_stretta", "regola": "p=0 se S e B200(t)<B200(t-63)-0,05 altrimenti +1"},
    6: {"nome": "V6_spinta_di_Zweig", "regola": "p=+1 per 63 giorni dopo A10 da <0,40 a >0,615 entro 10 giorni, altrimenti 0"},
    7: {"nome": "V7_capitolazione", "regola": "p=+1 per 5 giorni quando B50<0,10 altrimenti 0"},
    8: {"nome": "V8_B200_a_rango", "regola": "p=clip((B200-0,5)/0,25,-1,+1)"},
}


# ------------------------------------------------------------------ ampiezza
def ampiezza(d: pd.DataFrame, u: pd.DataFrame, giorni: pd.DatetimeIndex) -> pd.DataFrame:
    """Misure del mercato alla chiusura di ogni giorno, solo con dati fino a quel giorno.

    d: formato lungo (simbolo, ora, Close, aggiustato). u: universo (mese = primo giorno del mese, simbolo): per il giorno t conta l'universo del
    mese di t (scelto con i dati del mese prima). Un'azione entra nel giorno t solo se ha almeno 252 barre fino a t compreso (t compreso).
    Colonne: B200, B50, NHL, Aday (quota di azioni in rialzo quel giorno), A10, N (azioni contate), N_universo (azioni nell'universo del mese con una barra quel giorno).
    """
    d = d.sort_values(["simbolo", "ora"]).reset_index(drop=True)
    g = d.groupby("simbolo", sort=False)["Close"]
    d["n"] = g.cumcount() + 1
    d["ma200"] = g.transform(lambda s: s.rolling(200).mean())
    d["ma50"] = g.transform(lambda s: s.rolling(50).mean())
    d["mx"] = g.transform(lambda s: s.rolling(STORIA).max())
    d["mn"] = g.transform(lambda s: s.rolling(STORIA).min())
    d["prec"] = g.shift(1)
    d["mese"] = d["ora"].dt.to_period("M").dt.to_timestamp()
    chiave = u.assign(_nel=True)
    d = d.merge(chiave, on=["mese", "simbolo"], how="left")
    d["_nel"] = d["_nel"].fillna(False).astype(bool)
    uni = d[d["_nel"]]
    n_uni = uni.groupby("ora").size()
    e = uni[uni["n"] >= STORIA]
    out = pd.DataFrame(index=pd.DatetimeIndex(giorni))
    grp = e.groupby("ora")
    out["N"] = grp.size()
    out["B200"] = grp.apply(lambda x: float((x["Close"] > x["ma200"]).mean()))
    out["B50"] = grp.apply(lambda x: float((x["Close"] > x["ma50"]).mean()))
    out["NHL"] = grp.apply(lambda x: float((x["Close"] >= x["mx"]).mean() - (x["Close"] <= x["mn"]).mean()))
    out["Aday"] = grp.apply(lambda x: float((x["Close"] > x["prec"]).mean()))
    out["N_universo"] = n_uni
    out["A10"] = out["Aday"].rolling(10).mean()
    return out


def spy_serie() -> pd.DataFrame:
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(s)
    return s


def segnali_s(spy_adj: pd.Series) -> pd.Series:
    """S(t): lo SPY (Adj Close) chiude entro il 2% dal massimo dei 252 giorni (t compreso)."""
    return spy_adj >= 0.98 * spy_adj.rolling(STORIA).max()


# ------------------------------------------------------------------ posizioni
def attiva_per(trigger: pd.Series, lunghezza: int) -> pd.Series:
    """p = 1 per `lunghezza` giorni a partire dal giorno del segnale compreso (t, t+1, ... t+lunghezza-1); i segnali si rinnovano."""
    t = trigger.fillna(False).astype(bool).to_numpy()
    v = np.zeros(len(t))
    for i in np.flatnonzero(t):
        v[i:i + lunghezza] = 1.0
    return pd.Series(v, index=trigger.index)


def posizioni(v: int, a: pd.DataFrame, spy_adj: pd.Series) -> pd.Series:
    """p(t) per ogni giorno t (NaN dove una misura manca)."""
    ok = a["B200"].notna()
    if v == 1:
        p = (a["B200"] > 0.5).astype(float)
    elif v == 2:
        p = (a["B200"] > 0.5).astype(float) * 2 - 1
    elif v == 3:
        p = (a["B50"] > 0.5).astype(float)
        ok = a["B50"].notna()
    elif v == 4:
        p = (a["NHL"] > 0).astype(float)
    elif v == 5:
        stretta = segnali_s(spy_adj.reindex(a.index)) & (a["B200"] < a["B200"].shift(63) - 0.05)
        p = 1.0 - stretta.astype(float)
        ok = a["B200"].shift(63).notna()
    elif v == 6:
        trig = (a["A10"] > 0.615) & (a["A10"].rolling(11).min() < 0.40)
        p = attiva_per(trig, TENUTA_V6)
        ok = a["A10"].notna()
    elif v == 7:
        p = attiva_per(a["B50"] < 0.10, TENUTA_V7)
        ok = a["B50"].notna()
    elif v == 8:
        p = ((a["B200"] - 0.5) / 0.25).clip(-1, 1)
    else:
        raise ValueError(v)
    return p.where(ok)


def eventi_v(v: int, p: pd.Series) -> int | None:
    """Eventi indipendenti: gli inizi di tenuta (p passa da 0 a 1) separati da almeno GAP_EVENTO giorni dal precedente."""
    if v not in GAP_EVENTO:
        return None
    inizi = np.flatnonzero(((p > 0) & (p.shift(1).fillna(0) <= 0)).to_numpy())
    n, ultimo = 0, -10 ** 9
    for i in inizi:
        if i - ultimo >= GAP_EVENTO[v]:
            n += 1
        ultimo = i
    return n


def rendimenti(p: pd.Series, spy: pd.Series, inizio_pos: int) -> pd.DataFrame:
    """Serie giornaliera. p indicizzata come spy (NaN prima di `inizio_pos` -> posizione 0). Il peso p(t) guadagna dal giorno t+2 (tenuto da chiusura t+1
    a chiusura t+2); l'ordine è alla chiusura di t+1 e il costo è sul giorno t+1. La serie comincia il giorno del primo ordine (inizio_pos + 1)."""
    P = p.reindex(spy.index).fillna(0.0).to_numpy()
    R = spy.to_numpy()
    n = len(P)
    i0 = inizio_pos + 1
    idx = spy.index[i0:]
    lordo, costo, peso = (np.zeros(len(idx)) for _ in range(3))
    for k, i in enumerate(range(i0, n)):
        w_hold = P[i - 2] if i - 2 >= 0 else 0.0                # guadagna il rendimento del giorno i
        w_old = P[i - 2] if i - 2 >= 0 else 0.0                 # peso in vigore fino alla chiusura di i-1... guadagna il giorno i
        w_new = P[i - 1]                                         # ordine alla chiusura di i: p(i-1) guadagna dal giorno i+1
        w_der = w_old * (1 + R[i]) / (1 + w_old * R[i])
        costo[k] = COSTO_LATO * abs(w_new - w_der) + TASSA_SEC * max(w_der - w_new, 0.0)
        lordo[k] = w_hold * R[i]
        peso[k] = w_hold
    return pd.DataFrame({"lordo": lordo, "costo": costo, "netto": lordo - costo, "peso": peso}, index=idx)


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


def correlazioni_altre(x: pd.Series) -> dict:
    R = QUI.parent
    altre = {}
    for p_, f in (("36", "prova_036/risultati/serie_nette.csv.gz"),):
        d = pd.read_csv(R / f, index_col=0, parse_dates=True)
        for c in d.columns:
            altre[f"{p_}:{c}"] = d[c]
    for p_ in ("049", "053"):
        d = pd.read_csv(R / f"prova_{p_}/risultati/rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
        for c in d.columns:
            if c != "SPY":
                altre[f"{int(p_)}:v{c}"] = d[c]
    out = {}
    for n, s in altre.items():
        c = pd.concat([x, s], axis=1).dropna()
        out[n] = float(c.corr().iloc[0, 1]) if len(c) > 250 and c.iloc[:, 0].std() > 0 and c.iloc[:, 1].std() > 0 else float("nan")
    return out


def valuta(v: int, df: pd.DataFrame, p: pd.Series, spy: pd.Series, tutti: list) -> dict:
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv = ex["misure"], ex["in_vigore"]
    neg, zero = anni_non_positivi(df)
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [gg["sharpe"] for gg in tutti] if usate_tutte else v_lista
    p8 = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    cs = ex["confronto_spy"]
    pv = p.dropna()
    ha_corto = bool((pv < 0).any())
    ha_fuori = bool((pv < 1).any())
    batte_prob = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte = batte_prob or (ha_fuori and cs["sharpe_piu_alto"])
    ev = eventi_v(v, p.dropna())
    motivi = []
    if v in GAP_EVENTO and ev is not None and ev < 10:
        motivi.append(f"solo {ev} eventi indipendenti: non giudicabile")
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
    anno = {a: composto(x[x.index.year == a]) for a in (2018, 2020, 2022)}
    anno_spy = {a: composto(s[s.index.year == a]) for a in (2018, 2020, 2022)}
    cambi = int((pv.diff().abs().iloc[1:] > 1e-12).sum())
    anni = len(x) / 252
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "ordini": len(x), "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"],
            "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto8": p8, "soglia_sharpe_sconto8": C.soglia_sharpe(sr_prove, N_PROVE),
            "v_con_tutte_e_8": usate_tutte, "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto_dello_spy": bool(cs["sharpe_piu_alto"]),
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_composto_spy": cs["misure"]["annuo_composto"], "discesa_spy": cs["misure"]["discesa_max"],
            "ha_corto": ha_corto, "ha_fuori_o_corto": ha_fuori, "batte_secondo_regola": bool(batte), "batte_per_probabilita": bool(batte_prob),
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "anni_senza_peso": zero, "beta": beta,
            "composto_2018_2020_2022": anno, "composto_spy_2018_2020_2022": anno_spy, "cambi": cambi, "peso_medio": float(df["peso"].mean()),
            "giorni_in_posizione": int((df["peso"].abs() > 0).sum()), "eventi": ev,
            "costo_annuo": float(df["costo"].sum() / anni), "sharpe_senza_costi": E.sharpe(df["lordo"]),
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 55, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    return {**base, **{k: _f(r[k]) for k in ("giorni", "ordini", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto8",
                                             "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "beta", "cambi", "costo_annuo", "eventi")},
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
            "esito": "passa esame" if r["passa"] else "non promettente", "note": "; ".join(r["motivi"])}


def calcola_ampiezza(giorni: pd.DatetimeIndex) -> pd.DataFrame:
    f = RIS / "ampiezza.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    d = vault.taglia(giornalieri_universo(500).set_index("ora")).reset_index()
    a = ampiezza(d[["simbolo", "ora", "Close"]], universo_mensile(500), giorni)
    RIS.mkdir(exist_ok=True)
    vault.controlla_serie(a)
    a.to_csv(f)
    return a


def controllo_dato(a: pd.DataFrame) -> list[str]:
    righe = []
    for g in ("2018-12-31", "2020-03-31"):
        r = a.loc[:g].iloc[-1]
        righe.append(f"{a.loc[:g].index[-1].date()}: B200 {r['B200']:.3f}  B50 {r['B50']:.3f}  NHL {r['NHL']:+.3f}  azioni contate {int(r['N'])} (universo con barra {int(r['N_universo'])})")
    return righe


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    spy_df = spy_serie()
    giorni = pd.DatetimeIndex(spy_df.index)
    giorni = giorni[giorni >= "2016-01-04"]
    a = calcola_ampiezza(giorni)
    for r in controllo_dato(a):
        print(r)
    if "--ampiezza" in sys.argv:
        return
    spy_adj = spy_df["Adj Close"].reindex(giorni)
    spy = spy_adj.pct_change().fillna(0.0)
    a = a.reindex(giorni)
    sim, falliti = {}, {}
    # inizio comune: primo giorno in cui tutte le misure di tutte le varianti esistono (B200 di 63 giorni prima compreso, A10 e B50)
    pieno = a[["B200", "B50", "NHL", "A10"]].notna().all(axis=1) & a["B200"].shift(63).notna()
    i_inizio = int(np.flatnonzero(pieno.to_numpy())[0])
    for v in VARIANTI:
        try:
            p = posizioni(v, a, spy_adj)
            p = p.where(np.arange(len(p)) >= i_inizio)
            df = rendimenti(p, spy, i_inizio)
            vault.controlla_serie(df)
            sim[v] = (df, p)
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v][0]["netto"]), "giorni": len(sim[v][0])} for v in sim]
    out = []
    spy_ev = spy.copy()
    for v in VARIANTI:
        r = None
        if v not in falliti:
            try:
                df, p = sim[v]
                r = valuta(v, df, p, spy_ev, tutti)
                r["correlazioni"] = correlazioni_altre(df["netto"])
            except Exception as e:
                falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
        if r is None:
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            out.append({"variante": v, "errore": falliti[v]})
            continue
        out.append(r)
        if registrare:
            registra(riga_da(v, r))
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    ok = [v for v in sim if v not in falliti]
    pd.DataFrame({v: sim[v][0]["netto"] for v in ok} | {"SPY": spy.reindex(sim[ok[0]][0].index)}).to_csv(RIS / "rendimenti_giornalieri.csv")
    pd.DataFrame({v: sim[v][1] for v in ok}).dropna(how="all").to_csv(RIS / "posizioni_per_giorno.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("inizio", sim[ok[0]][0].index[0].date(), "fine", sim[ok[0]][0].index[-1].date(), "giorni", len(sim[ok[0]][0]), "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100])
            continue
        print(f"{r['variante']}: sh {r['sharpe']:.2f} (SPY {r['sharpe_spy']:.2f}) annuo {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} p8 {r['prob_sconto8']:.2f} "
              f"vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} dd {r['discesa_max']*100:.0f}% cambi {r['cambi']} ev {r['eventi']} -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
