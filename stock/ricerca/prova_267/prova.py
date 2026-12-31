"""Prova 267: le casse di risparmio dopo la trasformazione. Versioni A, B, C, segnale rimescolato, esame. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_267.prova"""
import hashlib, json, math, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import GIORNI, esame, prob_non_fortuna, sharpe
from stock.ricerca.prova_267.elenco import D
from stock.ricerca.prova_267.prezzi import asof_di, barre
from stock.ricerca.rettifiche import correggi

QUI = Path(__file__).parent
BASE, PESO, POSTI, DURATA, ATTESA_B, SEME, GIRI = 10_000.0, 0.05, 12, 756, 252, 267, 1000
SCARTO_CASSA, SCARTO_ETF = 0.005, 0.0002
CAMBI = {(1709017, "2020-01-16"): None}
RAPPORTI = {"FFBW": ("2020-01-16", 1.1730), "BCOW": ("2021-07-14", 1.3163)}
COMPRATE = {"RNDB", "FSBC", "HVBC", "PCSB"}
FINE_SERIE = pd.Timestamp("2024-12-01")

spy_csv = pd.read_csv(D.parent / "SPY.csv", parse_dates=["Date"]).set_index("Date").loc["2016-01-01":"2024-12-31"]
CAL = spy_csv.index
N = len(CAL)
GIORNI_SOLARI = np.append(np.diff(CAL.values).astype("timedelta64[D]").astype(float), 1.0)


class Titolo:
    def __init__(self, nome, o, c, grezzo):
        self.nome = nome
        c, o, grezzo = c.reindex(CAL), o.reindex(CAL), grezzo.reindex(CAL)
        self.barra = c.notna().to_numpy()
        self.o = o.to_numpy(float)
        self.c = c.ffill().to_numpy(float)
        self.fattore = (grezzo / c).ffill().bfill().to_numpy(float)
        idx = np.flatnonzero(self.barra)
        self.ultima = int(idx[-1]) if len(idx) else -1

    def prima_barra(self, i):
        j = np.flatnonzero(self.barra[i:])
        return i + int(j[0]) if len(j) else None


def titolo(nome, tutti, grezzi):
    """tutti: DataFrame con Open e Close rettificati; grezzi: serie delle chiusure grezze."""
    C, O = tutti[["Close"]].rename(columns={"Close": nome}), tutti[["Open"]].rename(columns={"Open": nome})
    C, O = correggi(C, O)
    return Titolo(nome, O[nome], C[nome], grezzi)


def spese(valore, azioni, vendita, scarto):
    s = scarto * valore + (0.0043 + 0.000003) * azioni
    if vendita:
        s += 20.60e-6 * valore + min(0.000166 * azioni, 8.30)
    return s


def uscita(t, e, voluta, comprata, taglio=True):
    """Indice di uscita, prezzo (rettificato) e motivo; None se la posizione resta aperta alla fine."""
    if t.ultima < voluta and CAL[t.ultima] < FINE_SERIE:
        k = t.ultima + 1
        p = t.c[t.ultima] * (1.0 if comprata or not taglio else 0.7)
        return k, p, "comprata" if comprata else ("sparita, -30%" if taglio else "sparita")
    if voluta < N:
        k = t.prima_barra(voluta)
        if k is not None:
            return k, t.o[k], "756 sedute"
    return None, None, "aperta"


