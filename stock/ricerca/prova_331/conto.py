"""Prova 331: conto giorno per giorno, esame e segnale rimescolato. Letture in AMBIGUITA.md.
Uso (dopo scarica.py, dati.py, minimi.py):  python3 -m stock.ricerca.prova_331.conto"""
import json
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_331 import dati as X
from stock.ricerca.vault import controlla_serie

warnings.filterwarnings("ignore")
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_331")
VERSIONI = {"V1": dict(tenuta=126), "V2": dict(tenuta=126), "V3": dict(tenuta=63)}
CAL = X.CAL
N = len(CAL)
IWM = pd.read_csv(X.IWM_F).Close.to_numpy(float)
GIORNI_CAL = np.r_[1, np.diff(CAL.values).astype("timedelta64[D]").astype(int)]
CASSA = contanti_giornalieri(CAL).to_numpy()
MESE = CAL.to_period("M")
FINE_MESE = np.r_[MESE[1:] != MESE[:-1], True]
SEC, FINRA, FINRA_MAX, ASTA, SCARTO = 20.60e-6, 0.000166, 8.30, 0.0043, 0.0005
PESO, POSTI = 0.04, 25


def prepara():
    """col -> dict di vettori sul calendario, più le tavole dell'universo per i titoli a caso."""
    m = pd.read_parquet(X.P / "minimi.parquet")
    giu = {c: pd.DatetimeIndex(h.data[h.giu]) for c, h in m[m.giu].groupby("col")}
    B = X.barre(set(m.col))
    S = {}
    for col, h in B.groupby("col", observed=True):
        h = X.serie(h, col)
        med = h.dollari.rolling(20).median()
        h = h.assign(med=med)
        a = h.reindex(CAL)
        g = np.zeros(N, bool)
        if col in giu:
            k = CAL.get_indexer(giu[col])
            g[k[k >= 0]] = True
        ult = np.flatnonzero(a.c_a.notna().to_numpy())
        if not len(ult):
            continue
        S[col] = dict(c_a=a.c_a.to_numpy(float), c_r=a.c_r.to_numpy(float), med=a["med"].to_numpy(float), giu=g, ultimo=int(ult[-1]), fine=h.index[-1])
    return S


def attivo201(s, i):
    return bool(s["giu"][i] or (i and s["giu"][i - 1]))


