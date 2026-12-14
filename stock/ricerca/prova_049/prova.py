"""Prova 49: la posizione dei grandi speculatori nei futures (CFTC) per decidere lo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_049.prova            # esegue le 8 varianti e le registra in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_049.prova --prova    # come sopra ma senza registrare (solo controllo del codice)
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import json
import math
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
from stock.ricerca.prova_049.scarica import CODICI, scarica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
FINESTRA = 156
COSTO_LATO = 0.00015          # 1,5 punti base all'asta di chiusura (prova 30)
TASSA_SEC = 0.0000206         # sulle vendite (prove 18-29)
N_PROVE = 8
TITOLI_DI_STATO = ["042601", "044601", "043602", "020601", "020604"]
COLONNE = ["ora_utc", "prova", "variante", "descrizione", "commit_regole", "seme", "giorni", "mesi", "sharpe", "annuo_somma", "t_robusto",
           "prob_sconto8", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "anni_non_positivi", "beta", "discesa_max", "cambi",
           "costo_annuo", "esito"]

DESCRIZIONI = {
    1: "fondi con leva S&P, contro la folla, p=clip(-z/2)", 2: "come 1, solo comprato", 3: "fondi con leva S&P, con la folla, p=clip(+z/2)",
    4: "gestori di patrimoni S&P, contro la folla", 5: "gestori di patrimoni S&P, con la folla",
    6: "intermediari S&P, con la folla", 7: "fondi con leva sui titoli di Stato (5 scadenze), contro, sullo SPY", 8: "media di p1 e p6"}


# ------------------------------------------------------------------ calendario
_FEST = USFederalHolidayCalendar()


def festa_federale(giorno: pd.Timestamp) -> bool:
    g = pd.Timestamp(giorno).normalize()
    return g in _FEST.holidays(start=g - pd.Timedelta(days=1), end=g + pd.Timedelta(days=1))


def pubblicazione(data_rapporto) -> pd.Timestamp:
    """Venerdì della settimana di calendario della data del rapporto; se è festa federale, il lunedì dopo (VERIFICA.md punto 1)."""
    d = pd.Timestamp(data_rapporto).normalize()
    venerdi = d + pd.Timedelta(days=int((4 - d.dayofweek) % 7))
    return venerdi + pd.Timedelta(days=3) if festa_federale(venerdi) else venerdi


def giorno_ordine(lunedi, giorni_borsa: pd.DatetimeIndex):
    """Primo giorno di borsa >= lunedì (VERIFICA.md punto 2); None se oltre l'ultimo giorno."""
    i = giorni_borsa.searchsorted(pd.Timestamp(lunedi))
    return giorni_borsa[i] if i < len(giorni_borsa) else None


# ------------------------------------------------------------------ segnali
def netta(d: pd.DataFrame, operatore: str) -> pd.Series:
    col = {"lev": ("lev_money_positions_long", "lev_money_positions_short"), "am": ("asset_mgr_positions_long", "asset_mgr_positions_short"),
           "dealer": ("dealer_positions_long_all", "dealer_positions_short_all")}[operatore]
    return ((d[col[0]] - d[col[1]]) / d["open_interest_all"]).set_axis(d["data"])


def netta_stato() -> pd.Series:
    lun = cor = oi = 0
    for c in TITOLI_DI_STATO:
        d = scarica(c).set_index("data")
        lun = lun + d["lev_money_positions_long"]
        cor = cor + d["lev_money_positions_short"]
        oi = oi + d["open_interest_all"]
    return ((lun - cor) / oi).dropna()


def punteggi_noti(n: pd.Series) -> pd.DataFrame:
    """Per ogni rapporto: pubblicazione e z con gli ultimi 156 rapporti (il corrente compreso, ddof 1; servono tutti i 156)."""
    n = n.sort_index()
    z = (n - n.rolling(FINESTRA).mean()) / n.rolling(FINESTRA).std(ddof=1)
    return pd.DataFrame({"z": z, "pubblicazione": [pubblicazione(x) for x in n.index]}, index=n.index)


def z_per_lunedi(tab: pd.DataFrame, lunedi) -> float:
    """z dell'ultimo rapporto con pubblicazione strettamente prima del lunedì (NaN se non c'è o la finestra non è piena)."""
    ok = tab[tab["pubblicazione"] < pd.Timestamp(lunedi)]
    return float(ok["z"].iloc[-1]) if len(ok) else float("nan")


def pesi_ordini(tab: pd.DataFrame, giorni_borsa: pd.DatetimeIndex, f) -> pd.Series:
    """Peso deciso ogni lunedì (indice = giorno dell'ordine). NaN = finestra non ancora piena."""
    out = {}
    lun = pd.date_range(giorni_borsa[0], giorni_borsa[-1], freq="W-MON")
    for m in lun:
        t = giorno_ordine(m, giorni_borsa)
        if t is None:
            continue
        z = z_per_lunedi(tab, m)
        out[t] = f(z) if np.isfinite(z) else float("nan")
    return pd.Series(out).sort_index()


def contro(z):
    return float(np.clip(-z / 2, -1, 1))