def casse():
    e = pd.read_csv(QUI / "eventi.csv")
    e = e[e.quotata]
    R, senza = [], []
    for x in e.itertuples():
        if not isinstance(x.simbolo, str):
            senza.append((x.nome, "simbolo mancante (passo bloccato)"))
            continue
        a = asof_di(x.conclusione)
        r, t = barre(x.simbolo, "raw", a), barre(x.simbolo, "all", a)
        if len(t) == 0:
            senza.append((x.nome, "nessuna barra"))
            continue
        T = titolo(x.simbolo, t, r.Close)
        g = pd.Timestamp(x.conclusione)
        seconda = t.index.min() < g - pd.Timedelta(days=30)
        richieste = t.index[t.index > g] if seconda else t.index
        if len(richieste) == 0:
            senza.append((x.nome, "nessuna barra dopo la conclusione"))
            continue
        dopo = max(g, richieste.min())
        i = T.prima_barra(int(CAL.searchsorted(dopo, side="right")))
        if i is None:
            senza.append((x.nome, "nessuna seduta per entrare"))
            continue
        R.append(dict(cik=x.cik, nome=x.nome, simbolo=x.simbolo, conclusione=x.conclusione, seconda=seconda, T=T, e=i))
    return R, senza


def operazioni(R, versione):
    """Le posizioni prese davvero (12 posti), in ordine di entrata."""
    cand = []
    for x in R:
        T, e = x["T"], x["e"]
        i = e
        if versione == "B":
            if e + ATTESA_B >= N or T.ultima < e + ATTESA_B:
                continue
            i = T.prima_barra(e + ATTESA_B)
        k, p, motivo = uscita(T, i, e + DURATA, x["simbolo"] in COMPRATE)
        rapporti = {}
        if x["simbolo"] in RAPPORTI:
            g, q = RAPPORTI[x["simbolo"]]
            j = T.prima_barra(int(CAL.searchsorted(pd.Timestamp(g), side="right")))
            if j is not None and i < j and (k is None or j <= k):
                rapporti[j] = q
        cand.append(dict(x, e=i, x=k, px=p, motivo=motivo, rapporti=rapporti))
    cand.sort(key=lambda o: (o["e"], o["conclusione"], o["simbolo"]))
    prese, saltate = [], 0
    for o in cand:
        if sum(1 for q in prese if q["x"] is None or q["x"] > o["e"]) >= POSTI:
            saltate += 1
        else:
            prese.append(o)
    return prese, saltate


