"""Prova 244: il conto di 10.000 $ giorno per giorno: 100% SPY, cestino corto, IWM di copertura, con tutti i costi di stock/README.md."""
import math
import numpy as np, pandas as pd
from stock.ricerca.prova_244.casi import D, DATI
from stock.ricerca.prova_244.universo import calendario
from stock.ricerca.rettifiche import ELENCO

CAPITALE, QUOTA, POSTI = 10000.0, 0.02, 25


def fondi_quotati():
    S = calendario()
    I = pd.read_csv(DATI / "yahoo_IWM.csv", parse_dates=["Date"]).set_index("Date").reindex(S.index)
    assert I.AdjClose.notna().all() and S["Adj Close"].notna().all(), "buco nei prezzi di SPY o IWM"
    return S.index, {"SPY": (S["Adj Close"].to_numpy(), S.Close.to_numpy()), "IWM": (I.AdjClose.to_numpy(), I.Close.to_numpy())}


def costo_azioni(n): return 0.0043 * abs(n)


def costo_vendita(dollari, n): return 20.60e-6 * dollari + min(0.000166 * abs(n), 8.30)


def serie(d, cal, e, simbolo):
    """d: barre di una serie (g, o_r, c_r, o_a, c_a, v). Sul calendario; rettifiche sbagliate neutralizzate; troncata al primo buco oltre 10 sedute dopo l'entrata."""
    y = d[d.v > 0].drop_duplicates("g").set_index("g")[["o_r", "c_r", "o_a", "c_a", "v"]].reindex(cal).astype("float64")
    R = serie.rettifiche
    for g in R.get(simbolo, []):
        if g in y.index:
            prima = y.c_a[y.index < g].dropna()
            if len(prima) and y.o_a.get(g, 0) > 0:
                f = y.o_a[g] / prima.iloc[-1]; y.loc[y.index < g, ["o_a", "c_a"]] *= f
    v = np.flatnonzero(y.c_a.notna().to_numpy()); prec = v[v <= e - 1]
    if len(prec):
        seq = v[v >= prec[-1]]; buchi = np.flatnonzero(np.diff(seq) > 11)
        if len(buchi): y.iloc[seq[buchi[0]] + 1:] = np.nan
    return {k: y[k].to_numpy() for k in y.columns}


serie.rettifiche = {s: list(pd.to_datetime(x.giorno)) for s, x in pd.read_csv(ELENCO, keep_default_na=False).groupby("simbolo")}


def posizione(y, e, tenuta, n_cal, asta_entrata=None, asta_uscita=None, piu30=False):
    """Prezzi corretti di entrata e uscita di un corto. None se non apribile (nessuno scambio quel giorno)."""
    if not y["o_a"][e] > 0: return None
    fatt = y["o_a"][e] / y["o_r"][e]
    ing = asta_entrata * fatt if asta_entrata and asta_entrata > 0 else y["o_a"][e]
    prima_adj, prima_raw = y["c_a"][e - 1], y["c_r"][e - 1]
    if not (prima_adj > 0 and prima_raw > 0): return None
    ing_raw = ing / fatt
    u = e + tenuta; sospeso = False; usc = None; senza_asta = not (asta_entrata and asta_entrata > 0)
    chiusure = y["c_a"][e:min(u, n_cal)]; buone = chiusure[~np.isnan(chiusure)]; ultimo = buone[-1] if len(buone) else ing
    if u < n_cal:
        if y["o_a"][u] > 0:
            usc = asta_uscita * y["o_a"][u] / y["o_r"][u] if asta_uscita and asta_uscita > 0 else y["o_a"][u]
        else:
            sospeso = True; usc = ultimo * (1.3 if piu30 else 1.0)
    return dict(e=e, u=u, ing=ing, ing_raw=ing_raw, prima=prima_adj * ing_raw / ing, usc=usc, sospeso=sospeso, senza_asta=senza_asta, c_a=y["c_a"], c_r=y["c_r"])


