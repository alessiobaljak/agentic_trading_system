"""Prova 56: l'incertezza dai giornali (indice giornaliero della politica economica) per decidere lo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_056.prova            # esegue le 8 varianti e le registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_056.prova --prova    # come sopra ma senza registrare (solo controllo del codice)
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
from stock.ricerca.prova_056 import scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "d18befc"
FINESTRA = 156
COSTO_LATO = 0.0001           # 0,01% per lato (regole)
TASSA_SEC = 0.0000206         # sulle vendite
N_PROVE = 8
INIZIO = pd.Timestamp("2016-01-04")
FINE = vault.FINE_SVILUPPO
SCALA = "settimane (52 decisioni l'anno, dato fino al giorno prima della decisione, ordine alla chiusura del venerdi'); conto sui giorni di borsa (252)"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto8", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy",
           "anni_non_positivi", "beta", "cambi", "costo_annuo", "esito", "note"]

VARIANTI = {
    1: {"nome": "V1_z_sopra_1_fuori", "regola": "p=0 se z>+1 altrimenti +1"},
    2: {"nome": "V2_z_sopra_1_dentro_premio", "regola": "p=+1 se z>+1 altrimenti 0"},
    3: {"nome": "V3_z_sotto_0_calma", "regola": "p=+1 se z<0 altrimenti 0"},
    4: {"nome": "V4_DZ4_sopra_1_fuori", "regola": "p=0 se DZ4>+1 altrimenti +1"},
    5: {"nome": "V5_calo_dal_picco", "regola": "p=+1 se E5<0,7*max20 e z(giorno del max)>+1 altrimenti 0"},
    6: {"nome": "V6_continuo_1_meno_z_su_2", "regola": "p=clip(1-z/2,0,1)"},
    7: {"nome": "V7_continuo_con_corto", "regola": "p=clip(-z/2,-1,+1)"},
    8: {"nome": "V8_non_spiegata_dal_VIX", "regola": "p=0 se zr>+1 altrimenti +1 (zr: residuo di log E5 su log VIX)"},
}


# ------------------------------------------------------------------ segnali (solo giorni <= c)
def serie_e5(epu: pd.Series) -> pd.Series:
    """E5(c) = media dell'indice sui 5 giorni di calendario che finiscono in c (c compreso)."""
    e = epu.asfreq("D")
    if e.isna().any() or (e <= 0).any():
        raise RuntimeError("indice con vuoti o valori non positivi")
    return e.rolling(5).mean()


def punti_settimanali(c: pd.Timestamp) -> list:
    return [c - pd.Timedelta(days=7 * k) for k in range(FINESTRA)]


def z_di(le5: pd.Series, c: pd.Timestamp) -> float:
    """z al giorno c: 156 valori di log E5 negli stessi giorni della settimana (c compreso), ddof 1."""
    x = le5.reindex(punti_settimanali(c)).to_numpy(float)
    if not np.isfinite(x).all():
        return float("nan")
    return float((x[0] - x.mean()) / x.std(ddof=1))


def v5_vix(vix: pd.Series) -> pd.Series:
    """Media delle chiusure del VIX negli ultimi 5 giorni di calendario (solo giorni di borsa) per ogni giorno di calendario."""
    g = vix.reindex(pd.date_range(vix.index[0], vix.index[-1], freq="D"))
    return g.rolling(5, min_periods=1).mean()


def zr_di(le5: pd.Series, lv5: pd.Series, c: pd.Timestamp) -> float:
    pt = punti_settimanali(c)
    x, y = le5.reindex(pt).to_numpy(float), lv5.reindex(pt).to_numpy(float)
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        return float("nan")
    b, a = np.polyfit(y, x, 1)
    res = x - (a + b * y)
    return float(res[0] / res.std(ddof=1))


def segnali(c: pd.Timestamp, le5: pd.Series, lv5: pd.Series, e5: pd.Series) -> dict:
    """Tutti i segnali al giorno c = giorno prima della decisione (nessun dato dopo c)."""
    z = z_di(le5, c)
    dz4 = z - z_di(le5, c - pd.Timedelta(days=28))
    fin = e5.loc[c - pd.Timedelta(days=19):c]
    s_max = fin[fin == fin.max()].index[-1]
    return {"z": z, "DZ4": dz4, "zr": zr_di(le5, lv5, c), "calo": bool(e5.loc[c] < 0.7 * fin.max()), "z_picco": z_di(le5, s_max)}