def con(z):
    return float(np.clip(z / 2, -1, 1))


# ------------------------------------------------------------------ rendimenti
def rendimenti(pesi: pd.Series, spy: pd.Series) -> pd.DataFrame:
    """Serie giornaliera della posizione dal primo ordine con peso. Colonne: lordo, costo, netto, peso (in vigore nel giorno)."""
    pesi = pesi.dropna()
    giorni = spy.index
    t0 = pesi.index[0]
    idx = giorni[giorni >= t0]
    lordo = pd.Series(0.0, index=idx)
    costo = pd.Series(0.0, index=idx)
    peso = pd.Series(0.0, index=idx)
    ordini = list(pesi.index)
    w_vecchio = 0.0
    for k, t in enumerate(ordini):
        w = float(pesi.loc[t])
        if k > 0:
            R = float((1 + spy.loc[ordini[k - 1]:t].iloc[1:]).prod() - 1)       # rendimento del periodo tenuto
            w_der = w_vecchio * (1 + R) / (1 + w_vecchio * R)
        else:
            w_der = 0.0
        scambiato = abs(w - w_der)
        venduto = max(w_der - w, 0.0)
        costo.loc[t] = COSTO_LATO * scambiato + TASSA_SEC * venduto
        fine = ordini[k + 1] if k + 1 < len(ordini) else idx[-1]
        tenuti = idx[(idx > t) & (idx <= fine)]
        lordo.loc[tenuti] = w * spy.loc[tenuti]
        peso.loc[tenuti] = w
        w_vecchio = w
    return pd.DataFrame({"lordo": lordo, "costo": costo, "netto": lordo - costo, "peso": peso})


def mensile(x: pd.Series) -> pd.Series:
    return (1 + x).groupby([x.index.year, x.index.month]).prod() - 1


# ------------------------------------------------------------------ esame
def anni_non_positivi(df: pd.DataFrame) -> tuple[list[int], list[int]]:
    """(anni con media giornaliera non positiva, anni senza peso: non giudicati)."""
    neg, zero = [], []
    for a, g in df.groupby(df.index.year):
        if not (g["peso"].abs() > 0).any():
            zero.append(int(a))
        elif not g["netto"].mean() > 0:
            neg.append(int(a))
    return neg, zero


def esegui_tutto() -> dict:
    spy_df = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(spy_df, prova=49)
    spy_df = spy_df[spy_df.index >= "2010-01-01"]
    spy = spy_df["Adj Close"].pct_change().dropna()
    giorni = pd.DatetimeIndex(spy_df.index)
    sp = scarica("13874+")
    tabs = {"lev": punteggi_noti(netta(sp, "lev")), "am": punteggi_noti(netta(sp, "am")), "dealer": punteggi_noti(netta(sp, "dealer")),
            "stato": punteggi_noti(netta_stato())}
    p = {"lev": pesi_ordini(tabs["lev"], giorni, contro), "levcon": pesi_ordini(tabs["lev"], giorni, con),
         "am": pesi_ordini(tabs["am"], giorni, contro), "amcon": pesi_ordini(tabs["am"], giorni, con),
         "dealer": pesi_ordini(tabs["dealer"], giorni, con), "stato": pesi_ordini(tabs["stato"], giorni, contro)}
    pesi = {1: p["lev"], 2: p["lev"].clip(lower=0), 3: p["levcon"], 4: p["am"], 5: p["amcon"], 6: p["dealer"], 7: p["stato"],
            8: (p["lev"] + p["dealer"]) / 2}
    # inizio comune: il primo ordine in cui TUTTE le varianti hanno un peso (stesso periodo per tutte)
    inizio = max(s.dropna().index[0] for s in pesi.values())
    serie, dati = {}, {}
    for v, w in pesi.items():
        w = w[w.index >= inizio]
        df = rendimenti(w, spy)
        serie[v], dati[v] = df, w
    return {"spy": spy, "pesi": dati, "serie": serie, "inizio": inizio, "tabs": tabs}


