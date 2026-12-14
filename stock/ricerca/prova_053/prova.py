"""Prova 53: la liquidità netta della Fed (bilancio - conto del Tesoro - fondi parcheggiati) per decidere lo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_053.prova            # esegue le 8 varianti e le registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_053.prova --prova    # come sopra ma senza registrare (solo controllo del codice)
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
from pandas.tseries.holiday import USFederalHolidayCalendar

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_053.scarica import leggi

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "879d1dc"
FINESTRA = 156
COSTO_LATO = 0.00015          # 1,5 punti base all'asta di chiusura (prova 30)
TASSA_SEC = 0.0000206         # sulle vendite
N_PROVE = 8
INIZIO = pd.Timestamp("2016-01-04")
FINE = vault.FINE_SVILUPPO
SCALA = "settimane (52 decisioni l'anno, dato del mercoledi' noto il giovedi' 16:30, ordine alla chiusura del giorno di borsa dopo); conto sui giorni di borsa (252)"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto8", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy",
           "anni_non_positivi", "beta", "cambi", "costo_annuo", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_D13_sopra_0_comprato_o_fuori", "segnale": "D13", "regola": "p=+1 se D13>0 altrimenti 0"},
    2: {"nome": "V2_D13_sopra_0_con_corto", "segnale": "D13", "regola": "p=+1 se D13>0 altrimenti -1"},
    3: {"nome": "V3_D4_sopra_0_comprato_o_fuori", "segnale": "D4", "regola": "p=+1 se D4>0 altrimenti 0"},
    4: {"nome": "V4_D4_sopra_0_con_corto", "segnale": "D4", "regola": "p=+1 se D4>0 altrimenti -1"},
    5: {"nome": "V5_zD13_continuo", "segnale": "zD13", "regola": "p=clip(zD13/2,-1,+1)"},
    6: {"nome": "V6_solo_bilancio_Dw13", "segnale": "Dw13", "regola": "p=+1 se Dw13>0 altrimenti 0"},
    7: {"nome": "V7_riserve_Dr13", "segnale": "Dr13", "regola": "p=+1 se Dr13>0 altrimenti 0"},
    8: {"nome": "V8_conto_tesoro_zT4_sopra_1_fuori", "segnale": "zT4", "regola": "p=0 se zT4>+1 altrimenti +1"},
}

_FEST = USFederalHolidayCalendar()


# ------------------------------------------------------------------ calendario
def festa_federale(giorno) -> bool:
    g = pd.Timestamp(giorno).normalize()
    return g in _FEST.holidays(start=g - pd.Timedelta(days=1), end=g + pd.Timedelta(days=1))


def pubblicazione(mercoledi) -> pd.Timestamp:
    """Giovedi' dopo il mercoledi' del dato (alle 16:30); se festa federale o fine settimana, il primo giorno feriale dopo non festivo (VERIFICA.md 1)."""
    g = pd.Timestamp(mercoledi).normalize() + pd.Timedelta(days=1)
    while g.dayofweek >= 5 or festa_federale(g):
        g += pd.Timedelta(days=1)
    return g


def giorno_ordine(pub, giorni_borsa: pd.DatetimeIndex):
    """Primo giorno di borsa STRETTAMENTE dopo il giorno di pubblicazione (16:30 e' dopo l'asta di chiusura). None se oltre l'ultimo giorno."""
    i = giorni_borsa.searchsorted(pd.Timestamp(pub), side="right")
    return giorni_borsa[i] if i < len(giorni_borsa) else None


def giorno_uscita(mercoledi, giorni_borsa: pd.DatetimeIndex):
    """Venerdi' della settimana dopo (mercoledi' + 9 giorni); se non e' di borsa, l'ultimo giorno di borsa prima (VERIFICA.md 2)."""
    nominale = pd.Timestamp(mercoledi).normalize() + pd.Timedelta(days=9)
    i = giorni_borsa.searchsorted(nominale, side="right") - 1
    return giorni_borsa[i] if i >= 0 else None


# ------------------------------------------------------------------ dati e segnali
def rrp_milioni(mercoledi: pd.DatetimeIndex) -> pd.Series:
    """RRP (miliardi, giornaliero) in milioni: valore del mercoledi', se vuoto l'ultimo valore precedente; se non c'e' nessuno, 0."""
    r = leggi("RRPONTSYD").astype(float) * 1000.0
    ult = r.dropna()
    v = ult.reindex(ult.index.union(mercoledi)).ffill().reindex(mercoledi)
    return v.fillna(0.0)


def z156(x: pd.Series) -> pd.Series:
    """z con gli ultimi 156 valori che finiscono in t (t compreso, ddof 1); servono tutti i 156."""
    r = x.rolling(FINESTRA)
    return (x - r.mean()) / r.std(ddof=1)


