"""Prova 304: il conto da 10.000 $, l'esame e il segnale rimescolato. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_304.conto  ->  risultati.json, giorni.csv, posizioni.csv, rimescolato.csv, varianti.csv (in sola aggiunta)"""
import datetime as dt
import hashlib
import json
import math
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, per_anno, sharpe
from stock.ricerca.prova_304.dati import DATI, FINE, P, QUI, barre, calendario, giri

CONTO, N, SEME = 10_000.0, 25, 304
PRESTITO, DEBITO = 0.03, 0.0675
VERSIONI = {"V1": dict(lungo=1.0, corto="IWM", lato_corto=1.0), "V2": dict(lungo=1.0, corto="bassi", lato_corto=1.0),
            "V3": dict(lungo=1.5, corto="IWM", lato_corto=1.5)}


def carica():
    T, nome = barre()
    K = T["c_a"].index
    U = pd.read_parquet(P / "universo.parquet")
    aste = pd.read_parquet(P / "aste.parquet").set_index(["simbolo", "g"]).asta
    etf = {}
    for s, f, adj in (("IWM", "yahoo_IWM.csv", "AdjClose"), ("SPY", "SPY.csv", "Adj Close")):
        d = pd.read_csv(DATI / f, parse_dates=["Date"]).set_index("Date").reindex(K)
        assert d.Close.notna().all(), s
        etf[s] = (d[adj], d["Close"])
    cols = sorted(set(U.col))
    C = T["c_a"][cols].ffill()                       # dopo l'ultima barra il prezzo resta fermo: chiuso all'ultimo prezzo, contanti
    R = T["c_r"][cols].ffill()
    C["IWM"], R["IWM"] = etf["IWM"]
    nome = nome.reindex(cols)
    # prezzo d'asta di ogni giro: corretto (per il rendimento) e grezzo (per quote e spese)
    G = giri(K) + [FINE]
    adj, raw, sost = C.copy(), R.copy(), 0
    for g in G:
        for c in cols:
            a, r = aste.get((nome[c], g)), R.at[g, c]
            if a is None or not r > 0:
                continue
            if abs(a / r - 1) <= 0.05:
                adj.at[g, c], raw.at[g, c] = C.at[g, c] * a / r, a
            else:
                sost += 1
    return U, C, R, adj, raw, etf["SPY"][0], G, sost


def spese(valore, prezzo, vendita):
    """Commissione 0; alle aste 0,0043 $ per azione per lato; sulle vendite tassa SEC e FINRA."""
    q = valore / prezzo
    s = 0.0043 * q
    if vendita:
        s += valore * 20.60 / 1e6 + min(0.000166 * q, 8.30)
    return s


def pesi(x, v):
    """Quote (in unità del conto) di un giro: x = righe dell'universo di quel giorno, già con il segnale da usare."""
    x = x.sort_values(["segnale", "col"], ascending=[False, True])
    alti = x.col.iloc[:N].tolist()
    w = {c: v["lungo"] / N for c in alti}
    if v["corto"] == "bassi":
        for c in x.col.iloc[-N:]:
            w[c] = w.get(c, 0.0) - v["lato_corto"] / N
        w = {c: p for c, p in w.items() if abs(p) > 1e-12}
    return w