def simula(ops, spy, kre=None, prestito=0.03, compensa=False, registro=False):
    """spy, kre = (apertura rett., chiusura rett., fattore grezzo/rettificato). Rende la serie giornaliera e i conteggi."""
    entra, esce, cambia = {}, {}, {}
    for n, o in enumerate(ops):
        entra.setdefault(o["e"], []).append(n)
        if o["x"] is not None:
            esce.setdefault(o["x"], []).append(n)
        for j, q in o["rapporti"].items():
            cambia.setdefault(j, []).append((n, q))
    so, sc, sf = spy
    cassa, qspy, qkre = BASE, 0.0, 0.0
    pos, eq, sotto, righe, nk_max = {}, np.empty(N), 0, [], 0.0
    for i in range(N):
        evento = i == 0 or i in entra or i in esce
        for n, q in cambia.get(i, []):
            if n in pos:
                pos[n] *= q

        def prezzo(n):
            T = ops[n]["T"]
            return T.o[i] if T.barra[i] else T.c[i - 1]

        for n in esce.get(i, []):
            o, u = ops[n], pos.pop(n)
            v = u * o["px"]
            azioni = v / (o["px"] * o["T"].fattore[min(i, N - 1)])
            s = spese(v, azioni, True, SCARTO_CASSA)
            cassa += v - s
            if registro:
                o["ricavo"] = v - s
        if i in entra:
            tot = cassa + qspy * so[i] - (qkre * kre[0][i] if kre else 0.0) + sum(u * prezzo(n) for n, u in pos.items())
            for n in entra[i]:
                o = ops[n]
                v, p = PESO * tot, o["T"].o[i]
                s = spese(v, v / (p * o["T"].fattore[i]), False, SCARTO_CASSA)
                pos[n] = v / p
                cassa -= v + s
                if registro:
                    o["costo"] = v + s
        if evento:
            valore = sum(u * prezzo(n) for n, u in pos.items())
            if kre:
                ko, kc, kf = kre
                grezzo = ko[i] * kf[i]
                azioni = math.floor(valore / grezzo)
                nuovo = azioni * grezzo / ko[i]
                d = nuovo - qkre
                v = abs(d) * ko[i]
                if v > 0:
                    cassa += d * ko[i] - spese(v, v / grezzo, d > 0, SCARTO_ETF)
                qkre = nuovo
                nk_max = max(nk_max, azioni)
            tot = cassa + qspy * so[i] + valore - (qkre * kre[0][i] if kre else 0.0)
            voluto = tot if kre else max(0.0, tot - valore)
            d = voluto - qspy * so[i]
            v = abs(d)
            if v > 1e-9:
                s = spese(v, v / (so[i] * sf[i]), d < 0, SCARTO_ETF)
                if not kre:          # le spese escono dallo SPY: la cassa resta a zero
                    d -= s
                cassa -= d + s
                qspy += d / so[i]
        lunghi_casse = sum(u * ops[n]["T"].c[i] for n, u in pos.items())
        lunghi = qspy * sc[i] + lunghi_casse
        corto = qkre * kre[1][i] if kre else 0.0
        tot = cassa + lunghi - corto
        debito = max(0.0, -cassa) if compensa else max(0.0, lunghi - tot)
        if debito < 0.01:
            debito = 0.0
        richiesto = 0.30 * qspy * sc[i] + 0.25 * lunghi_casse
        if kre and qkre > 0:
            prezzo_k = kre[1][i] * kre[2][i]
            quote = corto / prezzo_k
            richiesto += max(5 * quote, 0.30 * corto) if prezzo_k >= 5 else max(2.5 * quote, corto)
        sotto += int(tot < richiesto)
        costo = (0.0675 * debito + prestito * corto) * GIORNI_SOLARI[i] / 360
        cassa -= costo
        eq[i] = tot - costo
        righe.append((lunghi_casse / eq[i], len(pos), debito))
    x = pd.Series(eq / np.concatenate([[BASE], eq[:-1]]) - 1, index=CAL)
    r = np.array(righe)
    return x, dict(giorni_sotto_margine=sotto, peso_casse_medio=float(r[:, 0].mean()), peso_casse_massimo=float(r[:, 0].max()), posizioni_medie=float(r[:, 1].mean()),
                   posizioni_massime=int(r[:, 1].max()), debito_medio=float(r[:, 2].mean()), finale=float(eq[-1]), kre_quote_massime=nk_max)


def totale(x): return float((1 + x).prod() - 1)


def discesa(x):
    v = (1 + x).cumprod()
    return float((v / v.cummax().clip(lower=1) - 1).min())


def anno_composto(x, c):
    return {int(a): float((1 + g).prod() - (1 + c[g.index]).prod()) for a, g in x.groupby(x.index.year)}