def peso(v: int, s: dict) -> float:
    z = s["z"]
    if v == 1:
        return 0.0 if z > 1 else 1.0
    if v == 2:
        return 1.0 if z > 1 else 0.0
    if v == 3:
        return 1.0 if z < 0 else 0.0
    if v == 4:
        return 0.0 if s["DZ4"] > 1 else 1.0          # DZ4 non calcolabile (prime 3 settimane del 2016, storia da 2013): ramo "altrimenti" (VERIFICA.md 14)
    if v == 5:
        return 1.0 if (s["calo"] and s["z_picco"] > 1) else 0.0   # z_picco non calcolabile: ramo "altrimenti" (VERIFICA.md 14)
    if v == 6:
        return float(np.clip(1 - z / 2, 0, 1))
    if v == 7:
        return float(np.clip(-z / 2, -1, 1))
    return 0.0 if s["zr"] > 1 else 1.0


# ------------------------------------------------------------------ calendario
def giorni_decisione(giorni_borsa: pd.DatetimeIndex) -> list:
    """Per ogni venerdi' nominale con ordine in [INIZIO, FINE]: l'ultimo giorno di borsa <= venerdi' (venerdi' festa: il giorno aperto prima)."""
    out = []
    ven = pd.date_range(INIZIO, FINE, freq="W-FRI")
    for f in ven:
        i = giorni_borsa.searchsorted(f, side="right") - 1
        d = giorni_borsa[i]
        if d >= INIZIO and (not out or d != out[-1]):
            out.append(d)
    return out


def giorno_dati(d: pd.Timestamp) -> pd.Timestamp:
    """Ultimo giorno di calendario usabile per la decisione del giorno d: il giorno prima (il giovedi' per il venerdi')."""
    return pd.Timestamp(d).normalize() - pd.Timedelta(days=1)


def eventi(v: int, dec: list, sig: dict) -> pd.Series:
    ev = {}
    for d in dec:
        s = sig[d]
        if not all(np.isfinite(s[k]) for k in ("z", "zr")):
            raise RuntimeError(f"segnale non calcolabile il {d.date()}")
        ev[d] = peso(v, s)
    return pd.Series(ev).sort_index()


def rendimenti(ev: pd.Series, spy: pd.Series) -> pd.DataFrame:
    """Serie giornaliera dal primo ordine. Il peso nuovo guadagna dal giorno dopo l'ordine; costo come la prova 49."""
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
    for p, f in (("34", "prova_034/risultati/serie_nette.csv.gz"), ("36", "prova_036/risultati/serie_nette.csv.gz")):
        d = pd.read_csv(R / f, index_col=0, parse_dates=True)
        for c in d.columns:
            altre[f"{p}:{c}"] = d[c]
    d = pd.read_csv(R / "prova_050/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)
    altre["50:B3_VIX9D_sopra_VIX_fuori"] = d["B3_VIX9D_sopra_VIX_fuori"]
    for p in ("049", "053"):
        d = pd.read_csv(R / f"prova_{p}/risultati/rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
        for c in d.columns:
            if c != "SPY":
                altre[f"{int(p)}:v{c}"] = d[c]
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
    resto = x[x.index.year != 2020]
    resto_s = s[s.index.year != 2020]
    resto2 = x[~x.index.year.isin([2020, 2022])]
    resto2_s = s[~s.index.year.isin([2020, 2022])]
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
            "composto_2018_2020_2022": anno, "composto_spy_2018_2020_2022": anno_spy, "annuo_composto_senza_2020": comp_ann(resto),
            "annuo_composto_spy_senza_2020": comp_ann(resto_s), "annuo_composto_senza_2020_2022": comp_ann(resto2),
            "annuo_composto_spy_senza_2020_2022": comp_ann(resto2_s), "sharpe_senza_2020": E.sharpe(resto), "sharpe_spy_senza_2020": E.sharpe(resto_s),
            "cambi": cambi, "peso_medio": float(w.mean()), "ordini_a_zero": int((w == 0).sum()),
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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 56, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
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
    e5 = serie_e5(scarica.epu())
    le5 = np.log(e5)
    lv5 = np.log(v5_vix(scarica.vix()))
    dec = giorni_decisione(giorni)
    sig = {d: segnali(giorno_dati(d), le5, lv5, e5) for d in dec}
    pd.DataFrame(sig).T.assign(dati_fino_a=[giorno_dati(d) for d in dec]).to_csv(RIS / "segnali_per_decisione.csv")
    sim, falliti = {}, {}
    for v in VARIANTI:
        try:
            ev = eventi(v, dec, sig)
            df = rendimenti(ev, spy)
            vault.controlla_serie(df)
            sim[v] = (df, ev)
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v][0]["netto"]), "giorni": len(sim[v][0])} for v in sim]
    out = []
    for v in VARIANTI:
        if v in falliti:
            out.append({"variante": v, "errore": falliti[v]})
            if registrare:
                registra(riga_da(v, None, falliti[v]))
            continue
        df, ev = sim[v]
        try:
            r = valuta(v, df, ev, spy, tutti)
            r["correlazioni"] = correlazioni_altre(df["netto"])
        except Exception as e:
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
    pd.concat({v: sim[v][1] for v in ok}, axis=1).to_csv(RIS / "pesi_per_ordine.csv")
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