def tabella() -> pd.DataFrame:
    walcl, tga, res = leggi("WALCL").astype(float), leggi("WTREGEN").astype(float), leggi("WRESBAL").astype(float)
    t = walcl.index
    L = walcl - tga.reindex(t) - rrp_milioni(t)
    d = pd.DataFrame({"L": L, "WALCL": walcl, "TGA": tga.reindex(t), "RES": res.reindex(t)})
    d["D13"] = d["L"] - d["L"].shift(13)
    d["D4"] = d["L"] - d["L"].shift(4)
    d["Dw13"] = d["WALCL"] - d["WALCL"].shift(13)
    d["Dr13"] = d["RES"] - d["RES"].shift(13)
    d["zD13"] = z156(d["D13"])
    d["zT4"] = z156(d["TGA"] - d["TGA"].shift(4))
    return d


def peso(v: int, r: pd.Series) -> float:
    """Peso di una settimana (riga della tabella); NaN se il segnale non e' calcolabile."""
    s = VARIANTI[v]["segnale"]
    x = r[s]
    if not np.isfinite(x):
        return float("nan")
    if v in (1, 3, 6, 7):
        return 1.0 if x > 0 else 0.0
    if v in (2, 4):
        return 1.0 if x > 0 else -1.0
    if v == 5:
        return float(np.clip(x / 2, -1, 1))
    return 0.0 if x > 1 else 1.0


def eventi(v: int, tab: pd.DataFrame, giorni: pd.DatetimeIndex) -> tuple[pd.Series, pd.DataFrame]:
    """Serie (giorno -> peso nuovo) con ordini e uscite fuori ordine; tabella dei giorni per settimana."""
    ev, righe = {}, []
    tt = list(tab.index)
    ordini = []
    for k, t in enumerate(tt):
        pub = pubblicazione(t)
        e = giorno_ordine(pub, giorni)
        if e is None or e < INIZIO or e > FINE:
            continue
        ordini.append((k, t, pub, e))
    for j, (k, t, pub, e) in enumerate(ordini):
        w = peso(v, tab.iloc[k])
        if not np.isfinite(w):
            raise RuntimeError(f"segnale non calcolabile il {t.date()}")
        x = giorno_uscita(t, giorni)
        ev[e] = w
        righe.append({"mercoledi": t, "pubblicazione": pub, "ordine": e, "uscita": x, "peso": w})
        prossimo = ordini[j + 1][3] if j + 1 < len(ordini) else None
        if prossimo is not None and x is not None and e < x < prossimo:
            ev[x] = 0.0            # posizione chiusa prima dell'ordine nuovo (venerdi' chiuso, pubblicazione slittata)
    return pd.Series(ev).sort_index(), pd.DataFrame(righe)