def simula(universi, v, dati, prestito=PRESTITO, frazioni=False, compensa=False, da=None):
    U, C, R, adj, raw, spy, G, _ = dati
    K = C.index
    col = {c: i for i, c in enumerate(C.columns)}
    Cm, Rm, Am, Wm = C.to_numpy(float), R.to_numpy(float), adj.to_numpy(float), raw.to_numpy(float)
    giri_pos = [K.get_loc(g) for g in G]
    inizio, fine = giri_pos[0], len(K) - 1
    cassa, q = CONTO, {}                              # q: colonna -> unità corrette (negative se vendute)
    E = np.full(len(K), np.nan)
    conta = dict(ordini=0, spese=0.0, prestito=0.0, interessi=0.0, contanti=0.0, corti_non_apribili=0, corti_voluti=0, chiusure_forzate=0, lungo_medio=[], corto_medio=[], posizioni=[])
    cash_rate = contanti_giornalieri(K).to_numpy()

    def chiudi(t, asta):
        nonlocal cassa, q
        for j, u in q.items():
            prezzo = Am[t, j] if asta else Cm[t, j]
            grezzo = Wm[t, j] if asta else Rm[t, j]
            val = u * prezzo
            s = spese(abs(val), grezzo, u > 0)
            cassa += val - s
            conta["spese"] += s
            conta["ordini"] += 1
        q = {}

    for t in range(inizio, fine + 1):
        if t > inizio and q or t > inizio:
            giorni = (K[t] - K[t - 1]).days
            lunghi = sum(u * Cm[t - 1, j] for j, u in q.items() if u > 0)
            corti = -sum(u * Cm[t - 1, j] for j, u in q.items() if u < 0)
            prest = corti * prestito * giorni / 360
            prima = E[t - 1]
            debito = max(0.0, lunghi - prima - (corti if compensa else 0.0))
            inter = debito * DEBITO * giorni / 360
            libero = max(0.0, prima - lunghi)
            frutto = libero * cash_rate[t]
            cassa += frutto - prest - inter
            conta["prestito"] += prest
            conta["interessi"] += inter
            conta["contanti"] += frutto
        giro = t in giri_pos
        ultimo = t == fine
        if giro or ultimo:
            chiudi(t, giro or ultimo)
            if giro and not ultimo:
                eq = cassa
                x = universi.get(K[t])
                w = pesi(x, v)
                nl = nc = 0.0
                for c, p in sorted(w.items()):
                    j = col[c]
                    if p > 0:
                        val = p * eq
                    else:
                        conta["corti_voluti"] += 1
                        val = -p * eq
                        if not frazioni:
                            val = math.floor(val / Wm[t, j]) * Wm[t, j]
                        if val <= 0:
                            conta["corti_non_apribili"] += 1
                            continue
                        val = -val
                    u = val / Am[t, j]
                    s = spese(abs(val), Wm[t, j], u < 0)
                    q[j] = u
                    cassa -= val + s
                    conta["spese"] += s
                    conta["ordini"] += 1
                    nl += max(val, 0.0) / eq
                    nc += max(-val, 0.0) / eq
                    conta["posizioni"].append((K[t].date(), c, round(val, 2)))
                if v["corto"] == "IWM":               # la copertura sulle posizioni che si aprono davvero
                    j = col["IWM"]
                    val = nl * eq * v["lato_corto"] / v["lungo"]
                    if not frazioni:
                        val = math.floor(val / Wm[t, j]) * Wm[t, j]
                    u = -val / Am[t, j]
                    s = spese(val, Wm[t, j], True)
                    q[j] = u
                    cassa += val - s
                    conta["spese"] += s
                    conta["ordini"] += 1
                    nc += val / eq
                conta["lungo_medio"].append(nl)
                conta["corto_medio"].append(nc)
        E[t] = cassa + sum(u * (Am[t, j] if giro else Cm[t, j]) for j, u in q.items())
        if q and not giro:                             # margine di mantenimento, alla chiusura
            serve = 0.0
            for j, u in q.items():
                val, prezzo = abs(u * Cm[t, j]), Rm[t, j]
                if u > 0:
                    serve += 0.25 * val
                else:
                    az = val / prezzo
                    serve += max(2.5 * az, val) if prezzo < 5 else max(5 * az, 0.30 * val)
            if E[t] < serve:
                conta["chiusure_forzate"] += 1
                chiudi(t, False)
                E[t] = cassa
        assert E[t] > 0, (K[t], "conto sotto zero")
    s = pd.Series(E[inizio:], index=K[inizio:])
    r = s / s.shift(1) - 1
    r.iloc[0] = s.iloc[0] / CONTO - 1
    conta["lungo_medio"] = float(np.mean(conta["lungo_medio"]))
    conta["corto_medio"] = float(np.mean(conta["corto_medio"]))
    return r, conta


def cifre(r):
    eq = (1 + r).cumprod()
    pieno = pd.concat([pd.Series([1.0]), eq])
    anni = (r.index[-1] - r.index[0]).days / 365.25
    return dict(annuo=float(eq.iloc[-1] ** (1 / anni) - 1), discesa=float((pieno / pieno.cummax() - 1).min()), finale=float(eq.iloc[-1] * CONTO),
                sharpe=sharpe(r))