def simula(casi, cal, F, iwm=True, compensato=False, dettaglio=False):
    """casi: lista di posizioni in ordine di (entrata, accettazione). Rende la serie giornaliera del conto."""
    n = len(cal); giorni = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    per_giorno = {}
    for p in casi: per_giorno.setdefault(p["e"] + 1, []).append(p)          # +1: l'indice 0 di cal è il 31/12/2015
    fine_sett = np.r_[cal.isocalendar().week.to_numpy()[1:] != cal.isocalendar().week.to_numpy()[:-1], True]
    cassa, unita = CAPITALE, {"SPY": 0.0, "IWM": 0.0}; aperte = []; E = np.empty(n); R = dict(saltati=0, non_apribili=0, senza_scambio=0, aperte=0, forzate=0, sospese=0, senza_asta=0, costi=0.0, prestito=0.0, debito=0.0, esposizione=[], operazioni=[])

    def valore(nome, t): return unita[nome] * F[nome][0][t]

    def muovi(nome, obiettivo, t):
        nonlocal cassa
        delta = obiettivo - valore(nome, t)
        if abs(delta) < 1: return
        q = abs(delta) / F[nome][1][t]; c = costo_azioni(q) + 0.0002 * abs(delta) + (costo_vendita(-delta, q) if delta < 0 else 0.0)
        cassa -= delta + c; unita[nome] = obiettivo / F[nome][0][t]; R["costi"] += c

    def copri(p, prezzo, t, motivo):
        nonlocal cassa
        dollari = p["unita"] * prezzo; q = dollari / p["raw_ultimo"] if motivo == "forzata" else p["azioni"]; c = costo_azioni(q)
        cassa -= dollari + c; R["costi"] += c; aperte.remove(p)
        R["operazioni"].append((cal[p["e"] + 1], cal[t], p["caso"], p["serie"], p["nozionale"], p["nozionale"] - dollari - p["costo_in"] - c, prezzo / p["ing"] - 1, motivo))

    def corti(): return sum(p["unita"] * p["ultimo"] for p in aperte)

    muovi("SPY", cassa, 0); E[0] = cassa + valore("SPY", 0)
    ieri_corti, ieri_lunghi = 0.0, valore("SPY", 0)
    for t in range(1, n):
        pres = ieri_corti * 0.03 * giorni[t] / 360
        base = -(cassa) if compensato else ieri_lunghi - E[t - 1]
        deb = max(0.0, base) * 0.0675 * giorni[t] / 360
        cassa -= pres + deb; R["prestito"] += pres; R["debito"] += deb
        i = t - 1                                                             # indice sulle sedute 2016-2024
        for p in [p for p in aperte if p["u"] == i]:                          # uscite nell'asta d'apertura
            if p["sospeso"]: R["sospese"] += 1
            copri(p, p["usc"], t, "sospeso" if p["sospeso"] else "scadenza")
        for p in per_giorno.get(t, []):
            if len(aperte) >= POSTI: R["saltati"] += 1; continue
            az = math.floor(QUOTA * E[t - 1] / p["prima"])
            if az < 1: R["non_apribili"] += 1; continue
            noz = az * p["ing_raw"]; c = costo_azioni(az) + costo_vendita(noz, az); cassa += noz - c; R["costi"] += c; R["aperte"] += 1; R["senza_asta"] += p["senza_asta"]
            aperte.append({**p, "azioni": az, "nozionale": noz, "unita": noz / p["ing"], "ultimo": p["ing"], "raw_ultimo": p["ing_raw"], "costo_in": c})
        for p in aperte:
            if p["c_a"][i] > 0: p["ultimo"], p["raw_ultimo"] = p["c_a"][i], p["c_r"][i]
        eq = lambda: cassa + valore("SPY", t) + valore("IWM", t) - corti()
        if fine_sett[t]:
            muovi("SPY", eq(), t); muovi("IWM", corti() if iwm else 0.0, t)

        def richiesto():
            m = 0.30 * (valore("SPY", t) + valore("IWM", t))
            for p in aperte:
                v = p["unita"] * p["ultimo"]; q = v / p["raw_ultimo"]
                m += max(2.5 * q, v) if p["raw_ultimo"] < 5 else max(5 * q, 0.30 * v)
            return m
        while aperte and eq() < richiesto():                                  # chiusura forzata alla chiusura
            p = max(aperte, key=lambda p: p["unita"] * p["ultimo"]); R["forzate"] += 1; copri(p, p["ultimo"], t, "forzata")
        if eq() < richiesto(): muovi("IWM", 0.0, t); muovi("SPY", max(0.0, eq()) / 0.30 * 0.99, t)
        E[t] = eq(); assert E[t] > 0, f"conto a zero il {cal[t]}"
        ieri_corti, ieri_lunghi = corti(), valore("SPY", t) + valore("IWM", t)
        R["esposizione"].append((len(aperte), ieri_corti / E[t]))
    r = pd.Series(E[1:] / E[:-1] - 1, index=cal[1:])
    R["finale"] = E[-1]; R["ancora_aperte"] = len(aperte)
    return (r, R) if dettaglio else r
