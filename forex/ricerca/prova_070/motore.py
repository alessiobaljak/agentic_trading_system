"""Prezzi agli orari che servono e conto giornaliero della prova 070. Una coppia alla volta in memoria."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_070")
D = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p070/tmp")
NY = "America/New_York"
CONTO = 10000.0


@lru_cache(None)
def cal() -> pd.DatetimeIndex:
    return dati.calendario()


def utc_di(giorni, ora: str, fuso: str = NY) -> pd.DatetimeIndex:
    t = pd.DatetimeIndex(giorni) + pd.Timedelta(hours=int(ora[:2]), minutes=int(ora[3:]))
    return t.tz_localize(fuso).tz_convert("UTC").tz_localize(None)


def _prepara(c: str) -> pd.DataFrame:
    """Per ogni giorno di calendario: ora e prezzo dell'ordine delle 11:00, valore alle 11:00, chiusura delle 17:00 e ora dell'ultimo prezzo."""
    f = D / f"prezzi_{c}.parquet"
    if f.exists(): return pd.read_parquet(f)
    m = dati.minuti(c); g = cal()
    t = m.index.to_numpy("datetime64[ns]"); o, cl = m["o"].to_numpy(), m["c"].to_numpy()
    undici, mezza = utc_di(g, "11:00").to_numpy("datetime64[ns]"), utc_di(g, "11:30").to_numpy("datetime64[ns]")
    i = np.searchsorted(t, undici); ok = (i < len(t)) & (t[np.minimum(i, len(t) - 1)] <= mezza)
    out = pd.DataFrame(index=g)
    out["t_ord"] = np.where(ok, t[np.minimum(i, len(t) - 1)], np.datetime64("NaT", "ns"))
    out["p_ord"] = np.where(ok, o[np.minimum(i, len(t) - 1)], np.nan)
    prima = cl[np.maximum(i - 1, 0)]                                   # ultimo minuto chiuso prima delle 11:00
    out["p_11"] = np.where(ok, out["p_ord"], prima)
    gg = dati.giorni(c)["c"]
    out["chiusura"] = gg.reindex(g).ffill().bfill()
    fine = utc_di(g, "17:00").to_numpy("datetime64[ns]")
    out["t_ultimo"] = t[np.searchsorted(t, fine) - 1]
    out.to_parquet(f)
    return out


@lru_cache(None)
def prezzi(c: str) -> pd.DataFrame:
    return _prepara(c)


def in_usd(valuta: str, colonna: str) -> np.ndarray:
    """Dollari per unità della valuta, per ogni giorno di calendario."""
    if valuta == "USD": return np.ones(len(cal()))
    if valuta in ("EUR", "GBP", "AUD", "NZD"): return prezzi(valuta + "USD")[colonna].to_numpy()
    return 1.0 / prezzi("USD" + valuta)[colonna].to_numpy()


@lru_cache(None)
def _eventi() -> np.ndarray:
    """Istanti (UTC) delle ore forti del README e delle riunioni delle banche centrali."""
    g = pd.bdate_range("2016-01-01", "2024-12-31"); pezzi = []
    for ora in ("08:30", "10:00", "14:00"): pezzi.append(utc_di(g, ora))
    pezzi.append(utc_di(g[g.year >= 2020], "07:00", "Europe/London")); pezzi.append(utc_di(g[g.year < 2020], "09:30", "Europe/London"))
    pezzi.append(utc_di(g, "12:00", "Europe/London"))
    pezzi.append(utc_di(g[g < "2022-07-01"], "13:45", "Europe/Berlin")); pezzi.append(utc_di(g[g >= "2022-07-01"], "14:15", "Europe/Berlin"))
    fusi = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo", "RBA": "Australia/Sydney",
            "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
    b = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    for banca, x in b.groupby("banca"):
        for _, r in x.iterrows():
            pezzi.append(utc_di([r["data"]], str(r["ora_locale"]).zfill(5), fusi[banca]))
    return np.sort(np.concatenate([p.to_numpy("datetime64[ns]") for p in pezzi]))


def forti(istanti: np.ndarray) -> np.ndarray:
    e = _eventi(); i = np.searchsorted(e, istanti); cinque = np.timedelta64(5, "m"); out = np.zeros(len(istanti), bool)
    for j in (i - 1, i):
        j = np.clip(j, 0, len(e) - 1); out |= np.abs(istanti - e[j]) <= cinque
    return out


@lru_cache(None)
def spese_coppia(c: str) -> dict:
    """Per giorno di calendario: differenza e scarto all'ora dell'ordine e all'ultimo prezzo del giorno, notte nei due versi."""
    p = prezzi(c); g = cal(); out = {}
    for nome, col in (("ord", "t_ord"), ("fine", "t_ultimo")):
        t = p[col].to_numpy("datetime64[ns]"); ok = ~np.isnat(t); fo = np.zeros(len(g), bool); dif = np.full(len(g), np.nan)
        fo[ok] = forti(t[ok]); dif[ok] = spese.differenza(c, t[ok], fo[ok])
        out["dif_" + nome] = dif; out["sc_" + nome] = spese.scarto(c) * np.where(fo, 3.0, 1.0); out["forti_" + nome] = fo
    su, giu = spese.notte(c, g, 1), spese.notte(c, g, -1)
    out["interesse"] = (su - giu) / 2; out["margine"] = (su + giu) / 2      # interesse per chi compra; il margine si paga nei due versi
    return out