def rendimenti(ev: pd.Series, spy: pd.Series) -> pd.DataFrame:
    """Serie giornaliera dal primo ordine. Colonne: lordo, costo, netto, peso. Peso nuovo guadagna dal giorno dopo l'ordine; costo come la prova 49."""
    giorni = spy.index
    idx = giorni[(giorni >= ev.index[0]) & (giorni <= FINE)]
    lordo, costo, peso_ = (pd.Series(0.0, index=idx) for _ in range(3))
    prec, w_vecchio = None, 0.0
    ordini = list(ev.index)
    for k, t in enumerate(ordini):
        w = float(ev.loc[t])
        if prec is None:
            w_der = 0.0
        else:
            R = float((1 + spy.loc[prec:t].iloc[1:]).prod() - 1)
            w_der = w_vecchio * (1 + R) / (1 + w_vecchio * R)
        costo.loc[t] = COSTO_LATO * abs(w - w_der) + TASSA_SEC * max(w_der - w, 0.0)
        fine = ordini[k + 1] if k + 1 < len(ordini) else idx[-1]
        tenuti = idx[(idx > t) & (idx <= fine)]
        lordo.loc[tenuti] = w * spy.loc[tenuti]
        peso_.loc[tenuti] = w
        prec, w_vecchio = t, w
    return pd.DataFrame({"lordo": lordo, "costo": costo, "netto": lordo - costo, "peso": peso_})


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
    for p, f in (("36", "prova_036/risultati/serie_nette.csv.gz"), ("40", "prova_040/risultati/serie_nette.csv.gz")):
        d = pd.read_csv(R / f, index_col=0, parse_dates=True)
        for c in d.columns:
            altre[f"{p}:{c}"] = d[c]
    d = pd.read_csv(R / "prova_049/risultati/rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    for c in d.columns:
        if c != "SPY":
            altre[f"49:v{c}"] = d[c]
    out = {}
    for n, s in altre.items():
        c = pd.concat([x, s], axis=1).dropna()
        out[n] = float(c.corr().iloc[0, 1]) if len(c) > 250 and c.iloc[:, 0].std() > 0 and c.iloc[:, 1].std() > 0 else float("nan")
    return out


def valuta(v: int, df: pd.DataFrame, w: pd.Series, spy: pd.Series, tutti: list) -> dict:
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv = ex["misure"], ex["in_vigore"]
    neg, zero = anni_non_positivi(df)
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [g["sharpe"] for g in tutti] if usate_tutte else v_lista
    p8 = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    cs = ex["confronto_spy"]
    ha_corto = bool((w < 0).any())
    ha_fuori = bool((w < 1).any())
    batte_prob = cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA
    batte = batte_prob or (ha_fuori and cs["sharpe_piu_alto"])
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
    anno = {a: composto(x[x.index.year == a]) for a in (2018, 2020, 2022)}
    anno_spy = {a: composto(s[s.index.year == a]) for a in (2018, 2020, 2022)}
    resto = x[~x.index.year.isin([2020, 2022])]
    resto_s = s[~s.index.year.isin([2020, 2022])]
    comp_ann = lambda y: float((1 + y).prod() ** (252 / len(y)) - 1)
    cambi = int((w.diff().abs().iloc[1:] > 1e-12).sum())
    anni = len(x) / 252
    return {"variante": v, **VARIANTI[v], "giorni": len(x), "ordini": len(w), "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"],
            "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "volatilita": m["volatilita"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto8": p8, "soglia_sharpe_sconto8": C.soglia_sharpe(sr_prove, N_PROVE),
            "v_con_tutte_e_8": usate_tutte, "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_piu_alto_dello_spy": bool(cs["sharpe_piu_alto"]),
            "sharpe_spy": cs["misure"]["sharpe"], "annuo_composto_spy": cs["misure"]["annuo_composto"], "discesa_spy": cs["misure"]["discesa_max"],
            "ha_corto": ha_corto, "ha_fuori_o_corto": ha_fuori, "batte_secondo_regola": bool(batte), "batte_per_probabilita": bool(batte_prob),
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "anni_senza_peso": zero, "beta": beta,
            "composto_2018_2020_2022": anno, "composto_spy_2018_2020_2022": anno_spy, "annuo_composto_senza_2020_2022": comp_ann(resto),
            "annuo_composto_spy_senza_2020_2022": comp_ann(resto_s), "cambi": cambi, "peso_medio": float(w.mean()), "ordini_a_zero": int((w == 0).sum()),
            "ordini_corti": int((w < 0).sum()), "giorni_con_peso": int((df["peso"].abs() > 0).sum()),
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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 53, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    return {**base, **{k: _f(r[k]) for k in ("giorni", "ordini", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto8",
                                             "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "beta", "cambi", "costo_annuo")},
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
            "esito": "passa esame" if r["passa"] else "non promettente", "note": "; ".join(r["motivi"])}


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    spy_df = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(spy_df)
    spy = spy_df["Adj Close"].pct_change().dropna()
    giorni = pd.DatetimeIndex(spy_df.index)
    tab = tabella()
    sim, falliti = {}, {}
    for v in VARIANTI:
        try:
            ev, cal = eventi(v, tab, giorni)
            df = rendimenti(ev, spy)
            vault.controlla_serie(df)
            sim[v] = (df, ev, cal)
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v][0]["netto"]), "giorni": len(sim[v][0])} for v in sim]
    out = []
    for v in VARIANTI:
        if v in falliti:
            r = None
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            out.append({"variante": v, "errore": falliti[v]})
            continue
        df, ev, cal = sim[v]
        try:
            r = valuta(v, df, ev.where(ev.index.isin(cal["ordine"])).dropna(), spy, tutti)
            r["correlazioni"] = correlazioni_altre(df["netto"])
            r["giorni_pubblicazione_non_giovedi"] = int((cal["pubblicazione"].dt.dayofweek != 3).sum())
            r["uscite_prima_dell_ordine"] = int(len(ev) - len(cal))
        except Exception as e:
            r = None
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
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
    pd.concat({v: sim[v][2].set_index("ordine")["peso"] for v in ok}, axis=1).to_csv(RIS / "pesi_per_ordine.csv")
    sim[ok[0]][2].to_csv(RIS / "calendario_ordini.csv", index=False)
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    print("inizio", sim[ok[0]][0].index[0].date(), "fine", sim[ok[0]][0].index[-1].date(), "giorni", len(sim[ok[0]][0]), "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:100])
            continue
        print(f"{r['variante']}: sh {r['sharpe']:.2f} (SPY {r['sharpe_spy']:.2f}) annuo {r['annuo_composto']*100:.1f}% t {r['t_robusto']:.2f} p8 {r['prob_sconto8']:.2f} "
              f"vsSPY {r['prob_battere_spy']:.2f} anni neg {r['anni_non_positivi']} beta {r['beta']:.2f} dd {r['discesa_max']*100:.0f}% cambi {r['cambi']} -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
