"""Prova 52: l'attenzione del pubblico (visite di Wikipedia) per decidere lo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_052.prova            # esegue le 8 varianti e le registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_052.prova --prova    # come sopra ma senza registrare (solo controllo del codice)
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import json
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
from stock.ricerca.prova_049.prova import giorno_ordine, rendimenti, anni_non_positivi, COSTO_LATO
from stock.ricerca.prova_052.scarica import PAGINE, carica

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
N_PROVE = 8
NUCLEO = ["Recession", "Stock_market_crash", "Debt"]
INIZIO_DATI, FINE_DATI = pd.Timestamp("2015-07-01"), pd.Timestamp("2024-12-31")
COLONNE = ["ora_utc", "prova", "variante", "descrizione", "commit_regole", "seme", "giorni", "ordini", "sharpe", "annuo_somma", "t_robusto",
           "prob_sconto8", "prob_senza_sconto", "prob_battere_spy", "sharpe_spy", "anni_non_positivi", "beta", "discesa_max", "cambi",
           "costo_annuo", "esito"]
DESCRIZIONI = {
    1: "attenzione sopra la media di 3 settimane = si vende, p = media(-segno dN) sulle pagine", 2: "come 1, solo comprato o fuori",
    3: "come 1 con dN1 (una settimana di confronto)", 4: "p = clip(-Z/2, -1, +1)", 5: "come 4, solo comprato o fuori",
    6: "fuori se Z > +1, altrimenti +1", 7: "contrario (controllo): p = clip(+Z/2, -1, +1)", 8: "nucleo della paura: come 1 su Recession, Stock_market_crash, Debt"}


# ------------------------------------------------------------------ dati
def pagine_buone() -> tuple[dict, dict]:
    """(visite giornaliere complete per pagina tenuta, rapporto sulle pagine: giorni senza dato, tenuta o tolta)."""
    giorni = pd.date_range(INIZIO_DATI, FINE_DATI, freq="D")
    tenute, rapporto = {}, {}
    for p in PAGINE:
        s = carica(p)
        s = s[~s.index.duplicated()]
        mancano = int(len(giorni) - s.reindex(giorni).notna().sum())
        quota = mancano / len(giorni)
        ok = len(s) > 0 and quota <= 0.05
        rapporto[p] = {"giorni_senza_dato": mancano, "quota": quota, "tenuta": bool(ok)}
        if ok:
            tenute[p] = s.reindex(giorni).fillna(0.0)
    return tenute, rapporto


def settimanali(giornaliere: dict) -> pd.DataFrame:
    """Visite per settimana lunedì-domenica (indice = lunedì); solo settimane intere dentro 1/7/2015 - 31/12/2024."""
    d = pd.DataFrame(giornaliere)
    lun = d.index - pd.to_timedelta(d.index.dayofweek, unit="D")
    w = d.groupby(lun).sum()
    conta = d.groupby(lun).size()
    return w[conta == 7]


# ------------------------------------------------------------------ segnali
def segnali(w: pd.DataFrame) -> dict:
    """Per ogni settimana t (indice = lunedì della settimana): dN, dN1, z per pagina e Z (t esclusa dalle finestre di confronto)."""
    media3 = w.shift(1).rolling(3).mean()
    dN = w - media3
    dN1 = w - w.shift(1)
    m52 = w.shift(1).rolling(52).mean()
    s52 = w.shift(1).rolling(52).std(ddof=1)
    z = (w - m52) / s52.where(s52 > 0)
    Z = z.mean(axis=1, skipna=False)
    return {"dN": dN, "dN1": dN1, "z": z, "Z": Z}


def pesi_varianti(w: pd.DataFrame) -> dict:
    """Peso di ogni variante per settimana t (indice = lunedì della settimana misurata). Solo dalle settimane con 52 settimane di storia."""
    s = segnali(w)
    nucleo = [p for p in NUCLEO if p in w.columns]
    valide = s["z"].notna().all(axis=1) & s["dN"].notna().all(axis=1)
    p1 = (-np.sign(s["dN"])).mean(axis=1, skipna=False)
    p3 = (-np.sign(s["dN1"])).mean(axis=1, skipna=False)
    p8 = (-np.sign(s["dN"][nucleo])).mean(axis=1, skipna=False)
    Z = s["Z"]
    p4 = (-Z / 2).clip(-1, 1)
    p6 = pd.Series(np.where(Z > 1, 0.0, 1.0), index=Z.index).where(Z.notna())
    p7 = (Z / 2).clip(-1, 1)
    out = {1: p1, 2: p1.clip(lower=0), 3: p3, 4: p4, 5: p4.clip(lower=0), 6: p6, 7: p7, 8: p8}
    return {v: x.where(valide).dropna() for v, x in out.items()}


def a_ordini(p: pd.Series, giorni_borsa: pd.DatetimeIndex) -> pd.Series:
    """Settimana t completa il lunedì dopo (t + 7 giorni): ordine all'asta di chiusura del primo giorno di borsa >= quel lunedì."""
    out = {}
    for t, v in p.items():
        g = giorno_ordine(t + pd.Timedelta(days=7), giorni_borsa)
        if g is not None:
            out[g] = float(v)
    return pd.Series(out).sort_index()


