"""Prova 247: il conto giorno per giorno. SPY al 100% e, sopra, al massimo 5 accordi (lunga la presa, corta chi compra). Costi di stock/README.md."""
import numpy as np, pandas as pd
from stock.ricerca.prova_247.dati247 import CAL, N, SPY, DOPO_LO_SCORPORO

INIZIO = int(CAL.searchsorted(pd.Timestamp("2016-01-01")))
COMMISSIONE, SEC, FINRA, FINRA_MAX, DEBITO, PRESTITO, QUOTA, POSTI = 0.0043, 20.60e-6, 0.000166, 8.30, 0.0675, 0.03, 0.10, 5
ADJ, CH = SPY["Adj Close"].to_numpy(float), SPY["Close"].to_numpy(float)
GIORNI = np.r_[1, np.diff(CAL.values).astype("timedelta64[D]").astype(int)]


def spesa(q, p, vendita):
    q = abs(q)
    return q * COMMISSIONE + ((q * p * SEC + min(FINRA_MAX, q * FINRA)) if vendita else 0.0)


def prima_da(x, k):
    """Primo valore finito di x dall'indice k in poi (None se non c'e')."""
    w = np.flatnonzero(np.isfinite(x[k:]))
    return float(x[k + w[0]]) if len(w) else None


def ultimo_fino(x, k):
    w = np.flatnonzero(np.isfinite(x[: k + 1]))
    return float(x[w[-1]])


