"""Prova 138: corto alla fine del blocco delle vendite (180 giorni dal debutto). Regole: REGOLE.md, letture: AMBIGUITA.md.

    PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_138.prova --controllo   # controllo dei dati e 50 casi, nessun rendimento
    PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_138.prova               # le 6 varianti (registrate), controllo a caso, accanto
Seme 138. Dati fino al 31/12/2024.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_138.scarica import non_societa

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SEME = 138
GIUDIZIO = pd.Timestamp("2017-01-01")
PREZZO_MIN, DOLLARI_MIN, FINESTRA_DOL, MIN_SEDUTE = 5.0, 5e6, 63, 20
PESO, POSTI, LEVA = 0.05, 20, 2.0
COMM_ALTE, COMM_ALTRE, SEC = 0.0002, 0.0005, 0.0000206
PRESTITO, DEBITO = 0.03, 0.0675
N_CONTROLLI = 1000

VARIANTI = {
    "V1": dict(descrizione="corto da E-5 a E+10", a=-5, b=10, saliti=False, spy=False),
    "V2": dict(descrizione="corto da E-1 a E+3", a=-1, b=3, saliti=False, spy=False),
    "V3": dict(descrizione="corto da E-20 a E", a=-20, b=0, saliti=False, spy=False),
    "V4": dict(descrizione="come V1, solo saliti dalla prima chiusura", a=-5, b=10, saliti=True, spy=False),
    "V5": dict(descrizione="SPY 100% piu' V1", a=-5, b=10, saliti=False, spy=True),
    "V6": dict(descrizione="SPY 100% piu' V4", a=-5, b=10, saliti=True, spy=True),
}


# ------------------------------------------------------------------ universo (solo dati fino al giorno che si usa)
def pezzi(g: pd.DataFrame, cal: pd.DatetimeIndex) -> list:
    """Divide la serie di un simbolo ai buchi di oltre 60 sedute."""
    pos = cal.searchsorted(g["data"].to_numpy())
    tagli = [0] + list(np.flatnonzero(np.diff(pos) > 60) + 1) + [len(g)]
    return [g.iloc[i:j] for i, j in zip(tagli[:-1], tagli[1:])]


def doppioni(serie: list) -> set:
    """Indici delle serie da togliere: oltre metà delle sedute (chiusura, volume) già in una serie più lunga."""
    viste: set = set()
    via = set()
    for i in sorted(range(len(serie)), key=lambda i: (-len(serie[i]["g"]), serie[i]["simbolo"])):
        g = serie[i]["g"]
        k = set(zip(g["data"].to_numpy().astype("datetime64[D]").astype(int).tolist(),
                    g["chiusura"].round(4).tolist(), g["volume"].round(0).tolist()))
        if len(k & viste) > 0.5 * len(k):
            via.add(i)
        else:
            viste |= k
    return via


def motivo_spac(chiusure: np.ndarray) -> bool:
    c = chiusure[:40]
    if len(c) < 20 or c.min() < 9.0 or c.max() > 11.5:
        return False
    return float(np.std(c[1:] / c[:-1] - 1, ddof=1)) < 0.02


def volume_primo_basso(volumi: np.ndarray) -> bool:
    if len(volumi) < 2:
        return True
    return bool(volumi[0] < 3.0 * np.median(volumi[1:21]))


def eventi_societari() -> dict:
    op = json.loads((QUI.parent / "prova_131" / "dati" / "operazioni.json").read_text())
    out: dict = {}
    campi = {"name_changes": [("new_symbol", "process_date", "cambio di nome")],
             "spin_offs": [("new_symbol", "ex_date", "scissione")],
             "stock_mergers": [("acquirer_symbol", "effective_date", "fusione")],
             "stock_and_cash_mergers": [("acquirer_symbol", "effective_date", "fusione")]}
    for k, liste in campi.items():
        for e in op.get(k, []):
            for cs, cd, nome in liste:
                d = e.get(cd) or e.get("process_date")
                if e.get(cs) and d and not (k == "name_changes" and e.get("old_symbol") == e.get(cs)):
                    out.setdefault(e[cs], []).append((pd.Timestamp(d), nome))
    return out


class Dati:
    pass


def carica(senza_filtro_volume=False) -> Dati:
    d = Dati()
    d.cal = pd.DatetimeIndex(pd.read_csv(DATI / "calendario.csv", parse_dates=["data"])["data"])
    d.T = len(d.cal)
    vault.controlla_serie(d.cal)
    raw = pd.read_csv(DATI / "raw.csv.gz", dtype={"simbolo": str}, keep_default_na=False, parse_dates=["data"])
    adj = pd.read_csv(DATI / "all.csv.gz", dtype={"simbolo": str}, keep_default_na=False, parse_dates=["data"])
    for x in (raw, adj):
        vault.controlla_serie(pd.DatetimeIndex(x["data"]))
    el = pd.read_csv(DATI / "elenco.csv", dtype=str, keep_default_na=False)
    d.nomi = dict(zip(el["simbolo"], el["nome"]))
    d.facile = {s for s, f in zip(el["simbolo"], el["facile_oggi"]) if f == "1"}
    raw = raw.sort_values(["simbolo", "data"])
    adj = adj.set_index(["simbolo", "data"])["chiusura"].sort_index()
    # filtro sui nomi corretto, applicato anche qui (privilegiate riammesse per errore dal completamento)
    fuori = {s for s, n in d.nomi.items() if n and all(non_societa(x) for x in n.split(" | "))}
    serie = []
    for s, g in raw.groupby("simbolo", sort=True):
        if s in fuori:
            continue
        for k, p in enumerate(pezzi(g, d.cal)):
            serie.append({"simbolo": s, "pezzo": k, "g": p})
    via = doppioni(serie)
    con_adj = set(adj.index.get_level_values(0))
    societari = eventi_societari()
    conteggi = {"pezzi": len(serie), "doppioni": len(via), "presenti_dall_inizio": 0, "cambio_di_nome": 0, "scissione": 0,
                "fusione": 0, "spac": 0, "volume_primo_basso": 0, "meno_di_20_sedute": 0, "senza_serie_rettificata": 0, "quotazioni": 0}
    soc = []
    for i, x in enumerate(serie):
        if i in via:
            continue
        g, s = x["g"], x["simbolo"]
        debutto = g["data"].iloc[0]
        if debutto <= pd.Timestamp("2016-07-01"):
            conteggi["presenti_dall_inizio"] += 1
            continue
        vic = [n for dd, n in societari.get(s, []) if abs((dd - debutto).days) <= 15]
        if vic:
            conteggi[vic[0].replace("cambio di nome", "cambio_di_nome")] += 1
            continue
        if len(g) < MIN_SEDUTE:
            conteggi["meno_di_20_sedute"] += 1
            continue
        c, v = g["chiusura"].to_numpy(float), g["volume"].to_numpy(float)
        if motivo_spac(c):
            conteggi["spac"] += 1
            continue
        basso = volume_primo_basso(v)
        if basso:
            conteggi["volume_primo_basso"] += 1
            if not senza_filtro_volume:
                continue
        pos = d.cal.searchsorted(g["data"].to_numpy())
        a = adj.loc[s].reindex(g["data"]).to_numpy(float) if s in con_adj else np.full(len(g), np.nan)
        if np.isnan(a).all():
            conteggi["senza_serie_rettificata"] += 1
            continue
        R = np.full(d.T, np.nan)
        P = np.full(d.T, np.nan)
        Q = np.full(d.T, np.nan)
        R[pos], Q[pos] = c, v
        P[pos] = pd.Series(a).ffill().bfill().to_numpy()
        conteggi["quotazioni"] += 1
        soc.append({"id": f"{s}#{x['pezzo']}", "simbolo": s, "debutto": debutto, "primo": int(pos[0]), "ultimo": int(pos[-1]),
                    "R": R, "Q": Q, "P": P, "nome": d.nomi.get(s, ""), "facile": s in d.facile, "basso": basso})
    d.soc = soc
    d.conteggi = conteggi
    m = pd.read_csv(DATI / "prime100.csv", dtype=str, keep_default_na=False)
    d.prime = {(mm, s) for s, mm in zip(m["simbolo"], m["data"])}
    f = pd.read_csv(DATI / "fondi.csv", parse_dates=["data"])
    for nome in ("SPY", "IWM"):
        s = f[f["simbolo"] == nome].set_index("data")["chiusura"].reindex(d.cal)
        assert not s.isna().any(), "buchi in " + nome
        setattr(d, nome, s.to_numpy(float))
    d.tasso = contanti_giornalieri(d.cal).to_numpy()
    d.giorni = np.r_[0, np.diff(d.cal.values.astype("datetime64[D]")).astype(int)]
    return d


def indice_E(cal: pd.DatetimeIndex, debutto, giorni=180) -> int:
    return int(cal.searchsorted(debutto + pd.Timedelta(days=giorni)))


def segnale(soc: dict, e: int, a: int, b: int, saliti: bool, T: int):
    """Evento se i filtri al giorno del segnale (seduta prima dell'entrata) passano. Guarda solo indici <= entrata-1,
    poi l'esistenza della barra all'entrata (se manca l'ordine non si esegue). Ritorna (evento, motivo)."""
    ent, usc = e + a, e + b
    sig = ent - 1
    if e >= T or usc >= T:
        return None, "oltre_la_fine"
    if sig < 0 or sig < soc["primo"]:
        return None, "prima_del_debutto"
    R, Q = soc["R"], soc["Q"]
    if np.isnan(R[sig]) or np.isnan(R[ent]):
        return None, "senza_scambi"
    w = R[max(0, sig - FINESTRA_DOL + 1):sig + 1] * Q[max(0, sig - FINESTRA_DOL + 1):sig + 1]
    w = w[~np.isnan(w)]
    if len(w) < MIN_SEDUTE:
        return None, "poca_storia"
    if R[sig] < PREZZO_MIN:
        return None, "prezzo_sotto_5"
    med = float(np.median(w))
    if med < DOLLARI_MIN:
        return None, "scambi_sotto_5_milioni"
    if saliti and not soc["P"][sig] > soc["P"][soc["primo"]]:
        return None, "non_salito"
    usc_vera = min(usc, soc["ultimo"])
    if usc_vera <= ent:
        return None, "sparito"
    return {"soc": soc, "ent": ent, "usc": usc_vera, "med": med, "E": e}, "ok"


def eventi(d: Dati, var: dict, scelta_E=None) -> tuple[list, dict]:
    out, motivi = [], {}
    for soc in d.soc:
        e = scelta_E[soc["id"]] if scelta_E is not None else indice_E(d.cal, soc["debutto"])
        if scelta_E is not None and e < 0:
            continue
        ev, m = segnale(soc, e, var["a"], var["b"], var["saliti"], d.T)
        motivi[m] = motivi.get(m, 0) + 1
        if ev:
            out.append(ev)
    return out, motivi


# ------------------------------------------------------------------ il conto
def requisito(valore_corto: float, prezzo_grezzo: float) -> float:
    if prezzo_grezzo >= 5:
        return valore_corto * max(5.0 / prezzo_grezzo, 0.30)
    return valore_corto * max(2.5 / prezzo_grezzo, 1.0)


def comm(d, simbolo, t) -> float:
    if simbolo in ("SPY", "IWM"):
        return COMM_ALTE
    mesi = getattr(d, "_mesi_prima", None)
    if mesi is None:
        mesi = d._mesi_prima = [str(m - 1) for m in d.cal.to_period("M")]
    return COMM_ALTE if (mesi[t], simbolo) in d.prime else COMM_ALTRE


def simula(d, evs: list, spy: bool, prestito=PRESTITO, compensato=False, inizio=None, dettaglio=False):
    """Conto giornaliero da `inizio` (indice). Ritorna (rendimenti, info, eventi chiusi)."""
    t0 = int(d.cal.searchsorted(GIUDIZIO)) - 1 if inizio is None else inizio
    ent: dict = {}
    for e in sorted(evs, key=lambda e: (-e["med"], e["soc"]["id"])):
        ent.setdefault(e["ent"], []).append(e)
    Eq = 1.0
    qs = 0.0
    if spy:
        qs = Eq / d.SPY[t0]
        Eq -= COMM_ALTE * 1.0
        qs = Eq / d.SPY[t0]
    aperte: list = []
    chiusi: list = []
    x = np.zeros(d.T - t0 - 1)
    info = {"entrati": 0, "saltati_posti": 0, "saltati_leva": 0, "riduzioni_leva": 0, "chiusure_forzate": 0, "lorda_max": 0.0,
            "aperte_media": 0.0, "aperte_max": 0, "giorni_con_debito": 0, "costi": 0.0, "prestito": 0.0, "interesse_debito": 0.0,
            "conto_azzerato": False}

    def chiudi(p, t, quota=1.0):
        nonlocal Eq
        s = p["ev"]["soc"]
        vs, vi = p["n"] * s["P"][t_ult(s, t)] * quota, p["ni"] * d.IWM[t] * quota
        costo = comm(d, s["simbolo"], t) * vs + (COMM_ALTE + SEC) * vi
        Eq -= costo
        info["costi"] += costo
        p["costo"] += costo

    def t_ult(s, t):
        return min(t, s["ultimo"])

    def prezzo(s, t):
        k = t_ult(s, t)
        while np.isnan(s["P"][k]):
            k -= 1
        return s["P"][k]

    def grezzo(s, t):
        k = t_ult(s, t)
        while np.isnan(s["R"][k]):
            k -= 1
        return s["R"][k]

    def t_ult_prezzo(s, t):
        return prezzo(s, t)

    for t in range(t0 + 1, d.T):
        prima = Eq
        if Eq <= 0:
            x[t - t0 - 1] = 0.0
            continue
        corti = sum(p["n"] * prezzo(p["ev"]["soc"], t - 1) for p in aperte)
        lunghi = sum(p["ni"] for p in aperte) * d.IWM[t - 1] + qs * d.SPY[t - 1]
        cassa = prima - lunghi
        if cassa > 0:
            Eq += cassa * d.tasso[t]
        deb = max(lunghi - prima - (corti if compensato else 0.0), 0.0)
        if deb > 0:
            i = deb * DEBITO * d.giorni[t] / 360.0
            Eq -= i
            info["interesse_debito"] += i
            info["giorni_con_debito"] += 1
        fee = corti * prestito * d.giorni[t] / 360.0
        Eq -= fee
        info["prestito"] += fee
        Eq += qs * (d.SPY[t] - d.SPY[t - 1])
        for p in aperte:
            s = p["ev"]["soc"]
            g_corto = -p["n"] * (prezzo(s, t) - prezzo(s, t - 1))
            g_iwm = p["ni"] * (d.IWM[t] - d.IWM[t - 1])
            Eq += g_corto + g_iwm
            p["pnl"] += g_corto + g_iwm
            p["costo"] += p["n"] * prezzo(s, t - 1) * prestito * d.giorni[t] / 360.0
        # uscite alla chiusura
        for p in [p for p in aperte if p["ev"]["usc"] <= t]:
            chiudi(p, t)
            aperte.remove(p)
            chiusi.append(p)
        # margine
        if aperte or qs:
            serve = sum(requisito(p["n"] * prezzo(p["ev"]["soc"], t), grezzo(p["ev"]["soc"], t)) + 0.25 * p["ni"] * d.IWM[t]
                        for p in aperte) + 0.25 * qs * d.SPY[t]
            if aperte and Eq < serve:
                info["chiusure_forzate"] += 1
                for p in list(aperte):
                    chiudi(p, t)
                    aperte.remove(p)
                    p["forzata"] = True
                    chiusi.append(p)
        # tetto di leva
        if Eq > 0 and aperte:
            gamba = sum(p["n"] * prezzo(p["ev"]["soc"], t) + p["ni"] * d.IWM[t] for p in aperte)
            vs_spy = qs * d.SPY[t] if not spy else Eq
            if gamba + vs_spy > LEVA * Eq + 1e-12:
                quota = 1.0 - max(LEVA * Eq - vs_spy, 0.0) / gamba
                info["riduzioni_leva"] += 1
                for p in aperte:
                    chiudi(p, t, quota)
                    p["n"] *= 1 - quota
                    p["ni"] *= 1 - quota
        # SPY riportato al 100%
        if spy and Eq > 0:
            qs = Eq / d.SPY[t]
        # entrate alla chiusura
        for e in ent.get(t, []):
            if Eq <= 0:
                break
            if len(aperte) >= POSTI:
                info["saltati_posti"] += 1
                continue
            s = e["soc"]
            v = PESO * Eq
            gamba = sum(p["n"] * prezzo(p["ev"]["soc"], t) + p["ni"] * d.IWM[t] for p in aperte)
            if gamba + qs * d.SPY[t] + 2 * v > LEVA * Eq + 1e-9:
                info["saltati_leva"] += 1
                continue
            costo = (comm(d, s["simbolo"], t) + SEC) * v + COMM_ALTE * v
            Eq -= costo
            info["costi"] += costo
            aperte.append({"ev": e, "n": v / s["P"][t], "ni": v / d.IWM[t], "v0": v, "pnl": 0.0, "costo": costo, "forzata": False})
            info["entrati"] += 1
        if Eq <= 0:
            Eq = 0.0
            aperte, qs = [], 0.0
            info["conto_azzerato"] = True
        x[t - t0 - 1] = Eq / prima - 1
        corti = sum(p["n"] * prezzo(p["ev"]["soc"], t) for p in aperte)
        lorda = (corti + sum(p["ni"] for p in aperte) * d.IWM[t] + qs * d.SPY[t]) / Eq if Eq > 0 else 0.0
        info["lorda_max"] = max(info["lorda_max"], lorda)
        info["aperte_media"] += len(aperte)
        info["aperte_max"] = max(info["aperte_max"], len(aperte))
    info["aperte_media"] /= len(x)
    return pd.Series(x, index=d.cal[t0 + 1:]), info, chiusi


def serie_spy(d, indice):
    s = pd.Series(d.SPY, index=d.cal)
    return (s / s.shift(1) - 1).reindex(indice)


def riassunto(d, x: pd.Series) -> dict:
    spy = serie_spy(d, x.index)
    con = contanti_giornalieri(x.index)
    es = E.esame(x, confronto=spy, contanti=con)
    m, ms = E.misure(x), E.misure(spy)
    beta = float(np.cov(x, spy)[0, 1] / spy.var(ddof=1))
    giu = spy < -0.02
    return {"giorni": len(x), "annuo_conto": m["annuo_composto"], "discesa": m["discesa_max"], "spy_annuo": ms["annuo_composto"],
            "spy_discesa": ms["discesa_max"], "criterio_proprietario": bool(m["annuo_composto"] > ms["annuo_composto"] and
                                                                           m["discesa_max"] >= ms["discesa_max"]),
            "sharpe_oltre_contanti": es["misure"]["sharpe"], "spy_sharpe_oltre": es["confronto_spy"]["misure"]["sharpe"],
            "t_robusto": es["in_vigore"]["t_robusto"], "probabilita": es["in_vigore"]["probabilita"],
            "prob_battere_spy": es["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "passa_esame": es["esame"]["passa_esame_e_confronto"], "motivi": "; ".join(es["esame"]["motivi"]),
            "anni_non_positivi": es["esame"]["anni_non_positivi"],
            "per_anno": {int(a): float((1 + g).prod() - 1) for a, g in x.groupby(x.index.year)},
            "spy_per_anno": {int(a): float((1 + g).prod() - 1) for a, g in spy.groupby(spy.index.year)},
            "beta": beta, "giorni_spy_giu_2": int(giu.sum()), "media_nei_giorni_giu": float(x[giu].mean()),
            "spy_media_nei_giorni_giu": float(spy[giu].mean())}


def tabella_eventi(d, chiusi) -> pd.DataFrame:
    righe = []
    for p in chiusi:
        e = p["ev"]
        s = e["soc"]
        k = e["usc"]
        while np.isnan(s["P"][k]):
            k -= 1
        rt = s["P"][k] / s["P"][e["ent"]] - 1
        ri = d.IWM[e["usc"]] / d.IWM[e["ent"]] - 1
        righe.append({"simbolo": s["simbolo"], "nome": s["nome"][:60], "debutto": s["debutto"].date(), "entrata": d.cal[e["ent"]].date(),
                      "uscita": d.cal[e["usc"]].date(), "anno": d.cal[e["ent"]].year, "rend_titolo": rt, "rend_iwm": ri,
                      "netto": (p["pnl"] - p["costo"]) / p["v0"], "lordo": ri - rt, "dollari_mediani": e["med"],
                      "facile_oggi": s["facile"], "forzata": p["forzata"]})
    return pd.DataFrame(righe).sort_values(["entrata", "simbolo"]) if righe else pd.DataFrame()


# ------------------------------------------------------------------ controllo degli errori di rettifica con Yahoo
def yahoo(simbolo: str) -> pd.Series | None:
    cart = DATI / "yahoo"
    cart.mkdir(exist_ok=True)
    f = cart / f"{simbolo}.csv"
    if not f.exists():
        import yfinance as yf
        x = None
        for t in range(2):
            x = yf.download(simbolo.replace(".", "-"), start="2016-01-01", end="2025-01-01", progress=False, auto_adjust=False)
            if x is not None and len(x):
                break
            time.sleep(1)
        if x is None or not len(x):
            pd.DataFrame(columns=["data", "adj"]).to_csv(f, index=False)
        else:
            if isinstance(x.columns, pd.MultiIndex):
                x.columns = x.columns.get_level_values(0)
            y = vault.taglia(pd.Series(x["Adj Close"].to_numpy(float), index=pd.DatetimeIndex(x.index).tz_localize(None)))
            pd.DataFrame({"data": y.index, "adj": y.to_numpy()}).to_csv(f, index=False)
    y = pd.read_csv(f)
    if not len(y):
        return None
    return pd.Series(y["adj"].to_numpy(float), index=pd.to_datetime(y["data"]))


def sospetti(d, evs: list) -> dict:
    """id società -> indici dei giorni da controllare dentro le finestre degli eventi."""
    out: dict = {}
    for e in evs:
        s = e["soc"]
        k = np.arange(e["ent"], e["usc"] + 1)
        k = k[~np.isnan(s["P"][k])]
        for a, b in zip(k[:-1], k[1:]):
            r_adj, r_raw = s["P"][b] / s["P"][a], s["R"][b] / s["R"][a]
            if abs(r_adj - 1) > 0.30 or abs(r_adj / r_raw - 1) > 0.02:
                out.setdefault(s["id"], set()).add((int(a), int(b)))
    return out


def correggi_con_yahoo(d, evs_tutti: list) -> list:
    registro = []
    per_id = {s["id"]: s for s in d.soc}
    for ident, coppie in sorted(sospetti(d, evs_tutti).items()):
        s = per_id[ident]
        y = yahoo(s["simbolo"])
        stato = "Yahoo non ha la serie"
        yy = None
        if y is not None:
            yy = y.reindex(d.cal).to_numpy(float)
            com = ~np.isnan(s["P"][1:]) & ~np.isnan(s["P"][:-1]) & ~np.isnan(yy[1:]) & ~np.isnan(yy[:-1])
            if com.sum() < 60 or (np.abs(s["P"][1:][com] / s["P"][:-1][com] - yy[1:][com] / yy[:-1][com]) < 0.02).mean() < 0.9:
                stato, yy = "Yahoo: altro titolo o serie troppo corta", None
        for a, b in sorted(coppie):
            r_adj = s["P"][b] / s["P"][a]
            riga = {"simbolo": s["simbolo"], "data": str(d.cal[b].date()), "grezzo": s["R"][b] / s["R"][a] - 1,
                    "rettificato": r_adj - 1, "yahoo": np.nan, "esito": stato}
            if yy is not None and not np.isnan(yy[a]) and not np.isnan(yy[b]):
                r_y = yy[b] / yy[a]
                riga["yahoo"] = r_y - 1
                if abs(r_y - r_adj) > 0.10:
                    s["P"][b:] *= r_y / r_adj
                    riga["esito"] = "corretto con Yahoo"
                else:
                    riga["esito"] = "confermato da Yahoo"
            elif yy is not None:
                riga["esito"] = "Yahoo senza quel giorno"
            registro.append(riga)
    return registro


# ------------------------------------------------------------------ controllo dei dati e 50 casi (nessun rendimento di evento)
def controllo_dati():
    d = carica()
    RIS.mkdir(exist_ok=True)
    evs, motivi = eventi(d, VARIANTI["V1"])
    anni = {}
    for e in evs:
        a = d.cal[e["ent"]].year
        anni[a] = anni.get(a, 0) + 1
    usciti = sum(1 for s in d.soc if s["ultimo"] < d.T - 30)
    out = {"conteggi_universo": d.conteggi, "quotazioni_uscite_prima_del_2024_12": usciti, "eventi_V1_per_anno": dict(sorted(anni.items())),
           "eventi_V1": len(evs), "motivi_V1": motivi}
    (RIS / "controllo_dati.json").write_text(json.dumps(out, indent=1))
    rng = np.random.default_rng(SEME)
    scelti = sorted(rng.choice(len(evs), size=50, replace=False))
    righe = []
    for i in scelti:
        s = evs[i]["soc"]
        k = np.flatnonzero(~np.isnan(s["R"]))
        v = s["Q"][k]
        primo_yahoo = ""
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s['simbolo'].replace('.', '-')}",
                             params={"range": "1mo", "interval": "1d"}, headers={"User-Agent": "Mozilla/5.0"}, timeout=30).json()
            m = r["chart"]["result"][0]["meta"]
            primo_yahoo = str(pd.Timestamp(m["firstTradeDate"], unit="s").date())
            nome_yahoo = m.get("longName", "")
        except Exception:
            nome_yahoo = ""
        righe.append({"simbolo": s["simbolo"], "debutto": s["debutto"].date(), "primo_yahoo": primo_yahoo, "nome_yahoo": nome_yahoo,
                      "nome": s["nome"][:90], "chiusure_prime5": " ".join(f"{z:.2f}" for z in s["R"][k][:5]),
                      "volume_primo_su_mediana": round(float(v[0] / np.median(v[1:21])), 1), "primo_volume": int(v[0])})
        time.sleep(0.3)
    pd.DataFrame(righe).to_csv(RIS / "controllo_50.csv", index=False)
    print(json.dumps(out))


# ------------------------------------------------------------------ registro
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni",
           "annuo_conto", "discesa_max", "spy_annuo", "spy_discesa", "criterio_proprietario", "sharpe_oltre_contanti", "t_robusto",
           "probabilita", "prob_battere_spy", "anni_non_positivi", "costo_medio_per_evento", "esito", "note"]


