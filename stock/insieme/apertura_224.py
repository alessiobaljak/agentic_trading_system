"""Prova 224, apertura del 2025-2026 (REGOLE_224.md sezione 8; aperture.json voce 224). Solo versione A, U, VIX da sola e SPY.
Motore, quote, posizioni e misure sono quelli di calcolo_224.py e posizioni.py, importati senza modifiche: cambiano la data di fine e i file
(prolungati in stock/ricerca/dati/p224/: righe fino al 31/12/2024 uguali agli originali, poi quelle dei file del periodo chiuso già scaricati).
    python3 -m stock.insieme.apertura_224 dati | parita | posizioni | calcolo      (scelte scritte in APERTURA_224.md)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca import contanti as CT
from stock.insieme import calcolo_224 as K
from stock.insieme import posizioni as P
from stock.ricerca.prova_056 import prova as P56
from stock.ricerca.prova_056 import scarica as S56
from stock.ricerca.prova_116 import prova as P116

QUI = Path(__file__).resolve().parent
RIC = P.RIC.resolve()
DATI = RIC / "dati"
EXT = DATI / "p224"
USCITA = QUI / "risultati_224" / "apertura"
VECCHIA = vault.FINE_SVILUPPO                       # 31/12/2024
FINE_DATI = pd.Timestamp("2026-12-11")             # per costruire le posizioni (finestre a cavallo di fine novembre comprese)
FINE = pd.Timestamp("2026-11-30")                  # ultimo giorno calcolato
INIZIO_CHIUSO = pd.Timestamp("2025-01-01")
PESI56 = RIC / "prova_056" / "risultati" / "pesi_per_ordine.csv"

# originale -> (file del periodo chiuso, ha prezzi corretti da riscalare)
FILE = {"SPY.csv": ("chiuso_gb_alias/SPY.csv", True), "QQQ.csv": ("chiuso_g1_yahoo_QQQ.csv", True),
        "yahoo_QQQ.csv": ("chiuso_g1_yahoo_QQQ.csv", True), "p28_yahoo_IEF.csv": ("chiuso_g1_yahoo_IEF.csv", True),
        "p28_yahoo_TLT.csv": ("p6c_yahoo_TLT.csv", True), "p61_yahoo_TLT.csv": ("p6c_yahoo_TLT.csv", True),
        "p61_yahoo_GLD.csv": ("p6c_yahoo_GLD.csv", True), "p61_yahoo_DBC.csv": ("p6c_yahoo_DBC.csv", True),
        "p61_yahoo_UUP.csv": ("p6c_yahoo_UUP.csv", True), "p34_yahoo_VIX.csv": ("chiuso_g1_yahoo_VIX.csv", False),
        "p34_yahoo_VIX3M.csv": ("chiuso_g1_yahoo_VIX3M.csv", False), "p50_cboe_VIX9D.csv": ("chiuso_gb_alias/p50_cboe_VIX9D.csv", False),
        "p61_fred_DFF.csv": ("p6c_fred_DFF.csv", False), "p61_fred_DTB3.csv": ("p6c_fred_DTB3.csv", False)}

_read_csv = pd.read_csv


def _norm(c: str) -> str:
    return c.replace(" ", "").lower()


def prolunga():
    """Scrive i file prolungati e torna i controlli sul periodo comune 2016-2024."""
    EXT.mkdir(exist_ok=True)
    info = {}
    for nome, (nuovo, corretto) in FILE.items():
        o = _read_csv(DATI / nome, index_col=0, parse_dates=True)
        n = _read_csv(DATI / nuovo, index_col=0, parse_dates=True)
        o, n = o[o.index <= VECCHIA], n[n.index <= FINE_DATI]
        n.columns = [_norm(c) for c in n.columns]
        col = [_norm(c) for c in o.columns]
        coda = n[n.index > o.index[-1]][col].copy()
        com = o.index.intersection(n.index)
        com = com[com >= "2016-01-04"]
        d = {"da": nuovo, "ultimo_originale": str(o.index[-1].date()), "ultimo_nuovo": str(n.index[-1].date()), "righe_nuove": int(len(coda))}
        for c, co in zip(col, o.columns):
            if c in ("close", "open", "dff", "dtb3", "epu") or (not corretto and c == "close"):
                d[f"scarto_relativo_max_{c}"] = float(((n.loc[com, c] - o.loc[com, co]).abs() / o.loc[com, co].abs().clip(lower=0.01)).max())
        if corretto:
            u = o.index[-1]
            co = o.columns[col.index("adjclose")]
            f = float(o[co].iloc[-1] / n.loc[u, "adjclose"])
            coda["adjclose"] = coda["adjclose"] * f
            d["fattore"] = f
            d["scarto_max_rendimento_corretto"] = float((o.loc[com, co].pct_change() - n.loc[com, "adjclose"].pct_change()).abs().max())
            q = n[(n.index > o.index[-1]) & (n.index <= FINE)]
            salto = (n["adjclose"].pct_change() - n["close"].pct_change()).reindex(q.index)
            d["stacchi_2025_2026"] = int((salto.abs() > 0.0003).sum())
            d["vuoti_nuovi"] = int(coda[["open", "close", "adjclose"]].isna().sum().sum())
        testo = (DATI / nome).read_text(encoding="utf-8").splitlines()
        righe = [testo[0]] + [r for r in testo[1:] if pd.Timestamp(r[:10]) <= VECCHIA]
        coda.columns = o.columns
        aggiunte = coda.to_csv(header=False, date_format="%Y-%m-%d").splitlines()
        (EXT / nome).write_text("\n".join(righe + aggiunte) + "\n", encoding="utf-8")
        info[nome] = d
    info["pesi_56.csv"] = pesi56()
    (EXT / "controlli.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    for k, d in info.items():
        print(k, {a: (f"{b:.1e}" if isinstance(b, float) and a.startswith("scarto") else b) for a, b in d.items() if a not in ("da", "ultimo_originale")})


def pesi56() -> dict:
    """Come prova_056/chiuso_2025_2026.py (stessi file del periodo chiuso); le righe fino al 2024 restano quelle salvate."""
    vecchia_fine, vecchi = vault.FINE_SVILUPPO, (P56.FINE, S56.F_EPU, S56.F_VIX)
    vault.FINE_SVILUPPO = P56.FINE = FINE_DATI
    S56.F_EPU = DATI / "chiuso_gb_alias" / "p56_fred_USEPUINDXD.csv"
    S56.F_VIX = DATI / "chiuso_gb_alias" / "p56_yahoo_VIX.csv"
    spy = _read_csv(DATI / "chiuso_gb_alias" / "SPY.csv", index_col=0, parse_dates=True).sort_index()
    epu = S56.epu()
    e5 = P56.serie_e5(epu)
    le5, lv5 = np.log(e5), np.log(P56.v5_vix(S56.vix()))
    dec = P56.giorni_decisione(pd.DatetimeIndex(spy.index))
    ev = P56.eventi(4, dec, {d: P56.segnali(P56.giorno_dati(d), le5, lv5, e5) for d in dec})
    vault.FINE_SVILUPPO = vecchia_fine
    P56.FINE, S56.F_EPU, S56.F_VIX = vecchi
    o = _read_csv(PESI56, index_col=0, parse_dates=True)
    com = o.index.intersection(ev.index)
    diversi = int((abs(o.loc[com].iloc[:, 3] - ev.loc[com]) > 1e-9).sum())
    coda = pd.DataFrame(np.nan, index=ev.index[ev.index > VECCHIA], columns=o.columns)
    coda.iloc[:, 3] = ev.loc[coda.index]
    testo = PESI56.read_text(encoding="utf-8").splitlines()
    (EXT / "pesi_56.csv").write_text("\n".join(testo + coda.to_csv(header=False, date_format="%Y-%m-%d").splitlines()) + "\n", encoding="utf-8")
    return {"ultimo_indice": str(epu.index[-1].date()), "ordini_nel_periodo_comune": int(len(com)), "pesi_diversi": diversi, "righe_nuove": int(len(coda))}


def attacca(fine: pd.Timestamp):
    """Il codice delle prove legge i file prolungati e vede fino a `fine`."""
    mappa = {DATI / n: EXT / n for n in FILE}
    mappa[PESI56] = EXT / "pesi_56.csv"

    def leggi(f, *a, **k):
        if isinstance(f, (str, Path)):
            f = mappa.get(Path(f).resolve(), f)
        return _read_csv(f, *a, **k)

    pd.read_csv = leggi
    carica_spy_orig = P116.carica_spy                # calendario SPY della 116: di queste barre il conto usa solo le date
    base = carica_spy_orig()
    b = _read_csv(P116.QUI / "dati_chiuso" / "alpaca_SPY_1Day_2015-01-01_2026-12-12_all.csv.gz", index_col=0)
    b.index = pd.DatetimeIndex(pd.to_datetime(b.index, utc=True).tz_convert("America/New_York").tz_localize(None)).normalize()
    tutto = pd.concat([base, b[b.index > base.index[-1]]])
    vault.FINE_SVILUPPO = fine
    P116.carica_spy = lambda: vault.taglia(tutto)
    orig = CT._leggi

    def tassi():
        n = _read_csv(EXT / "p61_fred_DTB3.csv")
        n.columns = ["data", "tasso"]
        s = pd.to_numeric(n["tasso"], errors="coerce")
        s.index = pd.to_datetime(n["data"])
        s = s[(s.index > VECCHIA) & (s.index <= fine)].dropna()
        return pd.concat([orig(), s])

    CT._leggi = tassi


def taglia_D(D: dict, ultimo: pd.Timestamp, primo: pd.Timestamp = K.INIZIO) -> dict:
    """Lo stesso D di calcolo_224.carica, fino a `ultimo`, con il conto che parte da `primo` (10.000 $)."""
    cal = D["cal"]
    n = int(cal.searchsorted(ultimo, side="right"))
    out = dict(D)
    out["cal"] = cal = cal[:n]
    for k in ("gap", "c", "rn", "ri", "prezzo", "r176", "com176"):
        out[k] = D[k][:n]
    out["H"] = {k: (a[:n], b[:n]) for k, (a, b) in D["H"].items()}
    out["i0"] = i0 = int(cal.searchsorted(primo))
    out["idx"] = cal[i0:]
    out["spy"] = pd.Series((1 + out["rn"][:, 0]) * (1 + out["ri"][:, 0]) - 1, index=cal).iloc[i0:]
    out["cc"] = pd.Series(out["c"], index=cal).iloc[i0:]
    out["fine_mese"] = [i for i in range(len(cal) - 2) if cal[i].month != cal[i + 1].month]
    return out


def parita(fine: pd.Timestamp):
    """2016-2024 contro risultati_224/serie.csv.gz. fine = 31/12/2024 (stessi dati) oppure FINE_DATI (posizioni dai file prolungati)."""
    attacca(fine)
    D = taglia_D(K.carica(), VECCHIA)
    salvata = _read_csv(K.RIS / "serie.csv.gz", index_col=0, parse_dates=True)
    nuove = {"A": K.versione(D, "A"), "U": K.versione(D, "U"), "migliore": K.sola(D, "VIX"), "SPY": D["spy"]}
    for nome, x in nuove.items():
        o = salvata[nome].dropna()
        dif = (x.reindex(o.index) - o).abs()
        mancano = int(x.reindex(o.index).isna().sum())
        sopra = dif[dif > 1e-9]
        print(f"fine {fine.date()} {nome}: giorni {len(o)}, mancanti {mancano}, scarto massimo {dif.max():.2e} il {dif.idxmax().date()}, "
              f"giorni sopra 1e-9: {len(sopra)}" + (f" (dal {sopra.index[0].date()} al {sopra.index[-1].date()})" if len(sopra) else "")
              + f", annuo {K.annuo(x):.5f} contro {K.annuo(o):.5f}, discesa {K.discesa(x):.5f} contro {K.discesa(o):.5f}")
    if fine > VECCHIA:
        cal = D["cal"]
        H1 = D["H"]
        vault.FINE_SVILUPPO = VECCHIA
        H0 = K.carica()["H"]
        for k in K.UNDICI:
            d = (np.abs(H1[k][0] - H0[k][0][:len(cal)]) + np.abs(H1[k][1] - H0[k][1][:len(cal)])).sum(1)
            j = np.flatnonzero(d > 1e-9)
            if len(j):
                print(f"  posizioni diverse {k}: {len(j)} giorni, dal {cal[j[0]].date()} al {cal[j[-1]].date()}")


def controllo_posizioni():
    """Come calcolo_224.parita, ma contro le serie 2025-2026 di ogni strategia da sola: le posizioni sono quelle che ha avuto?"""
    attacca(FINE_DATI)
    D = K.carica()

    def f(p, col):
        d = _read_csv(RIC / p, index_col=0, parse_dates=True)
        x = d[col].astype(float).dropna()
        return x[(x.index >= INIZIO_CHIUSO) & (x.index <= FINE)]

    g = "risultati/chiuso_2025_2026_giornaliero.csv"
    serie = {"20": f("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),
             "35": f("prova_035/" + g, "netto"), "50": f("prova_050/" + g, "netto"), "56": f("prova_056/" + g, "netto"),
             "60": f("prova_060/risultati/chiuso_V1.csv", "netto"), "61": f("prova_061/risultati/chiuso_V1.csv", "insieme"),
             "88": f("prova_088/" + g, "netto"), "96": f("prova_096/" + g, "netto"),
             "116": f("prova_116/risultati/chiuso_2025_2026_serie_completa.csv", "conto"),
             "153": f("prova_153/risultati/chiuso_2025_2026_V1.csv", "x"), "VIX": f("prova_034/" + g, "netto")}
    c = pd.Series(D["c"], index=D["cal"])    # la serie salvata della 88 nel periodo chiuso è oltre i contanti (x - contanti): si rimettono
    serie["88"] = serie["88"] + c.reindex(serie["88"].index)
    P.serie = lambda: serie
    USCITA.mkdir(parents=True, exist_ok=True)
    K.RIS = USCITA
    K.parita(taglia_D(D, FINE))


def mis_periodo(x, c):
    e = np.r_[1.0, np.cumprod(1 + x.to_numpy(float))]
    dd = e / np.maximum.accumulate(e) - 1
    k = int(dd.argmin())
    p = int(np.argmax(e[:k + 1]))
    giorni = [x.index[0] - pd.Timedelta(days=1)] + list(x.index)
    return {"annuo": K.annuo(x), "totale": float(e[-1] - 1), "discesa": K.discesa(x), "discesa_da": str(giorni[p].date()) if p else "inizio",
            "discesa_a": str(giorni[k].date()), "sharpe": K.shc(x, c), "anni": K.per_anno(x), "dollari_finali": float(e[-1] * K.CAPITALE)}


def calcolo():
    if (USCITA / "serie.csv.gz").exists():
        sys.exit("il 2025-2026 è già stato calcolato: una volta sola")
    attacca(FINE_DATI)
    D = taglia_D(K.carica(), FINE, INIZIO_CHIUSO)
    c = D["cc"]
    X, INFO = {}, {}
    for v in ("A", "U"):
        X[v], INFO[v] = K.versione(D, v, dettagli=True)
    X["SPY"] = D["spy"]
    X["VIX_sola"] = K.sola(D, "VIX")
    X["A_ritardo"] = K.versione(D, "A", ritardo=True)
    X["U_ritardo"] = K.versione(D, "U", ritardo=True)
    r = {"inizio": str(D["idx"][0].date()), "fine": str(D["idx"][-1].date()), "giorni": len(D["idx"]), "mis": {k: mis_periodo(x, c) for k, x in X.items()}, "info": INFO}
    m = r["mis"]
    dev = json.loads((QUI / "risultati_224" / "versioni.json").read_text())["A"]["mis"]["sharpe"]
    r["condizioni"] = {"1_spy": bool(m["A"]["annuo"] > m["SPY"]["annuo"] and m["A"]["discesa"] >= m["SPY"]["discesa"]),
                       "2_parti_uguali": bool(m["A"]["annuo"] > m["U"]["annuo"]),
                       "3_sharpe": bool(m["A"]["sharpe"] >= dev / 2), "sharpe_2016_2024": dev, "soglia_sharpe": dev / 2}
    r["passa"] = all(r["condizioni"][k] for k in ("1_spy", "2_parti_uguali", "3_sharpe"))
    q = K.q_A()
    wn, wd = K.unisci(D, q)
    mm = K.moltiplicatore(D, wn, wd)
    i0 = D["i0"]
    contr = {}
    for k in K.UNDICI:
        g = pd.Series((mm[:, None] * q[k] * D["H"][k][0] * D["rn"]).sum(1) + (mm[:, None] * q[k] * D["H"][k][1] * D["ri"]).sum(1), index=D["cal"]).iloc[i0:]
        contr[k] = {"punti_l_anno": float(g.mean() * 252 * 100), **{str(a): float(z.sum() * 100) for a, z in g.groupby(g.index.year)}}
    r["contributi_A_lordi_prima_del_tetto"] = contr
    vault.FINE_SVILUPPO = VECCHIA
    tab = pd.DataFrame(X)
    vault.controlla_serie(tab, prova=224)
    USCITA.mkdir(parents=True, exist_ok=True)
    tab.to_csv(USCITA / "serie.csv.gz", index_label="data")
    (USCITA / "apertura.json").write_text(json.dumps(r, indent=1, default=float), encoding="utf-8")
    print(r["inizio"], r["fine"], r["giorni"], r["condizioni"], "passa", r["passa"])
    for k, v in m.items():
        print(f"{k}: annuo {v['annuo']:.4f} totale {v['totale']:.4f} discesa {v['discesa']:.4f} ({v['discesa_da']} / {v['discesa_a']}) sharpe {v['sharpe']:.3f} "
              + " ".join(f"{a}:{z:.4f}" for a, z in v["anni"].items()))
    print("contributi", {k: (round(v["punti_l_anno"], 2)) for k, v in contr.items()})
    for v in ("A", "U"):
        print(v, {k: (round(z, 4) if isinstance(z, float) else z) for k, z in INFO[v].items() if k in
                  ("spese", "debito", "prestito", "interessi", "lorda_media_notte", "lorda_max_notte", "m_medio", "m_max", "margine_non_basta", "conto_a_zero")})


if __name__ == "__main__":
    cosa = sys.argv[1]
    if cosa == "dati":
        prolunga()
    elif cosa == "parita":
        parita(VECCHIA if sys.argv[2] == "uguali" else FINE_DATI)
    elif cosa == "posizioni":
        controllo_posizioni()
    elif cosa == "calcolo":
        calcolo()