# ------------------------------------------------------------------ esecuzione
def esegui_tutto() -> dict:
    spy_df = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(spy_df, prova=52)
    spy = spy_df["Adj Close"].pct_change().dropna()
    giorni = pd.DatetimeIndex(spy_df.index)
    tenute, rapporto = pagine_buone()
    if len(tenute) < 8:
        raise RuntimeError(f"solo {len(tenute)} pagine buone su 10 (servono 8): la prova non si giudica")
    w = settimanali(tenute)
    pw = pesi_varianti(w)
    ordini = {v: a_ordini(p, giorni) for v, p in pw.items()}
    serie = {v: rendimenti(o, spy) for v, o in ordini.items()}
    return {"spy": spy, "pesi": ordini, "serie": serie, "pagine": rapporto, "w": w, "Z": segnali(w)["Z"], "giorni": giorni, "tenute": list(tenute)}


def valuta(v: int, ris: dict, tutti: list, gruppi_v: list) -> dict:
    df, wv, spy = ris["serie"][v], ris["pesi"][v], ris["spy"]
    x = df["netto"]
    ex = E.esame(x, spy)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    neg, zero = anni_non_positivi(df)
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [g["sharpe"] for g in tutti] if usate_tutte else v_lista
    args = (m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"])
    p8 = C.sharpe_corretto(*args, sr_prove, N_PROVE)
    p8_tutte = C.sharpe_corretto(*args, [g["sharpe"] for g in tutti], N_PROVE)
    vf = C.v_simmetrica(gruppi_v)
    sr_f = vf if len(vf) >= 2 else [g["sharpe"] for g in gruppi_v]
    p8_fam = C.sharpe_corretto(*args, sr_f, N_PROVE) if len(sr_f) >= 2 else float("nan")
    batte = bool(cs["sharpe_piu_alto"])          # tutte le 8 hanno corto o fuori (VERIFICA.md 9)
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
        motivi.append("Sharpe sotto lo SPY")
    s = spy.reindex(x.index)
    b = float(np.cov(x, s)[0, 1] / np.var(s, ddof=1))
    od = list(wv.index)
    sett = []
    for k in range(1, len(od)):
        a, c = od[k - 1], od[k]
        sett.append(((1 + s.loc[a:c].iloc[1:]).prod() - 1, (1 + x.loc[a:c].iloc[1:]).prod() - 1))
    sett = pd.DataFrame(sett, columns=["spy", "var"])
    giu = sett[sett["spy"] < 0]
    peggiori = sett.nsmallest(20, "spy")
    segni = np.sign(wv[wv != 0]).to_numpy()
    cambi = int((segni[1:] != segni[:-1]).sum())
    anni = len(x) / 252
    return {"variante": v, "descrizione": DESCRIZIONI[v], "giorni": len(x), "ordini": len(wv), "sharpe": m["sharpe"],
            "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"],
            "t_robusto": iv["t_robusto"], "t_semplice": iv["t_semplice"], "giorni_efficaci": iv["giorni_efficaci"], "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_senza_sconto": iv["probabilita"], "prob_sconto8": p8, "prob_sconto8_V_tutte8": p8_tutte, "prob_sconto8_famiglie": p8_fam,
            "v_con_tutte_e_8": usate_tutte, "prob_battere_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_spy": cs["misure"]["sharpe"],
            "annuo_spy": cs["misure"]["annuo_somma"], "batte_spy_secondo_regola": batte, "per_anno": ex["per_anno"], "anni_non_positivi": neg,
            "anni_senza_peso": zero, "beta": b, "settimane_spy_giu": int(len(giu)),
            "rend_medio_sett_spy_giu": float(giu["var"].mean()) if len(giu) else float("nan"), "spy_medio_sett_giu": float(giu["spy"].mean()) if len(giu) else float("nan"),
            "rend_medio_20_peggiori": float(peggiori["var"].mean()), "spy_medio_20_peggiori": float(peggiori["spy"].mean()),
            "cambi": cambi, "peso_medio": float(wv.mean()), "settimane_con_peso_zero": int((wv == 0).sum()),
            "costo_annuo": float(df["costo"].sum() / anni), "scambiato_annuo": float(df["costo"].sum() / anni / COSTO_LATO),
            "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()), "motivi": motivi, "passa": not motivi}


def accanto(ris: dict) -> dict:
    """Correlazioni (non giudicano): fra le varianti, con le prove 36 e 40, di Z con il VIX."""
    RIC = QUI.parent
    X = pd.DataFrame({v: ris["serie"][v]["netto"] for v in range(1, 9)})
    out = {"fra_varianti": {str(k): v for k, v in X.corr().round(3).to_dict().items()}}
    altre = pd.concat([pd.read_csv(RIC / f"prova_{p}" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True) for p in ("036", "040")], axis=1)
    altre = altre.loc[:, ~altre.columns.duplicated()]
    out["con_36_40"] = {str(v): {str(c): float(pd.concat([X[v], altre[c]], axis=1).dropna().corr().iloc[0, 1]) for c in altre.columns} for v in X.columns}
    vix = vault.taglia(pd.read_csv(DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"]).sort_index()
    Z = ris["Z"].dropna()
    z_ord, vix_ord = {}, {}
    for t, z in Z.items():
        g = giorno_ordine(t + pd.Timedelta(days=7), ris["giorni"])
        if g is not None and g in vix.index:
            z_ord[g], vix_ord[g] = float(z), float(vix.loc[g])
    d = pd.DataFrame({"Z": pd.Series(z_ord), "VIX": pd.Series(vix_ord)})
    out["Z_vs_VIX"] = {"livello": float(d.corr().iloc[0, 1]), "variazione_settimanale": float(d.diff().corr().iloc[0, 1]), "settimane": int(len(d))}
    out["Z_vs_VIX"]["e_il_vix_con_un_altro_nome"] = bool(out["Z_vs_VIX"]["livello"] > 0.8)
    return out


# ------------------------------------------------------------------ registro
def registra(r: dict, commit: str = "879d1dc"):
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with open(REGISTRO, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow(COLONNE)
        esito = "passa esame" if r.get("passa") else "; ".join(r.get("motivi", []))
        if "errore" in r:
            esito = "FALLITA: " + r["errore"]
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 52, r["variante"], r.get("descrizione", ""), commit, "nessuno",
                    r.get("giorni", ""), r.get("ordini", ""), _f(r.get("sharpe")), _f(r.get("annuo_somma")), _f(r.get("t_robusto")),
                    _f(r.get("prob_sconto8")), _f(r.get("prob_senza_sconto")), _f(r.get("prob_battere_spy")), _f(r.get("sharpe_spy")),
                    ",".join(map(str, r.get("anni_non_positivi", []))), _f(r.get("beta")), _f(r.get("discesa_max")), r.get("cambi", ""),
                    _f(r.get("costo_annuo")), esito])


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    try:
        ris = esegui_tutto()
    except Exception as e:
        if registrare:
            for v in range(1, 9):
                registra({"variante": v, "descrizione": DESCRIZIONI[v], "errore": repr(e)})
        raise
    tutti = [{"sharpe": E.sharpe(ris["serie"][v]["netto"]), "giorni": len(ris["serie"][v]["netto"])} for v in range(1, 9)]
    gruppi_v = C.gruppi({str(v): ris["serie"][v]["netto"] for v in range(1, 9)})
    out = []
    for v in range(1, 9):
        try:
            r = valuta(v, ris, tutti, gruppi_v)
        except Exception as e:
            r = {"variante": v, "descrizione": DESCRIZIONI[v], "errore": repr(e), "passa": False}
            traceback.print_exc()
        out.append(r)
        if registrare:
            registra(r)
    acc = accanto(ris)
    (RIS / "varianti.json").write_text(json.dumps({"varianti": out, "accanto": acc, "pagine": ris["pagine"], "famiglie": gruppi_v}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    pd.DataFrame({v: ris["serie"][v]["netto"] for v in range(1, 9)} | {"SPY": ris["spy"].reindex(ris["serie"][1].index)}).to_csv(RIS / "rendimenti_giornalieri.csv")
    pd.DataFrame({v: ris["pesi"][v] for v in range(1, 9)}).to_csv(RIS / "pesi_per_ordine.csv")
    ris["w"].to_csv(RIS / "visite_settimanali.csv")
    print("pagine tenute", ris["tenute"], "| tolte", [p for p, r in ris["pagine"].items() if not r["tenuta"]])
    print("Z vs VIX:", acc["Z_vs_VIX"])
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
