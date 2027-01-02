"""Prova 354: conto giorno per giorno delle versioni A, B, C, spese, esame, segnale rimescolato. Seme fisso 354.
Uso: python3 prova.py [versioni|rimescolato]"""
import csv, datetime, json, math, sys, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import debutti as D
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as CO

QUI = Path(__file__).resolve().parent
CASI = D.CASA / "casi"; FINE = D.FINE
SEME, GIRI = 354, 1000
QUOTA, POSTI, TETTO = 0.18, 5, 2.0
AZIONE, SEC_T, FINRA, FINRA_MAX, PRESTITO, DEBITO = 0.0043, 20.60e-6, 0.000166, 8.30, 0.03, 0.0675
VERSIONI = {"A": dict(entrata=11, uscita=20), "B": dict(entrata=11, uscita=20), "C": dict(entrata=21, uscita=30)}


def tasse(q, prezzo):
    return SEC_T * q * prezzo + min(FINRA * q, FINRA_MAX)


def carica():
    S = pd.read_csv(D.RIC / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    spy = S.pct_change()["2016-01-04":"2024-12-31"]
    giorni = spy.index
    d = pd.read_csv(D.CASA / "debutti.csv", keep_default_na=False, na_values=[""])
    d = d[d.universo].reset_index(drop=True)
    B = {}
    for r in d.itertuples():
        x = pd.read_csv(CASI / (r.file.split("/")[-1] + ".csv"), parse_dates=["data"])
        x = x[x.data <= FINE].reset_index(drop=True)
        B[r.file] = x
    I = pd.read_csv(CASI / "IWM.csv", parse_dates=["data"]).set_index("data").reindex(giorni).ffill()
    return d, B, I, spy


def operazioni(d, B, entrata, uscita):
    """Una operazione possibile per debutto (senza guardare il segnale): date, prezzi, regola SEC 201."""
    T, salti = {}, []
    for r in d.itertuples():
        x = B[r.file]
        if len(x) < entrata:
            salti.append((r.file, "meno sedute dell'entrata")); continue
        ultima_data = x.data.iloc[-1]
        if len(x) < uscita and ultima_data >= FINE - pd.Timedelta(7, "D"):
            salti.append((r.file, "uscita oltre il 31/12/2024")); continue
        x = x.iloc[:min(uscita, len(x))]
        s = entrata - 1                                     # indice (da 0) della seduta d'entrata
        calo = any(x.l.iloc[i] <= 0.9 * x.c.iloc[i - 1] for i in (s - 2, s - 1))
        calo_chiusure = any(x.c.iloc[i] <= 0.9 * x.c.iloc[i - 1] for i in (s - 2, s - 1))
        g = x.data.iloc[s:].tolist()
        T[r.file] = dict(file=r.file, simbolo=r.simbolo, nome=r.nome, liq=r.dollari, giorni=g, entra=g[0], esce=g[-1], anno=g[0].year,
                         prima=float(x.c.iloc[s - 1]), c=x.c.iloc[s:].to_numpy(float), a=x.c_a.iloc[s - 1:].to_numpy(float),
                         o=float(x.o.iloc[s]), aperture=x.o.iloc[s:].to_numpy(float), ap=float(x.ap.iloc[s]), ch=float(x.ch.iloc[-1]), calo=calo, calo_chiusure=calo_chiusure,
                         corta=len(x) < uscita)
    return T, salti


def conto(ops, I, spy, contanti, prestito=PRESTITO, mercato=False, dettaglio=False):
    """ops = operazioni col segnale. Restituisce la serie giornaliera del conto e i conteggi."""
    giorni = spy.index
    per_giorno = {}
    for t in ops:
        if not t["calo"]:
            per_giorno.setdefault(t["entra"], []).append(t)
    Ic, Ia, Iap, Ich, Io = (I[k].to_numpy(float) for k in ("c", "c_a", "ap", "ch", "o"))
    tassi = contanti.to_numpy(float)
    eq, aperte, serie, fatte = 10_000.0, [], np.zeros(len(giorni)), []
    st = dict(spese=0.0, prestito=0.0, interessi=0.0, debito=0.0, riduzioni=0, chiusure_margine=0, senza_posto=0, zero_quote=0,
              ap_mancanti=0, ch_mancanti=0, massimo_lordo=0.0, venduto=0.0, giorni_aperti=0, quota_venduta=[], quota_iwm=[])
    riduci = False
    prima_g = giorni[0]
    for n, g in enumerate(giorni):
        inizio = eq
        corti = sum(p["q"] * p["px"] for p in aperte); lunghi = sum(p["qi"] * Ic[n - 1] for p in aperte)
        inter = tassi[n] * max(0.0, eq - lunghi); eq += inter; st["interessi"] += inter
        if aperte:
            nott = (g - prima_g).days
            f = corti * prestito * nott / 365.0; eq -= f; st["prestito"] += f
            deb = max(0.0, lunghi - inizio) * DEBITO * nott / 360.0; eq -= deb; st["debito"] += deb
        prima_g = g

        def paga(x):
            nonlocal eq
            eq -= x; st["spese"] += x
        if riduci and aperte:
            lordo = sum(p["q"] * p["px"] + p["qi"] * Ic[n - 1] for p in aperte)
            k = TETTO * inizio / lordo
            for p in aperte:
                via, vi = p["q"] - math.floor(p["q"] * k), p["qi"] - math.floor(p["qi"] * k)
                x = p["t"]
                apre = x["o_giorno"].get(g, p["px"])
                eq -= via * (apre - p["px"]); eq += vi * (Iap[n] - Ic[n - 1])
                paga(AZIONE * (via + vi) + tasse(vi, Iap[n]))
                p["q"] -= via; p["qi"] -= vi
            st["riduzioni"] += 1
        riduci = False
        nuove = []
        for t in sorted(per_giorno.get(g, []), key=lambda t: -t["liq"]):
            if len(aperte) + len(nuove) >= POSTI:
                st["senza_posto"] += 1; continue
            q = math.floor(QUOTA * inizio / t["prima"])
            if q < 1:
                st["zero_quote"] += 1; continue
            qi = round(q * t["prima"] / Ic[n - 1])
            if mercato:
                pv, pc = t["o"] * (1 - 0.0005), Io[n] * (1 + 0.0005)
            else:
                pv, pc = t["ap"], Iap[n]
                if not pv > 0:
                    pv = t["o"]; st["ap_mancanti"] += 1
                if not pc > 0:
                    pc = Io[n]
            paga(AZIONE * (q + qi) + tasse(q, pv))
            st["quota_venduta"].append(q * pv / (QUOTA * inizio)); st["quota_iwm"].append(qi * pc / max(q * pv, 1e-9))
            nuove.append(dict(t=t, q=q, qi=qi, px=t["prima"], k=0, pv=pv, pc=pc, pnl=0.0, inizio=inizio, nuova=True))
        aperte += nuove
        resta = []
        for p in aperte:
            t = p["t"]; j = t["i"].get(g)
            # gamba venduta
            if p["nuova"]:
                c = t["c"][0]; dv = -p["q"] * (c - p["pv"]); p["ak"] = t["a"][1]
                di = p["qi"] * (Ic[n] - p["pc"])
            else:
                if j is None:
                    c, dv = p["px"], 0.0
                else:
                    c = t["c"][j]; tot = p["px"] * t["a"][j + 1] / p["ak"]
                    dv = -p["q"] * (tot - p["px"]); p["q"] = p["q"] * tot / c; p["ak"] = t["a"][j + 1]
                ti = Ic[n - 1] * Ia[n] / Ia[n - 1]
                di = p["qi"] * (ti - Ic[n - 1]); p["qi"] = p["qi"] * ti / Ic[n]
            eq += dv + di; p["px"] = c; p["nuova"] = False
            if g >= t["esce"]:
                ch = t["ch"]
                if not ch > 0:
                    ch = c; st["ch_mancanti"] += 1
                ci = Ich[n] if Ich[n] > 0 else Ic[n]
                uscita = -p["q"] * (ch - c) + p["qi"] * (ci - Ic[n])
                eq += uscita
                paga(AZIONE * (p["q"] + p["qi"]) + tasse(p["qi"], ci))
                fatte.append(dict(file=t["file"], simbolo=t["simbolo"], entra=str(t["entra"].date()), esce=str(g.date()), venduto_a=p["pv"],
                                  ricomprato_a=ch, pnl=p["pnl"] + dv + di + uscita, quota=(p["pnl"] + dv + di + uscita) / p["inizio"]))
            else:
                p["pnl"] += dv + di; resta.append(p)
        aperte = resta
        if aperte:
            corti = sum(p["q"] * p["px"] for p in aperte); lunghi = sum(p["qi"] * Ic[n] for p in aperte)
            lordo = (corti + lunghi) / eq
            st["massimo_lordo"] = max(st["massimo_lordo"], lordo); riduci = lordo > TETTO
            st["venduto"] += corti / eq; st["giorni_aperti"] += 1
            serve = sum(max(2.5 * p["q"], p["q"] * p["px"]) if p["px"] < 5 else max(5 * p["q"], 0.3 * p["q"] * p["px"]) for p in aperte) + 0.30 * lunghi
            if eq < serve:
                st["chiusure_margine"] += 1
                for p in aperte:
                    paga(AZIONE * (p["q"] + p["qi"]) + tasse(p["qi"], Ic[n]))
                aperte = []
        serie[n] = eq / inizio - 1
    st["finale"] = eq
    return pd.Series(serie, index=giorni), fatte, st


def prepara(T):
    for t in T.values():
        t["i"] = {g: k for k, g in enumerate(t["giorni"])}
        t["o_giorno"] = dict(zip(t["giorni"], t["aperture"]))
    return T


def composto(x):
    v = np.cumprod(1 + x.to_numpy(float))
    return float(v[-1] ** (252 / len(v)) - 1), float((v / np.maximum.accumulate(np.maximum(v, 1.0)) - 1).min())


def mesi_in_guadagno(x):
    g = x.groupby(x.index.to_period("M"))
    m = [(1 + s).prod() - 1 for _, s in g if len(s) >= 10]
    return 100 * float(np.mean([v > 0 for v in m]))


def anni_oltre(x, c):
    return {int(a): float((1 + s).prod() - (1 + c[s.index]).prod()) for a, s in x.groupby(x.index.year)}


def segnali(d):
    return {"A": set(d.file[d.segnale]), "B": set(d.file[d.universo & (d.decima / d.coll).between(0.90, 1.0)]),
            "C": set(d.file[d.universo & (d.ventesima <= d.coll)])}


def registra(riga):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    campi = ["ora", "versione", "tipo", "operazioni", "annuo", "discesa", "sharpe_oltre_contanti", "spy_annuo", "spy_discesa", "nota"]
    with open(f, "a", newline="") as h:
        w = csv.DictWriter(h, campi)
        if nuovo:
            w.writeheader()
        w.writerow(dict(riga, ora=datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")))


def versioni():
    d, B, I, spy = carica()
    c = contanti_giornalieri(spy.index)
    S = segnali(d)
    facili = pd.read_csv(D.RIC / "dati" / "titoli_alpaca.csv", keep_default_na=False)
    facili = set(facili.simbolo[facili.facile_prestito.astype(str) == "True"])
    ssp, dsp = composto(spy)
    out = {"spy": dict(annuo=ssp, discesa=dsp, mesi=mesi_in_guadagno(spy), sharpe=E.sharpe(spy), sharpe_oltre=E.sharpe(spy - c),
                       anni=anni_oltre(spy, c))}
    serie = {}
    for v, par in VERSIONI.items():
        T, salti = operazioni(d, B, par["entrata"], par["uscita"]); prepara(T)
        ops = [t for f, t in T.items() if f in S[v]]
        varianti = [("criterio", {}, ops), ("prestito zero", dict(prestito=0.0), ops), ("prestito 15%", dict(prestito=0.15), ops),
                    ("senza i difficili di oggi", {}, [t for t in ops if t["simbolo"] in facili]), ("entrata a mercato 0,05%", dict(mercato=True), ops)]
        for nome, kw, lista in varianti:
            x, fatte, st = conto(lista, I, spy, c, **kw)
            a, dd = composto(x)
            anni = anni_oltre(x, c)
            r = dict(candidati=len(S[v]), possibili=len(lista), saltate_201=sum(t["calo"] for t in lista),
                     saltate_201_solo_chiusure=sum(t["calo_chiusure"] for t in lista), uscite_anticipate=sum(t["corta"] for t in lista),
                     operazioni=len(fatte), annuo=a, discesa=dd, sharpe=E.sharpe(x), sharpe_oltre=E.sharpe(x - c), mesi=mesi_in_guadagno(x),
                     anni=anni, anni_perdita=[k for k, z in anni.items() if z < 0], rendimento_anni={int(k): float((1 + s).prod() - 1) for k, s in x.groupby(x.index.year)},
                     batte_spy=bool(a > ssp and dd >= dsp), vinte=float(np.mean([f["pnl"] > 0 for f in fatte])) if fatte else 0.0,
                     media_operazione=float(np.mean([f["quota"] for f in fatte])) if fatte else 0.0,
                     venduta_su_quota=float(np.mean(st["quota_venduta"])) if st["quota_venduta"] else 0.0,
                     iwm_su_venduto=float(np.mean(st["quota_iwm"])) if st["quota_iwm"] else 0.0,
                     venduto_medio_giorni_aperti=st["venduto"] / max(1, st["giorni_aperti"]),
                     **{k: st[k] for k in ("spese", "prestito", "interessi", "debito", "riduzioni", "chiusure_margine", "senza_posto",
                                           "zero_quote", "ap_mancanti", "ch_mancanti", "massimo_lordo", "giorni_aperti", "finale")})
            out[f"{v} | {nome}"] = r
            if nome == "criterio":
                serie[v] = x
                pd.DataFrame(fatte).to_csv(D.CASA / f"operazioni_{v}.csv", index=False)
            registra(dict(versione=v, tipo="versione" if nome == "criterio" else "solo informazione", operazioni=len(fatte), annuo=round(a, 5),
                          discesa=round(dd, 5), sharpe_oltre_contanti=round(r["sharpe_oltre"], 4), spy_annuo=round(ssp, 5),
                          spy_discesa=round(dsp, 5), nota=nome))
    pd.DataFrame(serie).assign(spy=spy, contanti=c).to_csv(D.CASA / "serie_giornaliere.csv")
    # esame, con lo sconto per le tre versioni della prova
    sv = [E.sharpe(serie[v] - c) for v in VERSIONI]
    diff = [E.sharpe(serie[v] - spy) for v in VERSIONI]
    for v in VERSIONI:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = E.esame(serie[v], confronto=spy, contanti=c, sharpe_versioni=sv, n_versioni=3)
        iv, m = res["in_vigore"], res["misure"]
        n = min(iv["giorni_efficaci"], len(serie[v]))
        xd = serie[v] - spy; md = E.misure(xd)
        rd = E.rapporto_robusto(xd, E.RITARDI); nd = min(len(xd), max(3, int(round(len(xd) * rd))))
        pdiff = CO.sharpe_corretto(md["sharpe"], nd, md["asimmetria"], md["curtosi"], diff, 3)
        out[f"{v} | esame"] = dict(
            t_robusto=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(serie[v]), t_con_giorni_veri=m["sharpe"] * math.sqrt(n / 252),
            probabilita_con_sconto=res["esame"]["sconto"]["probabilita"], probabilita_senza_sconto=iv["probabilita"],
            p_sharpe_sopra_spy=res["confronto_spy"]["probabilita_di_battere_lo_spy"],
            p_sharpe_sopra_spy_giorni_veri=E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=res["confronto_spy"]["misure"]["sharpe"]),
            p_differenza_con_sconto=pdiff, anni_somma_in_perdita=res["esame"]["anni_non_positivi"], giudizio=giudizio(res)["scritta"],
            anni_composto_in_perdita=out[f"{v} | criterio"]["anni_perdita"])
    # gamba venduta contro IWM, per operazione, lorda (informazione)
    T, _ = operazioni(d, B, 11, 20)
    righe = []
    for r in d[d.file.isin(T)].itertuples():
        t = T[r.file]
        ap = t["ap"] if t["ap"] > 0 else t["o"]; ch = t["ch"] if t["ch"] > 0 else t["c"][-1]
        # dividendi e frazionamenti: rapporto fra rendimento corretto e grezzo delle chiusure
        k = (t["a"][-1] / t["a"][1]) / (t["c"][-1] / t["c"][0])
        tit = ch / ap * k - 1
        e, u = t["entra"], t["esce"]
        ki = (I.c_a[u] / I.c_a[e]) / (I.c[u] / I.c[e])
        iwm = (I.ch[u] if I.ch[u] > 0 else I.c[u]) / (I.ap[e] if I.ap[e] > 0 else I.o[e]) * ki - 1
        gruppo = "sopra" if r.decima > r.coll else ("fra 0,97 e 1" if r.decima / r.coll > 0.97 else "sotto 0,97")
        righe.append(dict(file=r.file, anno=t["anno"], gruppo=gruppo, titolo=tit, iwm=iwm, guadagno=iwm - tit))
    q = pd.DataFrame(righe); q.to_csv(D.CASA / "per_gruppo.csv", index=False)
    q["tutti_sotto"] = q.gruppo != "sopra"
    for nome, x in [("sopra", q[~q.tutti_sotto]), ("non sopra", q[q.tutti_sotto]), ("fra 0,97 e 1", q[q.gruppo == "fra 0,97 e 1"]), ("sotto 0,97", q[q.gruppo == "sotto 0,97"])]:
        out[f"gruppo {nome}"] = dict(n=len(x), titolo_medio=float(x.titolo.mean()), iwm_medio=float(x.iwm.mean()), guadagno_medio=float(x.guadagno.mean()),
                                     guadagno_mediano=float(x.guadagno.median()), t=float(x.guadagno.mean() / x.guadagno.std() * math.sqrt(len(x))))
    (D.CASA / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    for v in VERSIONI:
        r = out[f"{v} | criterio"]
        print(v, "op", r["operazioni"], "annuo %.4f disc %.4f sh %.2f mesi %.0f" % (r["annuo"], r["discesa"], r["sharpe_oltre"], r["mesi"]), "perdita", r["anni_perdita"])
    print("SPY annuo %.4f disc %.4f sh %.2f mesi %.0f" % (ssp, dsp, out["spy"]["sharpe_oltre"], out["spy"]["mesi"]))


_G = None


def _giro(seme):
    d, T, I, spy, c, n_anno, ssp, dsp = _G
    rng = np.random.default_rng([SEME, seme])
    ops = []
    for anno, n in n_anno.items():
        pool = sorted(f for f, t in T.items() if t["anno"] == anno)
        ops += [T[f] for f in rng.choice(pool, size=n, replace=False)]
    x, fatte, _ = conto(ops, I, spy, c)
    a, dd = composto(x)
    return a, dd, int(a > ssp and dd >= dsp), len(fatte)


def rimescolato():
    global _G
    d, B, I, spy = carica()
    c = contanti_giornalieri(spy.index)
    T, _ = operazioni(d, B, 11, 20); prepara(T)
    n_anno = pd.Series([T[f]["anno"] for f in segnali(d)["A"] if f in T]).value_counts().sort_index().to_dict()
    ssp, dsp = composto(spy)
    _G = (d, T, I, spy, c, n_anno, ssp, dsp)
    with Pool(2) as p:
        R = p.map(_giro, range(GIRI), chunksize=10)
    r = pd.DataFrame(R, columns=["annuo", "discesa", "passa", "operazioni"])
    r.to_csv(D.CASA / "rimescolato.csv", index=False)
    vero = json.loads((D.CASA / "risultati.json").read_text())["A | criterio"]["annuo"]
    print("giri", len(r), "passano", int(r.passa.sum()), "annuo medio %.4f" % r.annuo.mean(), "5-95 %.4f %.4f" % tuple(r.annuo.quantile([.05, .95])),
          "A vera sopra il %.1f%% dei giri" % (100 * (r.annuo < vero).mean()), "per anno", n_anno)


if __name__ == "__main__":
    {"versioni": versioni, "rimescolato": rimescolato}[sys.argv[1]]()
