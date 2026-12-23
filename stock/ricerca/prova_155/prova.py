"""Prova 155: indice del sentimento speculativo (Davies 2022) sulla quota di SPY. Regole: REGOLE.md; letture: AMBIGUITA.md.
Sviluppo: nessun dato dal 2025. Lancio dalla radice (dopo scarica.py): PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_155.prova"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SEME, GIORNI, SEC, PERMUTAZIONI = 155, 252, 20.6e-6, 1000
LUNGHI, CORTI = ["SSO", "QLD", "DDM"], ["SDS", "QID", "DXD"]
MIN_COPPIE = 36
COSTO = {"SPY": 0.0002, "SSO": 0.0005}
PARI = 1e-9   # «discesa non peggiore»: a parità (stesse quote dello SPY nel crollo) l'arrotondamento dava differenze di 3e-16
PERIODI = {"2016-2024": ("2016-01-01", "2024-12-31"), "2019-2024": ("2019-01-01", "2024-12-31"),
           "2010-2015": ("2010-01-01", "2015-12-31")}
VARIANTI = {"V1": ("M", "soglie"), "V2": ("M", "continua"), "V3": ("M", "meno"), "V4": ("M", "piu"), "V5": ("W", "soglie"),
            "V6": ("M", "soglie, solo prezzo")}


# ---------------- dati e segnale
def carica():
    quote = {s: pd.read_csv(DATI / f"proshares_{s}.csv", index_col=0, parse_dates=True)["Shares Outstanding (000)"].astype(float)
             for s in LUNGHI + CORTI}
    y = {s: pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)["AdjClose"] for s in ["SPY", "SSO", "VIX"]}
    return quote, y


def calendario_periodi(cal: pd.DatetimeIndex, freq: str) -> pd.DataFrame:
    """Una riga per mese (M) o settimana (W): P = penultimo giorno di borsa, T0 = ultimo. La settimana spezzata a fine dati si toglie."""
    g = pd.Series(cal, index=cal).groupby(cal.to_period("M" if freq == "M" else "W-SUN"))
    righe = [(per, d.iloc[-2], d.iloc[-1]) for per, d in g if len(d) >= 2]
    t = pd.DataFrame(righe, columns=["periodo", "P", "T0"]).set_index("periodo")
    if freq == "W" and t.index[-1].end_time.normalize() > cal[-1] + pd.Timedelta(days=2):
        t = t.iloc[:-1]
    return t


def netto_di(quote: dict, t: pd.DataFrame) -> pd.Series:
    P = pd.DatetimeIndex(t["P"])
    P = P[P >= "2006-09-01"]
    netto = 0.0
    for s in LUNGHI + CORTI:
        q = quote[s].reindex(P)
        netto = netto + (1.0 if s in LUNGHI else -1.0) * (q / q.shift(1) - 1.0)
    netto = netto[netto.index >= "2006-10-01"]
    assert not netto.isna().any()
    return netto


def z_resti(netto: pd.Series) -> pd.Series:
    """z(m) = resto del mese m / deviazione dei resti, con la stima AR(1) sulle sole coppie fino a m."""
    v = netto.to_numpy(float)
    z = np.full(len(v), np.nan)
    for m in range(MIN_COPPIE, len(v)):
        x, y = v[:m], v[1:m + 1]
        g, a = np.polyfit(x, y, 1)
        r = y - a - g * x
        z[m] = r[-1] / r.std(ddof=1)
    return pd.Series(z, index=netto.index)


def z_prezzo(spy_adj: pd.Series, t: pd.DataFrame, togli_media=False) -> pd.Series:
    P = pd.DatetimeIndex(t["P"])
    P = P[P >= "2006-09-01"]
    r = spy_adj.reindex(P).pct_change()
    r = r[r.index >= "2006-10-01"]
    v = r.to_numpy(float)
    z = np.full(len(v), np.nan)
    for m in range(MIN_COPPIE, len(v)):
        s = v[:m + 1]
        z[m] = -(v[m] - (s.mean() if togli_media else 0.0)) / s.std(ddof=1)
    return pd.Series(z, index=r.index)


def quota(z: pd.Series, regola: str) -> pd.Series:
    z = z.dropna()
    if regola == "continua":
        e = (1 - 0.3 * z).clip(0.5, 1.5)
    else:
        e = pd.Series(1.0, index=z.index)
        if regola != "piu":
            e[z > 0.5] = 0.5
        if regola != "meno":
            e[z < -0.5] = 1.5
    return e


def per_T0(e: pd.Series, t: pd.DataFrame) -> pd.Series:
    mappa = dict(zip(t["P"], t["T0"]))
    return pd.Series(e.to_numpy(), index=pd.DatetimeIndex([mappa[p] for p in e.index]))


def segnali(quote, y):
    cal = y["SPY"].index
    T = {f: calendario_periodi(cal, f) for f in ("M", "W")}
    Z = {"M": z_resti(netto_di(quote, T["M"])), "W": z_resti(netto_di(quote, T["W"])),
         "prezzo": z_prezzo(y["SPY"], T["M"]), "prezzo_senza_media": z_prezzo(y["SPY"], T["M"], True)}
    obiettivi = {}
    for nome, (f, regola) in VARIANTI.items():
        z = Z["prezzo"] if nome == "V6" else Z[f]
        obiettivi[nome] = per_T0(quota(z, "soglie" if nome == "V6" else regola), T[f])
    obiettivi["V6_senza_media"] = per_T0(quota(Z["prezzo_senza_media"], "soglie"), T["M"])
    return T, Z, obiettivi


# ---------------- conto
def pesi(e: float):
    return (e, 0.0) if e <= 1 else (2 - e, e - 1)


def simula(cal, r_spy, r_sso, cassa, obiettivi: pd.Series, inizio, fine, ritardo=0, solo_cambi=False, costo_sso=None, con_costi=True):
    """obiettivi: quota e decisa per la chiusura di T0. Si parte in contanti; il primo acquisto è all'ultima chiusura prima di `inizio`
    e il suo costo va nel primo giorno. Torna (rendimenti, costo in frazione del conto, volume scambiato, ordini) per giorno."""
    csso = COSTO["SSO"] if costo_sso is None else costo_sso
    tassi = (COSTO["SPY"], csso) if con_costi else (0.0, 0.0)
    sec = SEC if con_costi else 0.0
    i0 = int(cal.searchsorted(pd.Timestamp(inizio))) - 1
    i1 = int(cal.searchsorted(pd.Timestamp(fine), side="right"))
    giorno_ordine = {int(cal.get_loc(d)) + ritardo: float(e) for d, e in obiettivi.items() if int(cal.get_loc(d)) + ritardo < len(cal)}
    primi = [i for i in giorno_ordine if i <= i0]
    a, b = r_spy.to_numpy(float), r_sso.reindex(cal).to_numpy(float)
    c = cassa.reindex(cal).to_numpy(float)
    S = L = 0.0
    K, ultimo = 1.0, None
    n = i1 - i0
    x, costo, vol, ordini = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    for j, t in enumerate(range(i0, i1)):
        prima = S + L + K
        if j:
            S *= 1 + a[t]
            if L:
                L *= 1 + b[t]
            K *= 1 + c[t]
        e = giorno_ordine[max(primi)] if j == 0 else giorno_ordine.get(t)
        if e is not None and not (solo_cambi and ultimo is not None and e == ultimo):
            V = S + L + K
            ws, wl = pesi(e)
            k = 0.0
            for _ in range(8):
                ds, dl = ws * (V - k) - S, wl * (V - k) - L
                k = abs(ds) * tassi[0] + abs(dl) * tassi[1] + (max(-ds, 0.0) + max(-dl, 0.0)) * sec
            S, L = S + ds, L + dl
            K = V - k - S - L
            costo[j], vol[j] = k / V, (abs(ds) + abs(dl)) / V
            ordini[j] = (abs(ds) > 1e-12) + (abs(dl) > 1e-12)
            ultimo = e
        x[j] = (S + L + K) / prima - 1
    x[1] = (1 + x[0]) * (1 + x[1]) - 1
    for q in (costo, vol, ordini):
        q[1] += q[0]
    i = cal[i0 + 1:i1]
    return tuple(pd.Series(q[1:], index=i) for q in (x, costo, vol, ordini))


# ---------------- misure
def annuo(x):
    return float(np.prod(1 + np.asarray(x)) ** (GIORNI / len(x)) - 1)


def discesa(x):
    eq = np.r_[1.0, np.cumprod(1 + np.asarray(x))]
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def misure(x, spy, c):
    e = E.esame(x, spy, contanti=c)
    iv = e["in_vigore"]
    mc = e["confronto_spy"]["misure"]
    r_tetto = min(iv["rapporto"], 1.0)
    t_tetto = e["misure"]["sharpe"] * np.sqrt(round(len(x) * r_tetto) / GIORNI)
    composti = (1 + (x - c.reindex(x.index))).groupby(x.index.year).prod() - 1
    return {"giorni": len(x), "annuo": annuo(x), "discesa": discesa(x), "annuo_spy": annuo(spy), "discesa_spy": discesa(spy),
            "sharpe": e["misure"]["sharpe"], "sharpe_spy": mc["sharpe"], "t": iv["t_robusto"], "t_tetto": float(t_tetto),
            "rapporto_varianze": iv["rapporto"], "p_fortuna": iv["probabilita"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "anni_neg": ",".join(map(str, e["esame"]["anni_non_positivi"])),
            "anni_neg_composto": ",".join(str(a) for a, v in composti.items() if v <= 0),
            "esame": e["esame"]["passa_esame_e_confronto"], "motivi": "; ".join(e["esame"]["motivi"]),
            "criterio": bool(annuo(x) > annuo(spy) and discesa(x) >= discesa(spy) - PARI),
            "beta": float(np.cov(x, spy)[0, 1] / np.var(spy, ddof=1))}


COL = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "periodo", "giorni",
       "operazioni_anno", "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto",
       "anni_non_positivi", "costi_anno", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]


def registra(nome, par, m=None, periodo="2016-2024", note="", esito=None):
    par_s = json.dumps(par, sort_keys=True)
    r = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 155, "variante": nome, "parametri": par_s,
         "impronta_parametri": hashlib.sha1(par_s.encode()).hexdigest()[:10],
         "scala_di_tempo": "settimane" if nome == "V5" else "mesi",
         "commit": "codice non committato (regole committate dalla sessione principale)", "seme": SEME, "periodo": periodo,
         "esito": esito or "ok", "note": note + "; secondo giro: corretto il confronto delle discese uguali"}
    if m:
        r.update({"giorni": m["giorni"], "operazioni_anno": m["operazioni_anno"], "annuo_conto": round(m["annuo"], 5),
                  "discesa": round(m["discesa"], 5), "annuo_spy": round(m["annuo_spy"], 5), "discesa_spy": round(m["discesa_spy"], 5),
                  "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2),
                  "anni_non_positivi": m["anni_neg"], "costi_anno": round(m["costi_anno"], 6), "prob_batte_spy": round(m["p_spy"], 3),
                  "criterio_proprietario": m["criterio"], "esame": m["esame"],
                  "esito": esito or (("passa" if m["esame"] else "non passa") + " esame; criterio " + ("si'" if m["criterio"] else "no"))})
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


def principale():
    RIS.mkdir(exist_ok=True)
    quote, y = carica()
    cal = y["SPY"].index
    r_spy, r_sso = y["SPY"].pct_change(), y["SSO"].pct_change()
    c = contanti_giornalieri(cal)
    T, Z, ob = segnali(quote, y)

    def conto(nome_ob, periodo, **kw):
        a, b = ("2016-01-01", "2024-12-31") if periodo == "2019-2024" else PERIODI[periodo]
        x, costo, vol, ordini = simula(cal, r_spy, r_sso, c, ob[nome_ob], a, b, **kw)
        vault.controlla_serie(x, prova=155)
        j = x.index >= PERIODI[periodo][0]
        x, costo, vol, ordini = x[j], costo[j], vol[j], ordini[j]
        m = misure(x, r_spy.reindex(x.index), c.reindex(x.index))
        anni = len(x) / GIORNI
        m.update({"operazioni_anno": round(float(ordini.sum()) / anni, 1), "costi_anno": float(costo.sum() / anni),
                  "rotazione_anno": float(vol.sum() / anni)})
        return x, m

    # prove: le sei dichiarate, poi le misure accanto (registrate, non giudicano)
    prove = [(v, v, v, {}, "variante dichiarata") for v in VARIANTI]
    prove += [(f"{v}_sso002", v, v, {"costo_sso": 0.0002}, "accanto: SSO 0,02%") for v in VARIANTI]
    prove += [("V1_chiusura_dopo", "V1", "V1", {"ritardo": 1}, "accanto: ordine alla chiusura del giorno dopo"),
              ("V1_solo_cambi", "V1", "V1", {"solo_cambi": True}, "accanto: lettura A1, pesi riportati solo quando e cambia"),
              ("V6_senza_media", "V6", "V6_senza_media", {}, "accanto: lettura A4, V6 togliendo la media")]
    righe, serie = [], {}
    for nome, base, nome_ob, kw, nota in prove:
        for periodo in PERIODI:
            par = {"variante": base, "frequenza": VARIANTI[base][0], "regola": VARIANTI[base][1], **kw}
            try:
                x, m = conto(nome_ob, periodo, **kw)
            except Exception as ex:
                registra(nome, par, periodo=periodo, note=repr(ex)[:200], esito="errore")
                raise
            registra(nome, par, m, periodo, nota)
            righe.append({"nome": nome, "periodo": periodo, **m})
            serie[(nome, periodo)] = x
    R = pd.DataFrame(righe)
    R.to_csv(RIS / "riepilogo.csv", index=False)

    # per anno (composto sul conto), 2010-2024
    anni = []
    for v in VARIANTI:
        x = pd.concat([serie[(v, "2010-2015")], serie[(v, "2016-2024")]])
        s = r_spy.reindex(x.index)
        for a, g in x.groupby(x.index.year):
            anni.append({"nome": v, "anno": a, "conto": (1 + g).prod() - 1, "spy": (1 + s[g.index]).prod() - 1})
    pd.DataFrame(anni).to_csv(RIS / "per_anno.csv", index=False)

    # marzo-aprile 2020
    covid = []
    for v in VARIANTI:
        for periodo in ("2016-2024", "2019-2024"):
            x = serie[(v, periodo)]
            s = r_spy.reindex(x.index)
            d = (x.index >= "2020-03-01") & (x.index <= "2020-04-30")
            covid.append({"nome": v, "periodo": periodo, "mar_apr_2020": (1 + x[d]).prod() - 1, "spy_mar_apr_2020": (1 + s[d]).prod() - 1,
                          "annuo_senza": annuo(x[~d]), "annuo_spy_senza": annuo(s[~d]), "discesa_senza": discesa(x[~d]),
                          "discesa_spy_senza": discesa(s[~d]), "criterio_senza": bool(annuo(x[~d]) > annuo(s[~d]) and discesa(x[~d]) >= discesa(s[~d]) - PARI)})
    pd.DataFrame(covid).to_csv(RIS / "marzo_aprile_2020.csv", index=False)

    # conteggio delle quote (decisioni che pesano nel periodo: da T0 di dicembre dell'anno prima a T0 di novembre 2024)
    conta = []
    for v in VARIANTI:
        for periodo, (a, b) in PERIODI.items():
            i0 = cal[cal.searchsorted(pd.Timestamp(a)) - 1]
            e = ob[v][(ob[v].index >= i0) & (ob[v].index < cal[cal <= b][-1])]
            conta.append({"nome": v, "periodo": periodo, "decisioni": len(e), "a_0.5": int((e == 0.5).sum()), "a_1": int((e == 1).sum()),
                          "a_1.5": int((e == 1.5).sum()), "quota_media": float(e.mean()), "cambi": int((e.diff().abs() > 1e-9).sum())})
    pd.DataFrame(conta).to_csv(RIS / "quote.csv", index=False)

    # correlazioni di z con il VIX a P(m) e con il rendimento del mese (da P(m-1) a P(m))
    zm = Z["M"].dropna()
    P = pd.DatetimeIndex(T["M"]["P"])
    mese = y["SPY"].reindex(P).pct_change()
    tab = pd.DataFrame({"z": zm, "vix": y["VIX"].reindex(zm.index), "d_vix": y["VIX"].reindex(P).diff().reindex(zm.index),
                        "rendimento_mese": mese.reindex(zm.index), "z_prezzo": Z["prezzo"].reindex(zm.index),
                        "netto": netto_di(quote, T["M"]).reindex(zm.index)})
    tab.to_csv(RIS / "z_mensile.csv", index_label="P", float_format="%.6f")
    Z["W"].dropna().rename("z").to_csv(RIS / "z_settimanale.csv", index_label="P", float_format="%.6f")
    corr = {p: tab[(tab.index >= a) & (tab.index <= b)].corr()["z"].round(3).to_dict() for p, (a, b) in PERIODI.items()}

    # 1.000 permutazioni delle quote mensili di V1
    rng = np.random.default_rng(SEME)
    perm = {}
    for periodo in ("2016-2024", "2019-2024"):
        a, b = PERIODI[periodo]
        i0 = cal[cal.searchsorted(pd.Timestamp(a)) - 1]
        e = ob["V1"][(ob["V1"].index >= i0) & (ob["V1"].index < cal[cal <= b][-1])]

        def uno(valori, e=e, a=a, b=b):
            x = simula(cal, r_spy, r_sso, c, pd.Series(valori, index=e.index), a, b)[0]
            z = x - c.reindex(x.index)
            return annuo(x), float(E.sharpe(z)), discesa(x)

        vero = uno(e.to_numpy())
        P_ = np.array([uno(rng.permutation(e.to_numpy())) for _ in range(PERMUTAZIONI)])
        pd.DataFrame(P_, columns=["annuo", "sharpe", "discesa"]).to_csv(RIS / f"permutazioni_{periodo}.csv", index=False, float_format="%.6f")
        perm[periodo] = {"decisioni": len(e), "annuo": vero[0], "sharpe": vero[1], "discesa": vero[2],
                         "percentile_annuo": float((P_[:, 0] < vero[0]).mean()), "percentile_sharpe": float((P_[:, 1] < vero[1]).mean()),
                         "annuo_mediano": float(np.median(P_[:, 0])), "annuo_95": float(np.quantile(P_[:, 0], 0.95))}

    # lettura fissata
    g = R.set_index(["nome", "periodo"])
    lettura = {p: {"criterio_V1": bool(g.loc[("V1", p), "criterio"]), "V1": float(g.loc[("V1", p), "annuo"]),
                   "V6": float(g.loc[("V6", p), "annuo"]), "V1_sopra_V6": bool(g.loc[("V1", p), "annuo"] > g.loc[("V6", p), "annuo"])}
               for p in ("2016-2024", "2019-2024")}
    interessante = all(d["criterio_V1"] and d["V1_sopra_V6"] for d in lettura.values())
    (RIS / "accanto.json").write_text(json.dumps({"correlazioni_di_z": corr, "permutazioni_V1": perm, "lettura": lettura,
                                                  "interessante": interessante}, indent=1))
    base = serie[("V1", "2016-2024")].index
    pd.DataFrame({**{v: serie[(v, "2016-2024")] for v in VARIANTI}, "SPY": r_spy.reindex(base), "contanti": c.reindex(base)}).to_csv(
        RIS / "rendimenti_giornalieri.csv", index_label="Date", float_format="%.8f")
    for p in ("2016-2024", "2019-2024"):
        s = g.loc[("V1", p)]
        print(f"{p} SPY {s['annuo_spy']:.2%} {s['discesa_spy']:.1%}")
        for v in VARIANTI:
            m = g.loc[(v, p)]
            print(f" {v} {m['annuo']:.2%} {m['discesa']:.1%} Sh {m['sharpe']:.2f} t {m['t']:.2f} pSPY {m['p_spy']:.2f} crit {m['criterio']}")
    print("interessante:", interessante)


if __name__ == "__main__":
    principale()