def criterio1(a, b):
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def registra(nome, quando, seme, esito, numeri):
    f = QUI / "varianti.csv"
    riga = dict(ora=quando, versione=nome, seme=seme, **numeri, esito=esito)
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    warnings.filterwarnings("ignore", message="esame senza lo sconto")
    quando = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    dati = carica()
    U, C, spy_adj, G, sost = dati[0], dati[1], dati[5], dati[6], dati[7]
    universi = {g: x for g, x in U.groupby("g")}
    K = C.index[C.index >= G[0]]
    spy = spy_adj.reindex(K).pct_change().fillna(0.0)
    cash = contanti_giornalieri(K)
    base = cifre(spy)
    serie, conti = {}, {}
    for nome, v in VERSIONI.items():
        try:
            serie[nome], conti[nome] = simula(universi, v, dati)
        except Exception as e:
            registra(nome, quando, SEME, "errore " + repr(e)[:200], {})
            raise
    sh = [sharpe(serie[n] - cash) for n in VERSIONI]
    sh_d = [sharpe(serie[n] - spy) for n in VERSIONI]
    R = dict(periodo=[str(K[0].date()), str(K[-1].date())], sedute=len(K), aste_sostituite_dalla_barra=sost, spy=base, versioni={})
    R["spy"]["anni"] = per_anno(spy)[1]
    for nome, v in VERSIONI.items():
        r = serie[nome]
        a = cifre(r)
        e = esame(r, confronto=spy, contanti=cash, sharpe_versioni=sh, n_versioni=3)
        d = esame(r - spy, sharpe_versioni=sh_d, n_versioni=3)
        giud = giudizio(e)
        # accanto: giorni efficaci mai sopra i veri, anni col guadagno composto oltre gli interessi
        from stock.ricerca.prova_018 import conto as C18
        iv = e["in_vigore"]
        n_eff = min(iv["giorni_efficaci"], len(r))
        m = e["misure"]
        t_c = m["sharpe"] * math.sqrt(n_eff / 252)
        dentro = [x for x in sh if abs(x * math.sqrt(len(r) / 252)) <= 3]
        p_c = C18.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sh, 3)
        from stock.ricerca.prova_001.esame import prob_non_fortuna
        pb_c = prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"])
        anni_tot = (1 + r).groupby(r.index.year).prod() - 1
        anni_cash = (1 + cash).groupby(cash.index.year).prod() - 1
        composto = (anni_tot - anni_cash)
        c = dict(conti[nome])
        pos = c.pop("posizioni")
        if nome == "V1":
            pd.DataFrame(pos, columns=["giro", "serie", "dollari"]).to_csv(QUI / "posizioni.csv", index=False)
        anni = {int(y): dict(conto=float(anni_tot[y]), oltre_interessi_composto=float(composto[y]), oltre_interessi_somma=float(e["per_anno"][y]), spy=float(R["spy"]["anni"][y])) for y in anni_tot.index}
        R["versioni"][nome] = dict(cifre=a, criterio1=criterio1(a, base), conti=c, anni=anni,
                                   prob_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza_sconto=d["esame"]["sconto"]["probabilita"],
                                   prob_sopra_spy_giorni_veri=pb_c, t_robusto=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], t_giorni_veri=t_c,
                                   prob_sconto=e["esame"]["sconto"]["probabilita"], prob_sconto_giorni_veri=p_c, sharpe_oltre_contanti=m["sharpe"],
                                   giudizio=giud["scritta"], anni_in_perdita=giud["anni_in_perdita"],
                                   anni_in_perdita_composto=[int(y) for y in composto.index[composto <= 0]])
        for extra, kw in (("prestito_zero", dict(prestito=0.0)), ("corti_a_frazioni", dict(frazioni=True)), ("debito_compensato", dict(compensa=True))):
            x, _ = simula(universi, v, dati, **kw)
            R["versioni"][nome][extra] = cifre(x)
        registra(nome, quando, SEME, giud["scritta"], dict(annuo=round(a["annuo"], 4), discesa=round(a["discesa"], 4), sharpe=round(a["sharpe"], 3),
                                                          operazioni=c["ordini"], spese=round(c["spese"], 2), criterio1=criterio1(a, base),
                                                          prob_sopra_spy=round(R["versioni"][nome]["prob_sopra_spy"], 3),
                                                          prob_diff=round(d["esame"]["sconto"]["probabilita"], 3), t=round(iv["t_robusto"], 2)))
    pd.DataFrame({**serie, "SPY": spy, "contanti": cash}).to_csv(QUI / "giorni.csv")
    # segnale rimescolato, solo V1
    rng = np.random.default_rng(SEME)
    righe = []
    for i in range(100):
        finti = {g: x.assign(segnale=rng.permutation(x.segnale.to_numpy())) for g, x in universi.items()}
        r, _ = simula(finti, VERSIONI["V1"], dati)
        a = cifre(r)
        righe.append(dict(giro=i, annuo=a["annuo"], discesa=a["discesa"], passa=criterio1(a, base)))
    S = pd.DataFrame(righe)
    S.to_csv(QUI / "rimescolato.csv", index=False)
    v1 = R["versioni"]["V1"]["cifre"]["annuo"]
    R["rimescolato"] = dict(passa_su_100=int(S.passa.sum()), annuo_mediano=float(S.annuo.median()), annuo_5=float(S.annuo.quantile(.05)), annuo_95=float(S.annuo.quantile(.95)),
                            sotto_v1=int((S.annuo < v1).sum()), batte_spy=int((S.annuo > base["annuo"]).sum()))
    R["legami_sha256"] = hashlib.sha256((QUI / "legami.csv").read_bytes()).hexdigest()
    (QUI / "risultati.json").write_text(json.dumps(R, indent=1, default=float))
    print("periodo", R["periodo"], "SPY annuo %.4f discesa %.4f sharpe %.2f" % (base["annuo"], base["discesa"], base["sharpe"]))
    for n, z in R["versioni"].items():
        a = z["cifre"]
        print(n, "annuo %.4f disc %.4f sh %.2f crit1 %s P %.3f Pdiff %.3f t %.2f Psc %.3f" % (a["annuo"], a["discesa"], a["sharpe"], z["criterio1"], z["prob_sopra_spy"], z["prob_differenza_sconto"], z["t_robusto"], z["prob_sconto"]))
        print("  ", z["giudizio"], "| composto", z["anni_in_perdita_composto"], "| n_eff", z["giorni_efficaci"], "t veri %.2f" % z["t_giorni_veri"])
    print("rimescolato", R["rimescolato"])


if __name__ == "__main__":
    main()