def registra(variante, parametri, r=None, info=None, costo=None, esito="", note=""):
    testo = json.dumps(parametri, sort_keys=True)
    try:
        commit = subprocess.run(["git", "-C", str(QUI), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        commit = ""
    riga = {k: "" for k in COLONNE}
    riga.update({"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 138, "variante": variante,
                 "parametri": testo, "impronta_parametri": hashlib.sha1(testo.encode()).hexdigest()[:10],
                 "scala_di_tempo": "sedute; ordini alla chiusura; conto giornaliero", "commit": commit, "seme": SEME, "esito": esito,
                 "note": note})
    if r:
        for k in ("giorni", "annuo_conto", "discesa", "spy_annuo", "spy_discesa", "criterio_proprietario", "sharpe_oltre_contanti",
                  "t_robusto", "probabilita", "prob_battere_spy", "anni_non_positivi"):
            col = "discesa_max" if k == "discesa" else k
            v = r[k]
            riga[col] = round(v, 5) if isinstance(v, float) else v
    if info:
        riga["operazioni"] = info["entrati"]
    if costo is not None:
        riga["costo_medio_per_evento"] = round(costo, 5)
    nuovo = not REGISTRO.exists()
    with open(REGISTRO, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow(riga)


# ------------------------------------------------------------------ prova
PROMOSSE = {13: ("serie_1.csv", "netto"), 20: ("chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"), 50: ("serie_nette.csv.gz", "B3_VIX9D"), 56: ("rendimenti_giornalieri.csv", "4"),
            88: ("rendimenti_giornalieri.csv", "V3_sul_conto"), 96: ("rendimenti_giornalieri.csv", "V4"), 116: ("rendimenti_giornalieri.csv", "V5")}


def correlazioni():
    """Correlazione dei rendimenti giornalieri (2017-2024) con le serie delle promosse. Non calcola niente di nuovo sul periodo chiuso."""
    mie = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    out = {}
    for n, (nome, col) in PROMOSSE.items():
        t = pd.read_csv(QUI.parent / f"prova_{n:03d}" / "risultati" / nome, index_col=0, parse_dates=True)
        colonna = col if col in t.columns else next(c for c in t.columns if c.startswith(col))
        y = vault.taglia(t[colonna].astype(float))
        com = mie.index.intersection(y.dropna().index)
        out[n] = {"colonna": colonna, "giorni": len(com), **{v: round(float(mie.loc[com, v].corr(y.loc[com])), 2) for v in mie.columns}}
    tab = pd.DataFrame(out).T
    tab.to_csv(RIS / "correlazioni.csv", index_label="prova")
    print(tab.to_string(index=False))


def main():
    d = carica()
    RIS.mkdir(exist_ok=True)
    tutti_ev = []
    for var in VARIANTI.values():
        tutti_ev += eventi(d, var)[0]
    errori = correggi_con_yahoo(d, tutti_ev)
    pd.DataFrame(errori).to_csv(RIS / "errori_dati.csv", index=False)
    ris, serie = {}, {}
    for nome, var in VARIANTI.items():
        par = {**var, "peso": PESO, "posti": POSTI, "prestito": PRESTITO, "prezzo_min": PREZZO_MIN, "dollari_min": DOLLARI_MIN}
        try:
            evs, motivi = eventi(d, var)
            x, info, chiusi = simula(d, evs, var["spy"])
            vault.controlla_serie(x)
            r = riassunto(d, x)
            tab = tabella_eventi(d, chiusi)
            tab.to_csv(RIS / f"eventi_{nome}.csv", index=False)
            costo = float((tab["lordo"] - tab["netto"]).mean())
            stat = {"eventi": len(tab), "lordo_medio": float(tab["lordo"].mean()), "netto_medio": float(tab["netto"].mean()),
                    "netto_mediano": float(tab["netto"].median()), "in_guadagno": float((tab["netto"] > 0).mean()),
                    "titolo_medio": float(tab["rend_titolo"].mean()), "iwm_medio": float(tab["rend_iwm"].mean()),
                    "netto_per_anno": {int(a): float(g) for a, g in tab.groupby("anno")["netto"].mean().items()},
                    "eventi_per_anno": {int(a): int(g) for a, g in tab.groupby("anno").size().items()},
                    "prestabili_oggi": {str(bool(k)): [int(len(g)), float(g["netto"].mean())] for k, g in tab.groupby("facile_oggi")},
                    "peggiore": float(tab["netto"].min()), "migliore": float(tab["netto"].max())}
            ris[nome] = {"riassunto": r, "conto": info, "eventi": stat, "motivi_scarto": motivi}
            serie[nome] = x
            registra(nome, par, r, info, costo, "passa" if r["passa_esame"] else "non passa", r["motivi"])
        except Exception as ex:
            registra(nome, par, esito="errore", note=repr(ex))
            traceback.print_exc()
    tab_s = pd.DataFrame(serie)
    tab_s["SPY"] = serie_spy(d, tab_s.index)
    tab_s.index.name = "data"
    tab_s.to_csv(RIS / "rendimenti_giornalieri.csv")
    # accanto (dichiarati in AMBIGUITA.md, non sono varianti)
    acc = {}
    for nome, var in VARIANTI.items():
        evs = eventi(d, var)[0]
        for etichetta, kw in (("prestito10", dict(prestito=0.10)), ("prestito30", dict(prestito=0.30)), ("debito_compensato", dict(compensato=True))):
            x, info, _ = simula(d, evs, var["spy"], **kw)
            acc[f"{nome}_{etichetta}"] = riassunto(d, x)
            registra(f"{nome}_{etichetta}", {**var, **kw, "accanto": True}, acc[f"{nome}_{etichetta}"], info, esito="accanto")
        x, info, _ = simula(d, [e for e in evs if e["soc"]["facile"]], var["spy"])
        acc[f"{nome}_solo_prestabili_oggi"] = riassunto(d, x)
        registra(f"{nome}_solo_prestabili_oggi", {**var, "accanto": True, "solo_prestabili_oggi": True}, acc[f"{nome}_solo_prestabili_oggi"], info,
                 esito="accanto (guarda avanti)")
    d2 = carica(senza_filtro_volume=True)
    e2 = [eventi(d2, v)[0] for v in VARIANTI.values()]
    correggi_con_yahoo(d2, [e for lista in e2 for e in lista])
    for (nome, var), evs in zip(VARIANTI.items(), e2):
        x, info, _ = simula(d2, evs, var["spy"])
        acc[f"{nome}_senza_filtro_volume"] = riassunto(d2, x)
        registra(f"{nome}_senza_filtro_volume", {**var, "accanto": True, "senza_filtro_volume": True}, acc[f"{nome}_senza_filtro_volume"], info,
                 esito="accanto")
    # controllo a caso
    rng = np.random.default_rng(SEME)
    evs1 = eventi(d, VARIANTI["V1"])[0]
    societa = [e["soc"] for e in evs1]
    cand = {}
    for s in societa:
        g = np.arange(60, 401)
        g = g[np.abs(g - 180) > 30]
        cand[s["id"]] = g
    finti = []
    tutti_finti = []
    for giro in range(N_CONTROLLI):
        scelta = {s["id"]: -1 for s in d.soc}
        for s in societa:
            scelta[s["id"]] = indice_E(d.cal, s["debutto"], int(rng.choice(cand[s["id"]])))
        finti.append(eventi(d, VARIANTI["V1"], scelta_E=scelta)[0])
    cont = None
    for giro, evs in enumerate(finti):
        x, info, chiusi = simula(d, evs, False)
        m = E.misure(x)
        lordo = np.mean([(d.IWM[e["usc"]] / d.IWM[e["ent"]] - 1) - (prezzo_a(e["soc"], e["usc"]) / e["soc"]["P"][e["ent"]] - 1) for e in evs])
        cont = contanti_giornalieri(x.index) if cont is None else cont
        sh = E.sharpe(x - cont)
        tutti_finti.append({"giro": giro, "annuo": m["annuo_composto"], "discesa": m["discesa_max"], "sharpe_oltre": sh,
                            "eventi": info["entrati"], "lordo_medio": lordo})
    fin = pd.DataFrame(tutti_finti)
    fin.to_csv(RIS / "controllo_a_caso.csv", index=False)
    v1 = ris["V1"]
    caso = {"giri": len(fin), "annuo_mediano": float(fin["annuo"].median()), "annuo_5_95": [float(fin["annuo"].quantile(q)) for q in (0.05, 0.95)],
            "sharpe_mediano": float(fin["sharpe_oltre"].median()), "lordo_medio": float(fin["lordo_medio"].mean()),
            "lordo_medio_5_95": [float(fin["lordo_medio"].quantile(q)) for q in (0.05, 0.95)],
            "percentile_V1_annuo": float((fin["annuo"] < v1["riassunto"]["annuo_conto"]).mean()),
            "percentile_V1_sharpe": float((fin["sharpe_oltre"] < v1["riassunto"]["sharpe_oltre_contanti"]).mean()),
            "percentile_V1_lordo": float((fin["lordo_medio"] < v1["eventi"]["lordo_medio"]).mean())}
    registra("controllo_a_caso", {"giri": N_CONTROLLI, "giorni": "60-400 fuori da 180+-30"}, esito="controllo", note=json.dumps(caso))
    (RIS / "risultati.json").write_text(json.dumps({"varianti": ris, "accanto": acc, "caso": caso}, indent=1, default=float))
    for n, v in ris.items():
        r, ev = v["riassunto"], v["eventi"]
        print(f"{n} ev={ev['eventi']} netto/ev={ev['netto_medio']:+.4f} annuo={r['annuo_conto']:+.4f} disc={r['discesa']:.3f} "
              f"SPY={r['spy_annuo']:+.4f}/{r['spy_discesa']:.3f} sh={r['sharpe_oltre_contanti']:.2f} t={r['t_robusto']:.2f} "
              f"pSPY={r['prob_battere_spy']:.2f} esame={r['passa_esame']} crit={r['criterio_proprietario']}")
    print("caso", json.dumps(caso))


def prezzo_a(s, k):
    while np.isnan(s["P"][k]):
        k -= 1
    return s["P"][k]


if __name__ == "__main__":
    if "--correlazioni" in sys.argv:
        correlazioni()
    else:
        controllo_dati() if "--controllo" in sys.argv else main()