def simula(S, casi, tenuta, prestito=0.03):
    """casi: tabella (i, col, cik, forza). Rende rendimenti giornalieri, operazioni e conti di servizio."""
    entrate = {}
    for c in casi.itertuples():
        entrate.setdefault(c.i, []).append(c)
    conto, iwm, aperte, ops = 10000.0, 0.0, [], []
    R = np.zeros(N)
    spese = dict(prestito=0.0, ordini=0.0, debito=0.0)
    n = dict(senza_barra=0, gia_aperto=0, senza_posto=0, regola_201=0, meno_di_una_quota=0, oltre_200=0, forzate=0)
    interessi = 0.0
    venduto = np.zeros(N)
    lordo = np.zeros(N)
    pos = np.zeros(N)

    def costi(valore, quote, vendita, scarto=0.0):
        t = quote * ASTA + (valore * SEC + min(quote * FINRA, FINRA_MAX) if vendita else 0.0) + valore * scarto
        spese["ordini"] += t
        return t

    for i in range(N):
        prima = conto
        if i:
            cassa = max(0.0, conto - iwm) * CASSA[i]
            debito = max(0.0, iwm - conto) * 0.0675 * GIORNI_CAL[i] / 360
            pr = sum(p["v"] for p in aperte) * prestito * GIORNI_CAL[i] / 360
            conto += cassa - debito - pr
            interessi += cassa
            spese["debito"] += debito
            spese["prestito"] += pr
            r = iwm * (IWM[i] / IWM[i - 1] - 1)
            conto += r
            iwm += r
        restano = []
        for p in aperte:
            s = p["s"]
            px = s["c_a"][i]
            if px == px:
                v = p["q"] * px
                conto -= v - p["v"]
                p["v"], p["c_r"], p["c_a"] = v, s["c_r"][i], px
            motivo, scarto = None, 0.0
            if i >= p["i"] + tenuta:
                motivo = "tempo"
            elif i >= s["ultimo"] and s["ultimo"] < N - 1:
                motivo, scarto = "non più quotato", SCARTO
            elif i == N - 1:
                motivo = "fine periodo"
            if not motivo:
                restano.append(p)
                continue
            conto -= costi(p["v"], p["v"] / p["c_r"], False, scarto)
            tolto = min(iwm, p["v"])
            if tolto:
                iwm -= tolto
                conto -= costi(tolto, tolto / IWM[i], True)
            ops.append(dict(col=p["col"], entrata=str(CAL[p["i"]].date()), uscita=str(CAL[i].date()), motivo=motivo, quote=p["quote"], venduto=round(p["venduto"], 2),
                            rendimento_titolo=round(p["c_a"] / p["vendita"] - 1, 5)))
        aperte = restano
        for c in sorted(entrate.get(i, []), key=lambda c: -c.forza):
            s = S.get(c.col)
            if s is None or not s["c_a"][i] == s["c_a"][i]:
                n["senza_barra"] += 1
                continue
            if any(p["cik"] == c.cik for p in aperte):
                n["gia_aperto"] += 1
                continue
            if len(aperte) >= POSTI:
                n["senza_posto"] += 1
                continue
            if attivo201(s, i):
                n["regola_201"] += 1
                continue
            cr = s["c_r"][i]
            quote = int(PESO * prima // cr)
            if quote < 1:
                n["meno_di_una_quota"] += 1
                continue
            v = quote * cr
            if sum(p["v"] for p in aperte) + iwm + 2 * v > 2 * conto:
                n["oltre_200"] += 1
                continue
            if i == N - 1 or i >= s["ultimo"] and s["ultimo"] < N - 1:
                n["senza_barra"] += 1
                continue
            conto -= costi(v, quote, True)
            aperte.append(dict(col=c.col, cik=c.cik, s=s, i=i, q=v / s["c_a"][i], v=v, c_r=cr, c_a=s["c_a"][i], vendita=s["c_a"][i], quote=quote, venduto=v))
            iwm += v
            conto -= costi(v, v / IWM[i], False)
        if FINE_MESE[i] and i < N - 1:
            for p in aperte:
                if i == p["i"] or p["s"]["c_a"][i] != p["s"]["c_a"][i]:
                    continue
                nuove = int(PESO * conto // p["c_r"])
                delta = nuove - p["v"] / p["c_r"]
                if delta > 0 and attivo201(p["s"], i):
                    continue
                conto -= costi(abs(delta) * p["c_r"], abs(delta), delta > 0)
                p["v"] = nuove * p["c_r"]
                p["q"] = p["v"] / p["c_a"]
            delta = sum(p["v"] for p in aperte) - iwm
            if delta:
                conto -= costi(abs(delta), abs(delta) / IWM[i], delta < 0)
                iwm += delta
        margine = 0.3 * iwm
        for p in aperte:
            q = p["v"] / p["c_r"]
            margine += max(2.5 * q, p["v"]) if p["c_r"] < 5 else max(5 * q, 0.3 * p["v"])
        if margine > conto:
            n["forzate"] += 1
            for p in aperte:
                conto -= costi(p["v"], p["v"] / p["c_r"], False, SCARTO)
                ops.append(dict(col=p["col"], entrata=str(CAL[p["i"]].date()), uscita=str(CAL[i].date()), motivo="margine", quote=p["quote"], venduto=round(p["venduto"], 2),
                                rendimento_titolo=round(p["c_a"] / p["vendita"] - 1, 5)))
            if iwm:
                conto -= costi(iwm, iwm / IWM[i], True)
            aperte, iwm = [], 0.0
        tot = sum(p["v"] for p in aperte)
        venduto[i], lordo[i], pos[i] = tot / conto, (tot + iwm) / conto, len(aperte)
        R[i] = conto / prima - 1 if i else conto / 10000 - 1
    attivi = pos > 0
    extra = dict(spese={k: round(v, 2) for k, v in spese.items()}, interessi=round(interessi, 1), finale=round(conto, 1), venduto_medio=round(float(venduto[attivi].mean()), 3),
                 venduto_medio_tutti=round(float(venduto.mean()), 3), posizioni_medie=round(float(pos.mean()), 1), lordo_max=round(float(lordo.max()), 3),
                 giorni_oltre_200=int((lordo > 2.0001).sum()), **n)
    return pd.Series(R, index=CAL), ops, extra


def spy():
    d = pd.read_csv(X.D / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    r = d.pct_change().reindex(CAL)
    assert r.notna().all()
    return r


def anni_composti(x, c):
    return [int(a) for a in sorted(set(x.index.year)) if not (1 + x[x.index.year == a]).prod() > (1 + c[c.index.year == a]).prod()]


def misura(x, ops, extra, s):
    m, ms = E.misure(x), E.misure(s)
    return dict(operazioni=len(ops), annuo=round(m["annuo_composto"] * 100, 3), discesa=round(m["discesa_max"] * 100, 2), sharpe=round(m["sharpe"], 3), spy_annuo=round(ms["annuo_composto"] * 100, 2),
                spy_discesa=round(ms["discesa_max"] * 100, 2), spy_sharpe=round(ms["sharpe"], 3), criterio=bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"]), **extra)


def registra(riga):
    f = QUI / "varianti.csv"
    campi = ["ora", "versione", "stato", "tenuta", "annuo", "discesa", "sharpe", "operazioni", "esito"]
    pd.DataFrame([riga]).reindex(columns=campi).to_csv(f, mode="a", header=not f.exists(), index=False)


def adesso():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def rimescola(S, casi, s, vero, giri=100, seme=331):
    """Per ogni segnale un titolo a caso fra quelli che quel giorno stanno nell'universo (prezzo, scambi, società, non fondo)."""
    L = pd.read_parquet(X.D / "legame_tutte.parquet")
    nm = X.nomi()
    cols = [c for c in S if not (X.FONDO.search(str(nm.get(c.split("~")[0], ""))) and S[c]["fine"] >= pd.Timestamp("2024-12-20") and "Office Properties" not in nm.get(c.split("~")[0], ""))]
    L = L[L.col.isin(set(cols))]
    pozzi = {}
    for i in sorted(casi.i.unique()):
        vig = CAL[i - 1]
        y = L[(L.da <= vig) & (L.a >= vig)].drop_duplicates("col")
        pozzi[i] = [(c, int(k)) for c, k in zip(y.col, y.cik) if 5 <= S[c]["c_r"][i - 1] <= 250 and S[c]["med"][i - 1] >= 5e6]
    rng = np.random.default_rng(seme)
    righe = []
    for g in range(giri):
        scelte = [pozzi[i][rng.integers(len(pozzi[i]))] for i in casi.i]
        finti = pd.DataFrame(dict(i=casi.i.to_numpy(), col=[a for a, _ in scelte], cik=[b for _, b in scelte], forza=casi.forza.to_numpy()))
        x, o, e = simula(S, finti, **VERSIONI["V1"])
        m = misura(x, o, e, s)
        righe.append(dict(giro=g, operazioni=len(o), annuo=m["annuo"], discesa=m["discesa"], sharpe=m["sharpe"], criterio=m["criterio"]))
    r = pd.DataFrame(righe)
    r.to_csv(QUI / "rimescolato.csv", index=False)
    taglie = [len(p) for p in pozzi.values()]
    return dict(giri=giri, passa_il_criterio=int(r.criterio.sum()), annuo_mediano=round(float(r.annuo.median()), 3), annuo_max=round(float(r.annuo.max()), 3),
                fanno_almeno_come_la_V1=int((r.annuo >= vero).sum()), universo_minimo=min(taglie), universo_mediano=int(np.median(taglie)))


def main():
    S = prepara()
    C = pd.read_parquet(X.P / "segnali.parquet")
    s = spy()
    cassa = pd.Series(CASSA, index=CAL)
    serie, ops, extra = {}, {}, {}
    for v, k in VERSIONI.items():
        registra(dict(ora=adesso(), versione=v, stato="avviata", **k))
        serie[v], ops[v], extra[v] = simula(S, C[C.versione == v], **k)
        controlla_serie(serie[v])
    sh = [E.sharpe(serie[v] - cassa) for v in VERSIONI]
    shd = [E.sharpe(serie[v] - s) for v in VERSIONI]
    out = {}
    for v in VERSIONI:
        x = serie[v]
        a = E.esame(x, confronto=s, contanti=cassa, sharpe_versioni=sh, n_versioni=3)
        b = E.esame(x - s, sharpe_versioni=shd, n_versioni=3)
        g = giudizio(a)
        iv, m = a["in_vigore"], a["misure"]
        ne = min(iv["giorni_efficaci"], len(x))
        r = misura(x, ops[v], extra[v], s)
        anni = range(2016, 2025)
        r.update(anni_in_perdita=g["anni_in_perdita"], anni_composti=anni_composti(x, cassa), t=round(iv["t_robusto"], 2), t_giorni_veri=round(m["sharpe"] * (ne / 252) ** .5, 2),
                 giorni=len(x), giorni_efficaci=iv["giorni_efficaci"], prob_sconto=round(a["esame"]["sconto"]["probabilita"], 3),
                 prob_senza_sconto_giorni_veri=round(E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"]), 3),
                 prob_sharpe_sopra_spy=round(a["confronto_spy"]["probabilita_di_battere_lo_spy"], 3), prob_differenza=round(b["esame"]["sconto"]["probabilita"], 3), scritta=g["scritta"],
                 per_anno={k: round(((1 + x[x.index.year == k]).prod() - 1) * 100, 2) for k in anni},
                 oltre_contanti={k: round(((1 + x[x.index.year == k]).prod() - (1 + cassa[cassa.index.year == k]).prod()) * 100, 2) for k in anni},
                 spy_per_anno={k: round(((1 + s[s.index.year == k]).prod() - 1) * 100, 2) for k in anni})
        out[v] = r
        registra(dict(ora=adesso(), versione=v, stato="finita", **VERSIONI[v], annuo=r["annuo"], discesa=r["discesa"], sharpe=r["sharpe"], operazioni=r["operazioni"], esito=g["scritta"]))
    pd.DataFrame(serie).to_csv(QUI / "serie.csv")
    pd.concat([pd.DataFrame(o).assign(versione=v) for v, o in ops.items()]).to_csv(QUI / "operazioni.csv", index=False)
    facili = set(pd.read_csv(X.D / "titoli_alpaca.csv", keep_default_na=False).query("facile_prestito == True").simbolo)
    info = {}
    for v in VERSIONI:
        c = C[C.versione == v]
        for nome, cc, kw in [("prestito 0", c, dict(prestito=0.0)), ("prestito 15%", c, dict(prestito=0.15)), ("solo facili oggi", c[c.col.str.split("~").str[0].isin(facili)], {})]:
            x, o, e = simula(S, cc, **VERSIONI[v], **kw)
            info[f"{v} {nome}"] = misura(x, o, e, s)
    out["informazione"] = info
    out["rimescolato"] = rimescola(S, C[C.versione == "V1"].reset_index(drop=True), s, out["V1"]["annuo"])
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    for v in VERSIONI:
        print(v, {k: out[v][k] for k in ("operazioni", "annuo", "discesa", "sharpe", "spy_annuo", "spy_discesa", "t", "prob_sconto", "prob_sharpe_sopra_spy", "prob_differenza", "anni_in_perdita")})
    for k, r in info.items():
        print(k, r["operazioni"], r["annuo"], r["discesa"], r["criterio"])
    print(out["rimescolato"])


if __name__ == "__main__":
    main()