def giorno_di_scambio(lun: pd.Timestamp, coppie) -> pd.Timestamp | None:
    g = cal(); k = g.searchsorted(lun)
    while k < len(g) and not any(not np.isnan(prezzi(c)["p_ord"].iat[k]) for c in coppie): k += 1
    return g[k] if k < len(g) else None


def conto(pesi: pd.DataFrame, molt: float = 1.0, chiudi: bool = True, mercato=None) -> dict:
    """pesi: righe = lunedì, colonne = coppie, valore = peso voluto (frazione del conto, con segno). molt moltiplica la differenza fra i prezzi. mercato: coppie che dicono se il lunedì c'è mercato."""
    g = cal(); N = len(g); coppie = [c for c in pesi.columns if (pesi[c] != 0).any()]
    P = {c: prezzi(c) for c in coppie}; S = {c: spese_coppia(c) for c in coppie}
    A = {c: {k: P[c][k].to_numpy() for k in ("p_ord", "p_11", "chiusura")} for c in coppie}
    T = {c: {k: P[c][k].to_numpy("datetime64[ns]") for k in ("t_ord", "t_ultimo")} for c in coppie}
    C11 = {c: in_usd(c[3:], "p_11") for c in coppie}; CC = {c: in_usd(c[3:], "chiusura") for c in coppie}
    ordini = {}; mancati = 0
    for lun in pesi.index:
        if not coppie: break
        d = giorno_di_scambio(lun, mercato or coppie)
        if d is not None: ordini[d] = lun
    cassa = CONTO; q = dict.fromkeys(coppie, 0.0); e = dict.fromkeys(coppie, 0.0); w = dict.fromkeys(coppie, 0.0); aperta = {}
    voci = ("prezzo", "differenza_mercato", "commissione", "scarto", "interesse_pagato", "interesse_incassato", "margine")
    giorni = np.zeros((N, len(voci))); per_coppia = {c: dict.fromkeys(voci, 0.0) for c in coppie}; pc_giorno = {c: np.zeros(N) for c in coppie}
    serie = np.zeros(N); E = np.zeros(N); prima = CONTO; ops = []; eventi = {c: [] for c in coppie}; n_forti = 0; leva_max = 0.0; girato = np.zeros(N)
    valore = dict.fromkeys(coppie, 0.0)      # guadagno non ancora incassato di ogni coppia alla sera prima
    netto_w = np.zeros((N, len(pesi.columns))); col = list(pesi.columns)
    for k in range(N):
        d = g[k]; oggi = {c: dict.fromkeys(voci, 0.0) for c in coppie}; realizzato = dict.fromkeys(coppie, 0.0)

        def ordine(c, peso, istante, p, conv, dif, sc, equita):
            nonlocal cassa
            q0 = q[c]; q1 = peso * equita / (p * conv); delta = q1 - q0
            if delta == 0: w[c] = peso; return
            nozionale = abs(delta) * p * conv
            comm = spese.RICARICO * molt * nozionale if delta > 0 else 0.0
            mercato = (dif - spese.RICARICO) * molt * nozionale if delta > 0 else 0.0
            scar = sc * nozionale
            guadagno = q0 * (p - e[c]) * conv if q0 else 0.0
            cassa += guadagno - comm - mercato - scar; realizzato[c] += guadagno
            oggi[c]["commissione"] -= comm; oggi[c]["differenza_mercato"] -= mercato; oggi[c]["scarto"] -= scar
            costo = comm + mercato + scar; totale = abs(q0) + abs(q1)
            if q0:
                o = aperta.pop(c); o["spese"] -= costo * abs(q0) / totale; o["lordo"] += guadagno; o["chiusa"] = istante; ops.append(o)
            if q1:
                aperta[c] = {"coppia": c, "aperta": istante, "chiusa": None, "quantita": peso, "equita": equita, "lordo": 0.0,
                             "spese": -costo * abs(q1) / totale, "interessi": 0.0, "margine": 0.0}
            q[c] = q1; e[c] = p if q1 else 0.0; w[c] = peso
            eventi[c].append((istante, guadagno - costo, q1, e[c]))

        if d in ordini:
            voluti = pesi.loc[ordini[d]]
            equita = cassa + sum(q[c] * (A[c]["p_11"][k] - e[c]) * C11[c][k] for c in coppie if q[c])
            prima_nozionale = None
            for c in coppie:
                if voluti[c] == w[c]: continue
                p = A[c]["p_ord"][k]
                if np.isnan(p):
                    mancati += 1; continue                 # manca il prezzo: la coppia resta com'era
                if S[c]["forti_ord"][k]: n_forti += 1
                q_prima = q[c]
                ordine(c, float(voluti[c]), T[c]["t_ord"][k], p, C11[c][k], S[c]["dif_ord"][k], S[c]["sc_ord"][k], equita)
                girato[k] += abs(q[c] - q_prima) * p * C11[c][k] / equita
            lorda = sum(abs(q[c]) * A[c]["p_11"][k] * C11[c][k] for c in coppie) / equita
            leva_max = max(leva_max, lorda)
        if chiudi and k == N - 1:
            equita = cassa + sum(q[c] * (A[c]["chiusura"][k] - e[c]) * CC[c][k] for c in coppie if q[c])
            for c in coppie:
                if not q[c]: continue
                q_prima = q[c]; p = A[c]["chiusura"][k]
                ordine(c, 0.0, T[c]["t_ultimo"][k], p, CC[c][k], S[c]["dif_fine"][k], S[c]["sc_fine"][k], equita)
                girato[k] += abs(q_prima) * p * CC[c][k] / equita
        sera = np.datetime64(utc_di([d], "17:00")[0], "ns")
        for c in coppie:
            if not q[c]: continue
            nozionale = abs(q[c]) * A[c]["chiusura"][k] * CC[c][k]; lato = 1.0 if q[c] > 0 else -1.0
            inte = lato * S[c]["interesse"][k] * nozionale; marg = S[c]["margine"][k] * nozionale
            cassa += inte + marg
            oggi[c]["interesse_pagato" if inte < 0 else "interesse_incassato"] += inte; oggi[c]["margine"] += marg
            aperta[c]["interessi"] += inte; aperta[c]["margine"] += marg
            eventi[c].append((sera, inte + marg, q[c], e[c]))
        for c in coppie:
            nuovo = q[c] * (A[c]["chiusura"][k] - e[c]) * CC[c][k] if q[c] else 0.0
            oggi[c]["prezzo"] = realizzato[c] + nuovo - valore[c]; valore[c] = nuovo
        E[k] = cassa + sum(valore.values()); serie[k] = E[k] / prima - 1
        for c in coppie:
            for i, v in enumerate(voci):
                x = oggi[c][v] / prima; giorni[k, i] += x; per_coppia[c][v] += x; pc_giorno[c][k] += x
        prima = E[k]
        for c in coppie: netto_w[k, col.index(c)] = w[c]
    assert np.allclose(giorni.sum(axis=1), serie, atol=1e-10)
    return {"serie": pd.Series(serie, index=g), "equita": pd.Series(E, index=g), "voci": pd.DataFrame(giorni, index=g, columns=list(voci)),
            "per_coppia": per_coppia, "pc_giorno": pd.DataFrame(pc_giorno, index=g), "operazioni": ops, "eventi": eventi, "ordini_in_ora_forte": n_forti,
            "leva_max": leva_max, "mancati": mancati, "rinviati": sum(d != l for d, l in ordini.items()), "girato": pd.Series(girato, index=g), "pesi_tenuti": pd.DataFrame(netto_w, index=g, columns=col)}


