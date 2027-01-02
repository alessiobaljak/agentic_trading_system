"""Prova 081: il conto. Quote per coppia decise a un'ora fissa, posizioni in unità, tutte le spese di forex/README.md.

Ogni giorno: 1) all'ora dello scambio si valutano le posizioni e si porta ogni coppia alla quota chiesta (se manca il prezzo entro 5 minuti la coppia resta com'è fino
al giorno dopo); chi compra paga `differenza` a quell'ora sul valore comprato, ogni ordine paga `scarto`; 2) alle 17:00 di New York si valuta tutto in dollari al cambio di
quel momento e si contano gli interessi della notte (`spese.notte`, notte tripla compresa), margine in tutti e due i versi."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_081.base import istanti_new_york, tavola

CAL = ar.calendario()


@lru_cache(None)
def piano(ora) -> dict:
    """Tutto quello che serve al conto per l'ora detta, come matrici giorno per coppia."""
    gg = CAL; e, c = tavola(f"e{ora}"), tavola("chiusura"); m = e.fillna(tavola(f"s{ora}")).ffill(); cc = c.ffill()
    def cambio(t, v):                       # dollari per unità della valuta
        if v == "USD": return pd.Series(1.0, index=t.index)
        return t[v + "USD"] if v + "USD" in t else 1 / t["USD" + v]
    x = lambda t: np.column_stack([cambio(t, k[3:]).reindex(gg).to_numpy() for k in TUTTE]); ist = istanti_new_york(gg, ora)
    return {"ok": e.reindex(gg).notna().to_numpy(), "e": m.reindex(gg).to_numpy(), "c": cc.reindex(gg).to_numpy(), "xe": x(m), "xc": x(cc),
            "diff": np.column_stack([spese.differenza(k, ist) for k in TUTTE]), "scarto": np.array([spese.scarto(k) for k in TUTTE]),
            "lungo": np.column_stack([spese.notte(k, gg, 1) for k in TUTTE]), "corto": np.column_stack([spese.notte(k, gg, -1) for k in TUTTE])}


def conto(quote: pd.DataFrame, ora=11, doppia: bool = False, dettagli: bool = False, tetto: float = 5.0, minimo: float = 0.0, partenza: float = 10000.0):
    """quote = quota del conto (con il segno) per coppia e giorno, decisa prima dello scambio di quel giorno. tetto = somma delle quote assolute quando si apre: se la supera si
    riducono tutte insieme. minimo = taglia più piccola di un ordine in unità della prima valuta: le posizioni sono multipli di quella, sul conto di `partenza` dollari.
    Con dettagli dà anche il diario giornaliero del conto e, per coppia e giorno, posizione (quota alla chiusura), guadagno di prezzo, spese, interessi e numero di ordini."""
    p = piano(ora); q = quote.reindex(index=CAL, columns=TUTTE).fillna(0.0).to_numpy(); n, k = len(CAL), len(TUTTE)
    lordo = np.abs(q).sum(1); q = q * np.where(lordo > tetto, tetto / np.maximum(lordo, 1e-12), 1.0)[:, None]; pz = minimo / partenza; mult = 2.0 if doppia else 1.0
    conto_, unita = 1.0, np.zeros(k); ultimo = np.where(np.isnan(p["c"][0]), 0, p["c"][0]); serie = np.zeros(n); G = {x: np.zeros((n, k)) for x in ("posizione", "prezzo", "prima", "differenza", "scarto", "notte", "ordini")}; aperta, rimandati = np.zeros(n), np.zeros(n)
    for i in range(n):
        inizio = conto_; e, xe, c, xc = p["e"][i], p["xe"][i], p["c"][i], p["xc"][i]
        g1 = np.nan_to_num(unita * (e - ultimo) * xe); conto_ += g1.sum(); val = e * xe; cambia = p["ok"][i] & ((q[i] != 0) | (unita != 0))
        nuove = np.where(cambia, q[i] * conto_ / np.where(val > 0, val, 1), unita)
        if minimo:                                                             # multipli della taglia minima; non si muove per meno di tre quarti di taglia
            nuove = np.where(np.abs(nuove - unita) >= pz * .75, np.trunc(np.abs(nuove) / pz + .5) * pz * np.sign(nuove), unita); nuove = np.where(cambia & (q[i] == 0), 0.0, nuove)
        rimandati[i] = np.sum(~p["ok"][i] & (np.abs(q[i] - np.nan_to_num(unita * val) / conto_) > .05))        # coppie da muovere oggi senza prezzo entro 5 minuti: si riprova domani
        mossa = np.nan_to_num((nuove - unita) * val); cd = np.maximum(mossa, 0) * p["diff"][i] * mult; cs = np.abs(mossa) * p["scarto"]; conto_ -= cd.sum() + cs.sum(); unita = nuove
        aperta[i] = np.abs(np.nan_to_num(unita * val)).sum() / conto_; g2 = np.nan_to_num(unita * (c - e) * xc); vc = np.nan_to_num(unita * c * xc)
        nt = np.where(vc > 0, vc * p["lungo"][i], -vc * p["corto"][i]); conto_ += g2.sum() + nt.sum(); ultimo = np.where(np.isnan(c), ultimo, c); serie[i] = conto_ / inizio - 1
        for x, v in (("posizione", vc / conto_), ("prezzo", (g1 + g2) / inizio), ("prima", g1 / inizio), ("differenza", -cd / inizio), ("scarto", -cs / inizio), ("notte", nt / inizio), ("ordini", mossa / inizio)): G[x][i] = v
    s = pd.Series(serie, index=CAL)
    if not dettagli: return s
    G = {x: pd.DataFrame(v, index=CAL, columns=TUTTE) for x, v in G.items()}; d = pd.DataFrame({x: G[x].sum(axis=1) for x in ("prezzo", "differenza", "scarto")})
    d["notte_incassata"], d["notte_pagata"] = G["notte"].clip(lower=0).sum(axis=1), G["notte"].clip(upper=0).sum(axis=1); d["leva"], d["leva_apertura"], d["giro"] = G["posizione"].abs().sum(axis=1), aperta, G["ordini"].abs().sum(axis=1); d["rimandati"] = rimandati; return s, d, G