def main():
    warnings.filterwarnings("ignore")
    R, senza = casse()
    ag = spy_csv["Adj Close"] / spy_csv["Close"]
    spy = ((spy_csv.Open * ag).to_numpy(), spy_csv["Adj Close"].to_numpy(), (spy_csv.Close / spy_csv["Adj Close"]).to_numpy())
    ka, kr = barre("KRE", "all", "2024-12-31"), barre("KRE", "raw", "2024-12-31")
    assert ka.reindex(CAL).Close.notna().all(), "buchi in KRE"
    kre = (ka.reindex(CAL).Open.to_numpy(), ka.reindex(CAL).Close.to_numpy(), (kr.reindex(CAL).Close / ka.reindex(CAL).Close).to_numpy())
    bench = pd.Series(np.concatenate([[spy[1][0] / spy[0][0] - 1], spy[1][1:] / spy[1][:-1] - 1]), index=CAL)
    rkre = pd.Series(np.concatenate([[kre[1][0] / kre[0][0] - 1], kre[1][1:] / kre[1][:-1] - 1]), index=CAL)
    cont = contanti_giornalieri(CAL)

    serie, info, O = {}, {}, {}
    for v in "ABC":
        ops, saltate = operazioni(R, v)
        serie[v], info[v] = simula(ops, spy, kre if v == "C" else None, registro=True)
        info[v]["saltate"], info[v]["entrate"] = saltate, len(ops)
        O[v] = ops
        pd.DataFrame([dict(simbolo=o["simbolo"], nome=o["nome"], seconda=o["seconda"], conclusione=o["conclusione"], entrata=str(CAL[o["e"]].date()),
                           uscita=str(CAL[o["x"]].date()) if o["x"] is not None else "", motivo=o["motivo"], costo=o.get("costo"), ricavo=o.get("ricavo"),
                           rendimento=(o["ricavo"] / o["costo"] - 1) if o.get("ricavo") else None) for o in ops]).to_csv(QUI / f"operazioni_{v}.csv", index=False)
    extra = {"C, prestito zero": simula(operazioni(R, "C")[0], spy, kre, prestito=0.0)[0],
             "C, debito compensato dal ricavato": simula(operazioni(R, "C")[0], spy, kre, compensa=True)[0]}
    pd.DataFrame(dict(serie, spy=bench, kre=rkre, contanti=cont)).to_csv(QUI / "serie.csv", float_format="%.8f")

    S = [sharpe(serie[v] - cont) for v in "ABC"]
    Sd = [sharpe(serie[v] - bench) for v in "ABC"]
    out = {"giorni": N, "spy": dict(totale=totale(bench), annuo=(1 + totale(bench)) ** (GIORNI / N) - 1, discesa=discesa(bench), sharpe=sharpe(bench)),
           "kre": dict(totale=totale(rkre), annuo=(1 + totale(rkre)) ** (GIORNI / N) - 1, discesa=discesa(rkre)), "senza": senza, "versioni": {}}
    for k, v in enumerate("ABC"):
        x = serie[v]
        E = esame(x, confronto=bench, contanti=cont, sharpe_versioni=S, n_versioni=3)
        G = giudizio(E)
        d = esame(x - bench, sharpe_versioni=Sd, n_versioni=3)
        iv = E["in_vigore"]
        n = len(x)
        neff = min(iv["giorni_efficaci"], n)
        m = E["misure"]
        composto = anno_composto(x, cont)
        out["versioni"][v] = dict(totale=totale(x), annuo=(1 + totale(x)) ** (GIORNI / N) - 1, discesa=discesa(x), sharpe=sharpe(x), sharpe_oltre=S[k],
                                  batte_spy=bool(totale(x) > totale(bench) and discesa(x) >= discesa(bench)), t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"],
                                  t_cap=m["sharpe"] * math.sqrt(neff / GIORNI), prob_esame=E["esame"]["sconto"]["probabilita"],
                                  prob_batte_spy=E["confronto_spy"]["probabilita_di_battere_lo_spy"],
                                  prob_batte_spy_cap=prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=E["confronto_spy"]["misure"]["sharpe"]),
                                  prob_differenza=d["esame"]["sconto"]["probabilita"], sharpe_differenza=Sd[k], giudizio=G["scritta"], anni_in_perdita=G["anni_in_perdita"],
                                  anni_in_perdita_composto=[a for a, q in composto.items() if q <= 0], per_anno_oltre=E["per_anno"],
                                  per_anno={int(a): totale(g) for a, g in x.groupby(x.index.year)}, meno_kre_annuo=(1 + totale(x)) ** (GIORNI / N) - (1 + totale(rkre)) ** (GIORNI / N),
                                  entrate_per_anno=pd.Series([CAL[o["e"]].year for o in O[v]]).value_counts().sort_index().to_dict(),
                                  uscite=pd.Series([o["motivo"] for o in O[v]]).value_counts().to_dict(), cambi=[(o["simbolo"], len(o["rapporti"])) for o in O[v] if o["rapporti"]], **info[v])
    out["spy"]["per_anno"] = {int(a): totale(g) for a, g in bench.groupby(bench.index.year)}
    out["extra"] = {k: dict(totale=totale(x), annuo=(1 + totale(x)) ** (GIORNI / N) - 1, discesa=discesa(x)) for k, x in extra.items()}

    # segnale rimescolato
    b = pd.read_parquet(D / "banche.parquet")
    b["g"] = pd.to_datetime(b.g)
    L = pd.read_csv(D / "banche_legame.csv", parse_dates=["da", "a"])
    banche, valide = [], []
    for sim, t in b.groupby("sim"):
        t = t.set_index("g").sort_index()
        T = titolo(sim, t.rename(columns={"o": "Open", "c": "Close"}), t.grezzo)
        idx = np.flatnonzero(T.barra)
        if not len(idx):
            continue
        buco = np.flatnonzero(np.diff(idx) > 30)
        dentro = np.zeros(N, bool)
        for r in L[L.sim == sim].itertuples():
            dentro |= (CAL >= r.da) & (CAL <= r.a)
        T.segmenti = np.split(idx, buco + 1)
        banche.append(T)
        valide.append(T.barra & dentro)
    V = np.array(valide)
    rng = np.random.default_rng(SEME)
    veri = O["A"]
    memo = {}

    def pezzo(j, e):
        """La banca j limitata al tratto continuo che contiene il giorno e."""
        T = banche[j]
        seg = next(s for s in T.segmenti if s[0] <= e <= s[-1])
        k = (j, int(seg[0]))
        if k not in memo:
            u = object.__new__(Titolo)
            u.__dict__.update(T.__dict__)
            u.ultima = int(seg[-1])
            memo[k] = u
        return memo[k]

    giri = []
    candidati = [np.flatnonzero(V[:, o["e"]]) for o in veri]
    for g in range(GIRI):
        ops = []
        for o, c in zip(veri, candidati):
            T = pezzo(int(rng.choice(c)), o["e"])
            voluta = o["x"] if o["x"] is not None else N
            k, p, motivo = uscita(T, o["e"], voluta, False, taglio=False)
            ops.append(dict(T=T, e=o["e"], x=k, px=p, rapporti={}))
        x, _ = simula(ops, spy)
        giri.append((totale(x), discesa(x), totale(x) > totale(bench) and discesa(x) >= discesa(bench)))
    g = pd.DataFrame(giri, columns=["totale", "discesa", "passa"])
    g.to_csv(QUI / "rimescolato.csv", index=False)
    a = out["versioni"]["A"]
    out["rimescolato"] = dict(giri=GIRI, passano=int(g.passa.sum()), banche=len(banche), scelta_minima=int(min(len(c) for c in candidati)),
                              totale_mediano=float(g.totale.median()), quota_sotto_A=float((g.totale < a["totale"]).mean()))
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    par = dict(peso=PESO, posti=POSTI, durata=DURATA, attesa_b=ATTESA_B, scarto_casse=SCARTO_CASSA, scarto_etf=SCARTO_ETF, seme=SEME)
    ora = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    impronta = hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10]
    righe = [dict(ora_utc=ora, prova=267, versione=k, parametri=json.dumps(par), impronta=impronta, scala="giorno", giorni=N, operazioni=v.get("entrate", ""),
                  totale=round(v["totale"], 4), annuo=round(v["annuo"], 4), discesa=round(v["discesa"], 4), sharpe=round(v.get("sharpe", float("nan")), 3),
                  esito=v.get("giudizio", "solo informazione"), nota="3 casse senza simbolo (passo bloccato)") for k, v in list(out["versioni"].items()) + list(out["extra"].items())]
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    print("casse con prezzi", len(R), "senza", len(senza), "| SPY", f"{out['spy']['totale']:.3f} dd {out['spy']['discesa']:.3f}")
    for k, v in out["versioni"].items():
        print(k, f"tot {v['totale']:.3f} annuo {v['annuo']:.4f} dd {v['discesa']:.3f} entrate {v['entrate']} saltate {v['saltate']} sotto margine {v['giorni_sotto_margine']}")
    print(out["rimescolato"])


if __name__ == "__main__":
    main()
