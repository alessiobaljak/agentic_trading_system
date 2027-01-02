"""Misure accanto per il giudizio della prova 87. Usa i sette programmi congelati senza cambiarli; scrive giudizio.csv (ricetta, voce, dettaglio, valore). Niente prezzi ne' quote dei fondi.

    FOREX_GIUDIZIO=87 PYTHONPATH=. python3 -m forex.ricerca.prova_087.analisi_giudizio
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, esame
from forex.ricerca.prova_087 import base, impara, motore, prezzi, ricette as ri, segnali as s

QUI = Path(__file__).parent
G = ar.calendario()
RIGHE = []


def scrivi(n, voce, dettaglio, valore): RIGHE.append((n, voce, str(dettaglio), valore))


def composto(y): return float((1 + y).prod() - 1)


def annuo(y): return float((1 + y).prod() ** (260 / len(y)) - 1)


def discesa(y):
    c = (1 + y).cumprod(); return float((c / np.maximum(1, c.cummax()) - 1).min())


def brevi(n, voce, x):
    """Riga corta per le misure accanto: ogni anno, intero periodo, pezzi di giudizio."""
    y = x["serie"]
    for a, z in y.groupby(y.index.year): scrivi(n, voce, a, 100 * composto(z))
    scrivi(n, voce, "annuo 2016-2024", 100 * annuo(y)); scrivi(n, voce, "annuo 2021-2024", 100 * annuo(y["2021":])); scrivi(n, voce, "sharpe 2016-2024", esame.sharpe(y)); scrivi(n, voce, "sharpe 2021-2024", esame.sharpe(y["2021":]))


def quote_dopo(x, colonne):
    o = x["operazioni"]; out = {}
    for c in colonne:
        q = o[o.coppia == c].set_index("giorno").quota_dopo; out[c] = q[~q.index.duplicated(keep="last")].reindex(G).ffill().fillna(0)
    return pd.DataFrame(out)


def dentro_il_giorno(x, Q, quanti=25):
    """Approssimata (come in tentativi/r44.py): posizioni dell'ultimo ordine, minuto per minuto, senza spese, nei giorni peggiori."""
    M = {c: ar.minuti(c, range(2016, 2025))["c"] for c in Q.columns}; pegg = []
    for d in x["serie"].nsmallest(quanti).index:
        i = G.get_loc(d); a = (G[i - 1] + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); o8 = motore.istante([d])[0].tz_localize(None)
        z = (d + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); tot = 0; ix = pd.date_range(a, z, freq="min")
        for c in Q.columns:
            t = M[c][a - pd.Timedelta(hours=72):z]; p = t.reindex(ix.union(t.index)).ffill().reindex(ix); r = p / p.iloc[0] - 1; q0, q1 = Q[c].iloc[i - 1], Q[c].iloc[i]; r8 = r.asof(o8)
            tot = tot + np.where(ix < o8, q0 * r, q0 * r8 + q1 * (r - r8))
        pegg.append((d, float(np.nanmin(tot))))
    return min(pegg, key=lambda v: v[1])