def operazioni(d: pd.DataFrame, G: dict, ora) -> pd.DataFrame:
    """Un'operazione = una coppia tenuta dallo stesso lato, da quando si apre a quando si chiude o si gira (i ritocchi di quota in mezzo stanno dentro). Guadagni in frazione del conto
    e in frazione della quota media tenuta. Niente prezzi."""
    R = []
    for c in TUTTE:
        pos, o = G["posizione"][c].to_numpy(), G["ordini"][c].to_numpy()
        if not (np.any(pos) or np.any(o)): continue
        lordo, pr, sp, nt = (x.to_numpy() for x in (G["prezzo"][c], G["prima"][c], G["differenza"][c] + G["scarto"][c], G["notte"][c])); da, tl, ts, tn = None, 0.0, 0.0, 0.0
        for i in range(len(pos)):
            prima, dopo = np.sign(pos[i - 1]) if i else 0, np.sign(pos[i])
            if da is not None and dopo != prima:                                # chiusa (o girata) allo scambio di oggi: fino allo scambio il guadagno è suo, le spese si dividono secondo il valore mosso
                q = abs(pos[i - 1]) / (abs(pos[i - 1]) + abs(pos[i])); R.append((CAL[da], CAL[i], c, int(prima), np.abs(pos[da:i]).mean(), tl + pr[i], ts + sp[i] * q, tn, False)); da = None
                if dopo != 0: da, tl, ts, tn = i, lordo[i] - pr[i], sp[i] * (1 - q), nt[i]
            elif da is not None: tl += lordo[i]; ts += sp[i]; tn += nt[i]
            elif dopo != 0: da, tl, ts, tn = i, lordo[i], sp[i], nt[i]
        if da is not None: R.append((CAL[da], CAL[-1], c, int(np.sign(pos[-1])), np.abs(pos[da:]).mean(), tl, ts, tn, True))
    t = pd.DataFrame(R, columns=["entrata", "uscita", "coppia", "lato", "quota_media", "lordo_conto", "spese_conto", "notti_conto", "ancora_aperta"]); t["netto_conto"] = t.lordo_conto + t.spese_conto + t.notti_conto
    t["lordo_bp"], t["netto_bp"] = (t[x] / t.quota_media * 1e4 for x in ("lordo_conto", "netto_conto")); t.insert(2, "ora", "16:10 Londra" if ora == "L" else f"{ora}:10 New York"); m = t.select_dtypes("number").columns; t[m] = t[m].round(7); return t.sort_values(["entrata", "coppia"]).reset_index(drop=True)


def riassunto(s: pd.Series) -> dict:
    from forex.ricerca.esame import giorni_efficaci, mesi_in_guadagno, sharpe
    v = s.to_numpy(); c = np.cumprod(1 + v); sh = sharpe(v)
    return {"annuo": c[-1] ** (260 / len(v)) - 1, "sharpe": sh, "t": sh * np.sqrt(giorni_efficaci(v) / 260), "discesa": (c / np.maximum(1, np.maximum.accumulate(c)) - 1).min(),
            "mesi": mesi_in_guadagno(s), **{str(a): float(x) for a, x in ((1 + s).groupby(s.index.year).prod() - 1).items()}}