def dentro_il_giorno(r: dict) -> pd.Series:
    """Per ogni giorno di calendario la perdita peggiore, minuto per minuto, contro la chiusura del giorno prima."""
    g = cal(); griglia = pd.date_range("2016-01-03 21:00", "2025-01-01 00:00", freq="min").to_numpy("datetime64[ns]")
    tot = np.full(len(griglia), CONTO)

    def sul_griglia(c):
        m = dati.minuti(c)["c"]; t = m.index.to_numpy("datetime64[ns]"); i = np.searchsorted(t, griglia, side="right") - 1
        return m.to_numpy()[np.maximum(i, 0)]

    @lru_cache(3)
    def conv(v):
        if v == "USD": return 1.0
        return sul_griglia(v + "USD") if v in ("EUR", "GBP", "AUD", "NZD") else 1.0 / sul_griglia("USD" + v)

    for c in sorted((c for c, x in r["eventi"].items() if x), key=lambda c: c[3:]):
        x = sorted(r["eventi"][c], key=lambda y: y[0])                                  # stabile: l'ordine di uno stesso istante resta
        te = np.array([y[0] for y in x], "datetime64[ns]"); cassa = np.concatenate([[0.0], np.cumsum([y[1] for y in x])])
        qq = np.concatenate([[0.0], [y[2] for y in x]]); ee = np.concatenate([[0.0], [y[3] for y in x]])
        i = np.searchsorted(te, griglia, side="right")
        p = sul_griglia(c)
        tot += cassa[i] + qq[i] * (p - ee[i]) * conv(c[3:])
    fine = utc_di(g, "17:00").to_numpy("datetime64[ns]"); inizio = utc_di(g - pd.Timedelta(days=1), "17:00").to_numpy("datetime64[ns]")
    a, b = np.searchsorted(griglia, inizio, side="right"), np.searchsorted(griglia, fine, side="left")
    prima = np.concatenate([[CONTO], r["equita"].to_numpy()[:-1]])
    return pd.Series([tot[i:j].min() / p - 1 if j > i else 0.0 for i, j, p in zip(a, b, prima)], index=g)