def simula(candidati, prestito=PRESTITO, compensato=False, capitale=10000.0):
    """candidati: dict con A, B (serie), rapp (rapporto al giorno prima dell'entrata), contanti, entra, fine, uscita ('conv' | 'close' | 'open'), pa, oa, ob (prezzi d'entrata), xa, xb (prezzi d'uscita a mano) , sim, simc.
    Restituisce la serie dei rendimenti e il riepilogo."""
    spy = capitale; cassa = -spesa(capitale / CH[INIZIO - 1], CH[INIZIO - 1], False); eq = capitale + cassa
    pos, R, fatti, conti = [], np.zeros(N), [], dict(posti_pieni=0, non_apribili=0, senza_prezzo=0, margine=0, spese=0.0, prestito=0.0, debito=0.0, min_margine=np.inf, max_aperti=0)
    R[INIZIO - 1] = eq / capitale - 1
    per_giorno = {}
    for u in sorted(candidati, key=lambda u: u["ordine"]): per_giorno.setdefault(u["entra"], []).append(u)

    def chiudi(p, pa, pb, t, costi=True):
        nonlocal cassa
        c = spesa(p["qa"], pa, True) + spesa(p["qb"], pb, False) if costi else 0.0
        v = p["qa"] * pa - p["qb"] * pb
        cassa += v - c; conti["spese"] += c; p["pl"] += v - c; p["uscita_g"] = t

    for t in range(INIZIO, N):
        prec = eq; gg = GIORNI[t]
        # interessi e prestito sui valori della sera prima
        lunghi = spy + sum(p["qa"] * p["va"] for p in pos); corti = sum(p["qb"] * p["vb"] for p in pos)
        deb = max(0.0, lunghi - eq - (corti if compensato else 0.0)) * DEBITO * gg / 360
        pre = corti * prestito * gg / 360
        cassa -= deb + pre; conti["debito"] += deb; conti["prestito"] += pre
        for p in pos:
            u = p["u"]; fa, fb = u["A"]["fr"][t], u["B"]["fr"][t]
            p["qa"] *= fa; p["qb"] *= fb; p["r"] *= fb / fa; p["va"] /= fa; p["vb"] /= fb
            div = p["qa"] * u["A"]["dv"][t] - p["qb"] * u["B"]["dv"][t]; cassa += div; p["pl"] += div - p["qb"] * p["vb"] * prestito * gg / 360
        # apertura: rotture, poi entrate
        for p in [p for p in pos if p["u"]["uscita"] == "open" and t >= p["u"]["fine"]]:
            u = p["u"]; pa = u.get("xa") or prima_da(u["A"]["o"], t); pb = u.get("xb") or prima_da(u["B"]["o"], t)
            if pa is None or pb is None: continue
            chiudi(p, pa, pb, t); pos.remove(p); fatti.append(p)
        for u in per_giorno.get(t, []):
            if len(pos) >= POSTI: conti["posti_pieni"] += 1; continue
            oa, ob = u["oa"], u["ob"]
            if not (oa and ob and np.isfinite(oa) and np.isfinite(ob)): conti["senza_prezzo"] += 1; continue
            fa, fb = u["A"]["fr"][t], u["B"]["fr"][t]; r = u["rapp"] * fb / fa
            qa = int(QUOTA * prec / (u["pa"] / fa)); qb = int(r * qa + 1e-9)
            if qa < 1 or qb < 1: conti["non_apribili"] += 1; continue
            c = spesa(qa, oa, False) + spesa(qb, ob, True)
            cassa += -qa * oa + qb * ob - c; conti["spese"] += c
            pos.append(dict(u=u, qa=qa, qb=qb, r=r, va=oa, vb=ob, pl=-qa * oa + qb * ob - c, entrata_g=t, dollari=qa * oa, corto=qb * ob))
        conti["max_aperti"] = max(conti["max_aperti"], len(pos))
        # chiusura
        spy *= ADJ[t] / ADJ[t - 1]
        for p in pos:
            u = p["u"]; cb = u["B"]["c"][t]; ca = u["A"]["c"][t]
            if np.isfinite(cb): p["vb"] = float(cb)
            if np.isfinite(ca): p["va"] = float(ca)
            elif u["uscita"] == "conv": p["va"] = p["r"] * p["vb"] + u["contanti"]
        for p in [p for p in pos if p["u"]["uscita"] in ("conv", "close") and t >= p["u"]["fine"] and not (p["u"]["stato"] == "aperto")]:
            u = p["u"]
            if u["uscita"] == "conv":
                d = u["B"]["dv"][t + 1] if t + 1 < N and (u["simc"], str(CAL[t + 1].date())) in DOPO_LO_SCORPORO else 0.0       # chi riceve le azioni non ha la distribuzione, il corto si'
                v = p["qa"] * (u["contanti"] + p["r"] * (p["vb"] - d)) - p["qb"] * p["vb"]
                cassa += v; p["pl"] += v; p["uscita_g"] = t
            else:
                chiudi(p, p["va"], p["vb"], t, costi=False)
            pos.remove(p); fatti.append(p)
        eq = cassa + spy + sum(p["qa"] * p["va"] - p["qb"] * p["vb"] for p in pos)
        # margine
        req = 0.30 * spy + sum(0.25 * p["qa"] * p["va"] + (max(5 * p["qb"], 0.30 * p["qb"] * p["vb"]) if p["vb"] >= 5 else max(2.5 * p["qb"], p["qb"] * p["vb"])) for p in pos)
        conti["min_margine"] = min(conti["min_margine"], eq / req)
        if eq < req and pos:
            conti["margine"] += 1
            for p in list(pos): chiudi(p, p["va"], p["vb"], t); pos.remove(p); fatti.append(p)
            eq = cassa + spy
        # SPY di nuovo al 100%
        delta = eq - spy; c = spesa(delta / CH[t], CH[t], delta < 0)
        cassa -= delta + c; spy = eq; conti["spese"] += c; eq -= c
        R[t] = eq / prec - 1
    for p in pos:                                            # aperti al 31/12/2024: valutati all'ultima chiusura
        v = p["qa"] * p["va"] - p["qb"] * p["vb"]; p["pl"] += v; p["uscita_g"] = N - 1; fatti.append(p)
    conti["finale"] = eq
    return pd.Series(R[INIZIO:], index=CAL[INIZIO:]), fatti, conti