def misure(n):
    x = ri.calcola(n); y = x["serie"]; L = x["lordo"]; net = L - x["spese"] + x["interessi_pagati"] + x["interessi_incassati"]; op = x["operazioni"]
    salvata = pd.read_csv(QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"]
    scrivi(n, "differenza massima dalla serie del lancio", "", float((salvata - y).abs().max()))
    d2 = ri.calcola(n, per_differenza=2.0)["serie"]; senza = ri.calcola(n, senza_spese=True)["serie"]
    interi = ri.intere(x); Q = quote_dopo(x, L.columns)
    for a, z in [*[(str(k), str(k)) for k in range(2016, 2025)], ("2016", "2020"), ("2021", "2024"), ("2021", "2022"), ("2023", "2024"), ("2016", "2024")]:
        k = a if a == z else f"{a}-{z}"; v = y[a:z]; oo = op[(op.giorno >= f"{a}-01-01") & (op.giorno <= f"{z}-12-31")]; ii = interi[(interi.apre >= f"{a}-01-01") & (interi.apre <= f"{z}-12-31")]
        scrivi(n, "dopo le spese %", k, 100 * composto(v)); scrivi(n, "prima di spese e interessi %", k, 100 * composto(L[a:z].sum(axis=1))); scrivi(n, "conto rifatto senza spese %", k, 100 * composto(senza[a:z]))
        scrivi(n, "annuo dopo le spese %", k, 100 * annuo(v)); scrivi(n, "sharpe", k, esame.sharpe(v))
        scrivi(n, "spese (punti)", k, 100 * x["spese"][a:z].sum().sum()); scrivi(n, "interessi pagati (punti)", k, 100 * x["interessi_pagati"][a:z].sum().sum()); scrivi(n, "interessi incassati (punti)", k, 100 * x["interessi_incassati"][a:z].sum().sum())
        scrivi(n, "discesa %", k, 100 * discesa(v)); scrivi(n, "mesi in guadagno su 100", k, esame.mesi_in_guadagno(v)); scrivi(n, "ordini", k, len(oo)); scrivi(n, "operazioni intere (aperte nel periodo)", k, len(ii))
        if len(ii):
            scrivi(n, "media per operazione prima, dal file (punti base)", k, 1e4 * ii.lordo.mean()); scrivi(n, "media per operazione dopo, dal file (punti base)", k, 1e4 * ii.netto.mean())
            scrivi(n, "guadagno lordo diviso operazioni (punti base)", k, 1e4 * L[a:z].sum().sum() / len(ii)); scrivi(n, "guadagno netto diviso operazioni (punti base)", k, 1e4 * net[a:z].sum().sum() / len(ii))
        scrivi(n, "differenza doppia %", k, 100 * composto(d2[a:z])); scrivi(n, "giorno peggiore %", k, 100 * float(v.min())); scrivi(n, "leva media", k, float(Q[a:z].abs().sum(axis=1).mean()))
    scrivi(n, "giorno peggiore data", str(y.idxmin().date()), 100 * float(y.min()))
    scrivi(n, "leva massima", "", x["leva_massima"]); scrivi(n, "leva massima quando apre", "", x["leva_massima_quando_apre"])
    for a, z in (("2016", "2024"), ("2021", "2024")):
        v = y[a:z]; m = v.nlargest(10); scrivi(n, "10 giorni migliori: somma (punti)", f"{a}-{z}", 100 * m.sum()); scrivi(n, "somma di tutti i giorni (punti)", f"{a}-{z}", 100 * v.sum()); scrivi(n, "composto senza i 10 giorni migliori %", f"{a}-{z}", 100 * composto(v.drop(m.index)))
        for c in L.columns: scrivi(n, f"coppia netto (punti) {a}-{z}", c, 100 * net[a:z][c].sum())
    # per valuta contro dollaro (approssimata: esposizione dell'ultimo ordine per il movimento della valuta da 8:05 a 8:05)
    E = {}
    for c in L.columns:
        for v, sg in ((c[:3], 1), (c[3:], -1)): E[v] = E.get(v, 0) + sg * Q[c]
    for v in E:
        if v == "USD": continue
        coppia, sg = base.CONTRO[v]; o = prezzi.ore(coppia); p = (o[8] ** sg).reindex(G).ffill(); r = p.shift(-1) / p - 1
        for a, z in (("2016", "2024"), ("2021", "2024")): scrivi(n, f"valuta, prezzo (punti) {a}-{z}", v, 100 * float((E[v] * r)[a:z].sum()))
    # giorni senza prezzo alle 8:05
    man = pd.DataFrame({c: pd.isna(prezzi.ore(c)[8].reindex(G)) for c in L.columns})
    for a, z in man.groupby(man.index.year):
        scrivi(n, "giorni con almeno una coppia senza prezzo 8:05", a, int(z.any(axis=1).sum())); scrivi(n, "coppie-giorno senza prezzo 8:05", a, int(z.sum().sum()))
    tardi = [bool(man.at[g, c]) for g, c in zip(op.giorno, op.coppia)]; scrivi(n, "ordini eseguiti dopo le 8:05", "2016-2024", int(sum(tardi)))
    for d in ("2016-06-24", "2016-10-07", "2016-11-09", "2019-01-03", "2024-08-02", "2024-08-05", "2024-08-06"):
        scrivi(n, "giorno da ricordare %", d, 100 * float(y[d]))
    for c in L.columns:
        scrivi(n, "5 agosto 2024: quota in conto", c, float(Q.at[pd.Timestamp("2024-08-05"), c])); scrivi(n, "5 agosto 2024: netto (punti)", c, 100 * float(net.at[pd.Timestamp("2024-08-05"), c]))
    d, v = dentro_il_giorno(x, Q); scrivi(n, "peggior momento dentro un giorno % (approssimato)", str(d.date()), 100 * v)
    # il prezzo al posto del flusso, come in tentativi/r42.py
    q = s.giorni_di_borsa(); R1 = {}
    for v in ("EUR", "AUD", "NZD", "CAD", "JPY"):
        c, sg = base.CONTRO[v]; ch = prezzi.chiusure(c); R1[v] = np.log(ch ** sg).reindex(q.union(ch.index)).ffill().reindex(q).diff()

    def falso(l):
        if l is s.EUROPA: return s._scala(s._scala(R1["EUR"]).clip(-4, 4))
        if l is s.AMERICA: return R1["EUR"] * 0
        if l is ri.CINA or l is impara.CINA: return s._scala(s._scala((R1["AUD"] + R1["NZD"] + R1["CAD"]) / 3).clip(-4, 4))
        return s._scala(s._scala(R1[next(v for v, f in s.PROPRI.items() if f is l)]).clip(-4, 4))

    vero = s.tipico; s.tipico = falso; wf = ri.voluto(n); s.tipico = vero
    brevi(n, "prezzo al posto del flusso", motore.conto(wf, leva=ri.LEVA, soglia=ri.SOGLIA)); brevi(n, "prezzo al posto del flusso, verso opposto", motore.conto(-wf, leva=ri.LEVA, soglia=ri.SOGLIA))
    return y


def gambe():
    zero = dict(atlantico=0.0, blocco=0.0, incroci=0.0, cina=0.0); k = ri.RICETTE[2][1]
    for nome, tenute in (("atlantico", ("atlantico", "blocco")), ("incroci", ("incroci",)), ("cina", ("cina",))):
        x = motore.conto(ri.quote(**{**zero, **{t: k[t] for t in tenute}}), leva=ri.LEVA, soglia=ri.SOGLIA); brevi(2, f"gamba sola {nome}", x)


def pesi():
    """I segni e i pesi di ogni inizio d'anno: si ascolta la soluzione della regressione dentro impara.previsioni, senza toccarla."""
    presi = []; vera = np.linalg.solve

    def ascolta(A, B): w = vera(A, B); presi.append(w); return w

    np.linalg.solve = ascolta; impara.previsioni(); np.linalg.solve = vera
    for anno, w in zip(range(2016, 2025), presi):
        tab = w.reshape(3, len(s.FINESTRE))
        for i, g in enumerate(("Europa", "America", "Cina")):
            scrivi(1, "peso imparato, somma delle finestre (x1000)", f"{anno} {g}", 1000 * float(tab[i].sum()))
            for j, h in enumerate(s.FINESTRE): scrivi(1, "peso imparato (x1000)", f"{anno} {g} {h}", 1000 * float(tab[i, j]))


if __name__ == "__main__":
    serie = {n: misure(n) for n in (1, 2, 3)}; sh = [esame.sharpe(v) for v in serie.values()]
    for n, y in serie.items():
        a = esame.esame(y, sh); b = esame.giudizio(y)
        for nome, r in (("esame 2016-2024", a), ("giudizio 2021-2024", b)):
            for k in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo"): scrivi(n, nome, k, r[k])
            scrivi(n, nome, "esito", r["scritta"] if "scritta" in r else str(r["passa"])); scrivi(n, nome, "motivi", " | ".join(r["motivi"]))
        scrivi(n, "esame 2016-2024", "discesa_max", a["discesa_max"]); scrivi(n, "esame 2016-2024", "giorni_efficaci", a["giorni_efficaci"])
        print(n, a["scritta"], "| sh", round(a["sharpe"], 2), "t", round(a["t_robusto"], 2), "p", round(a["probabilita"], 2)); print(n, "giudizio", b["passa"], b["motivi"], "p", round(b["probabilita"], 3), "sh", round(b["sharpe"], 2))
    gambe(); pesi()
    pd.DataFrame(RIGHE, columns=["ricetta", "voce", "dettaglio", "valore"]).to_csv(QUI / "giudizio.csv", index=False, float_format="%.6g")
    print("righe", len(RIGHE))