def valuta(v: int, ris: dict, tutti_sharpe: list[dict]) -> dict:
    df, w, spy = ris["serie"][v], ris["pesi"][v], ris["spy"]
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv = ex["misure"], ex["in_vigore"]
    neg, zero = anni_non_positivi(df)
    v_lista = C.v_simmetrica(tutti_sharpe)
    usate_tutte = len(v_lista) < 2
    sr_prove = [g["sharpe"] for g in tutti_sharpe] if usate_tutte else v_lista
    p8 = C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sr_prove, N_PROVE)
    soglia8 = C.soglia_sharpe(sr_prove, N_PROVE)
    cs = ex["confronto_spy"]
    ha_corto = bool((w < 0).any())
    batte = (cs["sharpe_piu_alto"] if ha_corto else cs["probabilita_di_battere_lo_spy"] >= E.SOGLIA_PROBABILITA)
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
        motivi.append("non batte lo SPY (" + ("Sharpe sotto lo SPY" if ha_corto else f"probabilita' {cs['probabilita_di_battere_lo_spy']:.2f} sotto 0,80") + ")")
    # accanto, senza giudicare
    s = spy.reindex(x.index)
    b = float(np.cov(x, s)[0, 1] / np.var(s, ddof=1))
    ordini = list(w.index)
    sett = []
    for k in range(1, len(ordini)):
        a, c = ordini[k - 1], ordini[k]
        sett.append(((1 + s.loc[a:c].iloc[1:]).prod() - 1, (1 + x.loc[a:c].iloc[1:]).prod() - 1))
    sett = pd.DataFrame(sett, columns=["spy", "var"])
    giu = sett[sett["spy"] < 0]
    segni = np.sign(w[w != 0]).to_numpy()
    cambi = int((segni[1:] != segni[:-1]).sum())
    mm = mensile(x)
    sh_m = float(mm.mean() / mm.std(ddof=1) * math.sqrt(12))
    anni = len(x) / 252
    return {"variante": v, "descrizione": DESCRIZIONI[v], "giorni": len(x), "mesi": int(len(mm)), "sharpe": m["sharpe"], "sharpe_mensile": sh_m,
            "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"],
            "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto8": p8, "soglia_sharpe_sconto8": soglia8, "v_con_tutte_e_8": usate_tutte,
            "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_spy": cs["misure"]["sharpe"], "annuo_spy": cs["misure"]["annuo_somma"],
            "ha_corto": ha_corto, "batte_spy_secondo_regola": bool(batte),
            "per_anno": ex["per_anno"], "anni_non_positivi": neg, "anni_senza_peso": zero, "beta": b,
            "settimane_spy_giu": int(len(giu)), "rend_medio_settimana_spy_giu": float(giu["var"].mean()) if len(giu) else float("nan"),
            "rend_medio_settimana_spy_giu_spy": float(giu["spy"].mean()) if len(giu) else float("nan"),
            "cambi": cambi, "ordini": len(w), "settimane_con_peso_zero": int((w == 0).sum()), "peso_medio": float(w.mean()),
            "costo_annuo": float(df["costo"].sum() / anni), "scambiato_annuo": float(df["costo"].sum() / anni / COSTO_LATO),
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi}


def registra(r: dict, commit: str = "5727c66"):
    nuovo = not REGISTRO.exists()
    with open(REGISTRO, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow(COLONNE)
        esito = "passa esame" if r.get("passa") else "; ".join(r.get("motivi", [])) or r.get("errore", "")
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 49, r["variante"], r.get("descrizione", ""), commit, "nessuno",
                    r.get("giorni", ""), r.get("mesi", ""), _f(r.get("sharpe")), _f(r.get("annuo_somma")), _f(r.get("t_robusto")),
                    _f(r.get("prob_sconto8")), _f(r.get("prob_senza_sconto")), _f(r.get("prob_battere_spy")), _f(r.get("sharpe_spy")),
                    ",".join(map(str, r.get("anni_non_positivi", []))), _f(r.get("beta")), _f(r.get("discesa_max")), r.get("cambi", ""),
                    _f(r.get("costo_annuo")), esito])


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    try:
        ris = esegui_tutto()
    except Exception as e:  # errore di tutta la prova: si registra per ogni variante
        if registrare:
            for v in range(1, 9):
                registra({"variante": v, "descrizione": DESCRIZIONI[v], "errore": f"errore: {e!r}"})
        raise
    tutti = []
    for v in range(1, 9):
        x = ris["serie"][v]["netto"]
        tutti.append({"sharpe": E.sharpe(x), "giorni": len(x)})
    out = []
    for v in range(1, 9):
        try:
            r = valuta(v, ris, tutti)
        except Exception as e:
            r = {"variante": v, "descrizione": DESCRIZIONI[v], "errore": f"errore: {e!r}", "passa": False}
            traceback.print_exc()
        out.append(r)
        if registrare:
            registra(r)
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    pd.DataFrame({v: ris["serie"][v]["netto"] for v in range(1, 9)} | {"SPY": ris["spy"].reindex(ris["serie"][1].index)}).to_csv(RIS / "rendimenti_giornalieri.csv")
    pd.DataFrame({v: ris["pesi"][v] for v in range(1, 9)}).to_csv(RIS / "pesi_per_ordine.csv")
    corr = pd.DataFrame({v: ris["serie"][v]["netto"] for v in range(1, 9)}).corr()
    corr.to_csv(RIS / "correlazioni.csv")
    giorni_dal = {v: int((ris["serie"][v]["peso"] != 0).sum()) for v in range(1, 9)}
    print("inizio comune", ris["inizio"].date(), "giorni", len(ris["serie"][1]))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"])
            continue
        print(f"{r['variante']}: sh {r['sharpe']:.2f} annuo {r['annuo_somma']*100:.1f}% t {r['t_robusto']:.2f} p8 {r['prob_sconto8']:.2f} "
              f"vsSPY {r['prob_battere_spy']:.2f} (SPY sh {r['sharpe_spy']:.2f}) anni neg {r['anni_non_positivi']} beta {r['beta']:.2f} "
              f"dd {r['discesa_max']*100:.0f}% cambi {r['cambi']} -> {'PASSA' if r['passa'] else 'no'}")
    return out


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
