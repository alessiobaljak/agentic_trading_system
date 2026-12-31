"""Prova 298: la rottura dopo la pausa. Letture in AMBIGUITA.md. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_298.prova [versioni|caso]"""
import contextlib, io, json, re, sys, csv, subprocess, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import barre, attacca_serie
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe, misure
from stock.ricerca.vault import controlla_serie

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_298")
RIS = QUI / "risultati"
D = QUI.parent / "dati"
FINE = pd.Timestamp("2024-12-31")
SEME, CAPITALE, GIRI = 298, 10000.0, 100
VERSIONI = {1: dict(meta=True, media=10, tetto=1.0), 2: dict(meta=False, media=20, tetto=1.0), 3: dict(meta=True, media=10, tetto=2.0)}


def prepara():
    spy = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    qqq = pd.read_csv(D / "QQQ.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    K = spy[(spy.index >= "2016-01-04") & (spy.index <= FINE)].index
    qqq = qqq[qqq.index <= FINE]
    assert K.isin(qqq.index).all(), "QQQ con buchi"
    m10, m20 = qqq.rolling(10).mean(), qqq.rolling(20).mean()
    mercato = ((qqq > m10) & (m10 > m20)).reindex(K).to_numpy()
    p = barre(["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    p = p[p.data.isin(K)]
    cod, cols = pd.factorize(p.col, sort=True)
    riga = K.get_indexer(p.data)
    T = {}
    for k in ("o_a", "c_a", "c_r", "dollari"):
        a = np.full((len(K), len(cols)), np.nan)
        a[riga, cod] = p[k].to_numpy()
        T[k] = a
    simboli = p.groupby("col").simbolo.first().reindex(cols).to_numpy()
    del p, cod, riga
    # rettifiche degli scorpori sbagliati
    R = pd.read_csv(ELENCO, keep_default_na=False)
    voluti = {{"UTX": "RTX"}.get(s, s): s for s in R.simbolo}
    corrette = 0
    for j, c in enumerate(cols):
        base = simboli[j].split("~")[0]
        s = voluti.get(base) if base not in set(R.simbolo) else base
        if s is None:
            continue
        cc = pd.DataFrame({s: T["c_a"][:, j]}, index=K)
        oo = pd.DataFrame({s: T["o_a"][:, j]}, index=K)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cc2, oo2 = correggi(cc, oo)
        corrette += int(out.getvalue().split(":")[-1])
        T["c_a"][:, j] = cc2[s].to_numpy()
        T["o_a"][:, j] = oo2[s].to_numpy()
    # fondi per nome
    nomi = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = np.array([bool(re.search(r"\b(ETF|ETN|Fund|Trust)\b", str(nomi.get(s.split("~")[0], "")), re.I)) for s in simboli])
    C, V = pd.DataFrame(T["c_a"], index=K), pd.DataFrame(T["dollari"], index=K)
    med = V.rolling(20, min_periods=20).median().shift(1).to_numpy()
    base = (T["c_r"] >= 5) & (med >= 1e7) & np.isfinite(T["c_a"]) & ~fondo[None, :]
    base[:60] = False
    i, j = np.nonzero(base)
    U = pd.DataFrame(dict(data=K[i], col=np.asarray(cols)[j], i=i, j=j))
    U = attacca_serie(U).dropna(subset=["cik"])
    ui, uj = U.i.to_numpy(), U.j.to_numpy()
    cik = np.full(base.shape, -1, dtype=np.int64)
    cik[ui, uj] = U.cik.to_numpy(dtype=np.int64)
    univ = cik >= 0
    # le 100 più scambiate
    top = np.zeros(base.shape, bool)
    for t in range(60, len(K)):
        q = np.nonzero(univ[t])[0]
        top[t, q[np.argsort(-med[t, q])[:100]]] = True
    # segnale
    M = C.shift(1).rolling(10, min_periods=10).max().to_numpy()
    m = C.shift(1).rolling(10, min_periods=10).min().to_numpy()
    low = C.shift(11).rolling(50, min_periods=50).min().to_numpy()
    m50 = C.shift(1).rolling(50, min_periods=50).mean().to_numpy()
    c = T["c_a"]
    with np.errstate(invalid="ignore"):
        S = univ & (m >= 0.85 * M) & (M / low >= 1.30) & (c > M) & (c > m50) & (T["dollari"] >= 1.5 * med) & mercato[:, None]
    forza = (C / C.shift(60)).to_numpy()
    segnali = {}
    for t in range(60, len(K)):
        q = np.nonzero(S[t])[0]
        if len(q) == 0:
            continue
        q = q[np.argsort(-np.nan_to_num(forza[t, q]), kind="stable")]
        visti, lista = set(), []
        for x in q:                                              # stessa società: resta la serie più scambiata
            stessi = q[cik[t, q] == cik[t, x]]
            if len(stessi) > 1 and x != stessi[np.argmax(med[t, stessi])]:
                continue
            if cik[t, x] not in visti:
                visti.add(cik[t, x]); lista.append(int(x))
        segnali[t] = lista
    valide = np.isfinite(c)
    ultima = len(K) - 1 - np.argmax(valide[::-1], axis=0)
    controlla_serie(pd.DataFrame(index=K))
    W = dict(K=K, cols=np.asarray(cols), simboli=simboli, o=T["o_a"], c=c, cr=T["c_r"], cik=cik, top=top, univ=univ,
             sma10=C.rolling(10, min_periods=1).mean().to_numpy(), sma20=C.rolling(20, min_periods=1).mean().to_numpy(),
             ultima=ultima, segnali=segnali, spy=spy.pct_change().reindex(K), contanti=contanti_giornalieri(K).to_numpy())
    W["info"] = dict(serie=len(cols), giorni=len(K), giorni_corretti=corrette, segnali=int(sum(map(len, segnali.values()))),
                     universo_medio=round(float(univ[60:].sum(1).mean())), primo=str(K[60].date()),
                     nomi_sospetti_di_fondo=sorted({s for s in simboli[univ.any(0)] if re.search(r"ProShares|Direxion|iShares|SPDR|VanEck|Invesco|ETRACS|iPath|Shares\b.*(Bull|Bear)", str(nomi.get(s.split("~")[0], "")), re.I)}))
    return W


def costo(W, t, j, valore, azioni_vere, vendita):
    """Spese in dollari di un ordine: scarto, aste, tasse."""
    x = valore * (0.0002 if W["top"][t - 1, j] else 0.0005) + 0.0043 * azioni_vere
    if vendita:
        x += valore * 20.60e-6 + min(0.000166 * azioni_vere, 8.30)
    return x


def simula(W, v, rng=None, entrate_vere=None):
    """rng: segnale rimescolato; entrate_vere: {giorno del segnale: [pesi]} della versione 1."""
    o, c, cr, cik, K = W["o"], W["c"], W["cr"], W["cik"], W["K"]
    sma = W["sma10"] if v["media"] == 10 else W["sma20"]
    cont, ultima = W["contanti"], W["ultima"]
    cassa, pos, ordini = CAPITALE, [], []
    equity_prima = CAPITALE
    R, chiuse, pesi_entrate, esposizione = [], [], {}, []
    conta = dict(spese=0.0, interessi_debito=0.0, scambiato=0.0, entrate=0, saltate_apertura=0, saltate_senza_barra=0, sotto_una_azione=0, chiamate_margine=0, meta=0, uscite_serie_finita=0, segnali_senza_spazio=0)

    def prezzo_vero(t, j, p):
        """Prezzo non corretto corrispondente al prezzo corretto p nel giorno t."""
        return p * cr[t, j] / c[t, j]

    def vendi(t, q, frazione, p, pv, motivo):
        nonlocal cassa
        n = q["n"] * frazione
        valore = n * p
        av = valore / pv
        s = costo(W, t, q["j"], valore, av, True)
        cassa += valore - s
        conta["spese"] += s; conta["scambiato"] += valore
        q["incasso"] += valore - s
        q["n"] -= n
        if frazione >= 1:
            chiuse.append(dict(titolo=W["simboli"][q["j"]], entrata=str(K[q["t0"]].date()), uscita=str(K[t].date()), motivo=motivo,
                               risultato=q["incasso"] / q["speso"] - 1, sul_conto=(q["incasso"] - q["speso"]) / q["conto"], peso=q["peso"]))

    for t in range(60, len(K)):
        # interessi sui contanti o sul debito della notte
        if t > 60:
            if cassa >= 0:
                cassa *= 1 + cont[t]
            else:
                x = -cassa * 0.0675 * (K[t] - K[t - 1]).days / 360
                cassa -= x; conta["interessi_debito"] += x
        elif cont[t]:
            cassa *= 1 + cont[t]
        # asta d'apertura: prima le vendite
        for q in pos:
            j = q["j"]
            if t > ultima[j]:
                u = ultima[j]
                conta["uscite_serie_finita"] += 1
                vendi(u if u > 0 else t, q, 1.0, c[u, j], cr[u, j], "serie finita")
            elif q["vendi"] and np.isfinite(o[t, j]) and o[t, j] > 0:
                f, motivo = q["vendi"]
                vendi(t, q, f, o[t, j], prezzo_vero(t, j, o[t, j]), motivo)
                q["vendi"] = None
        pos = [q for q in pos if q["n"] > 1e-12]
        # poi gli acquisti
        for ordine in ordini:
            candidati = [ordine] if rng is None else ordine["scorta"]
            fatto = False
            for x in candidati:
                j = x["j"]
                if rng is not None and x["cik"] in ordine["presi"]:
                    continue
                if not (np.isfinite(o[t, j]) and o[t, j] > 0):
                    conta["saltate_senza_barra"] += 1; continue
                if o[t, j] > 1.10 * x["ct"] or o[t, j] < x["stop"]:
                    conta["saltate_apertura"] += 1; continue
                fatto = True
                break
            if not fatto:
                continue
            if rng is not None:
                ordine["presi"].add(x["cik"])
            n = ordine["dollari"] / x["ct"]
            valore = n * o[t, j]
            pv = prezzo_vero(t, j, o[t, j])
            s = costo(W, t, j, valore, valore / pv, False)
            cassa -= valore + s
            conta["spese"] += s; conta["scambiato"] += valore; conta["entrate"] += 1
            conta["sotto_una_azione"] += int(valore / pv < 1)
            pos.append(dict(j=j, cik=x["cik"], n=n, entrata=o[t, j], stop=x["stop"], t0=t, speso=valore + s, incasso=0.0, conto=equity_prima,
                            meta=False, vendi=None, ultimo=c[t - 1, j], ultimo_t=t - 1, peso=ordine["peso"]))
            pesi_entrate.setdefault(t - 1, []).append(ordine["peso"])
        ordini = []
        # chiusura
        for q in pos:
            if np.isfinite(c[t, q["j"]]):
                q["ultimo"], q["ultimo_t"] = c[t, q["j"]], t
        lungo = sum(q["n"] * q["ultimo"] for q in pos)
        E = cassa + lungo
        if E < 0.25 * lungo:
            conta["chiamate_margine"] += 1
            for q in pos:
                vendi(t, q, 1.0, q["ultimo"], cr[q["ultimo_t"], q["j"]], "margine")
            pos, lungo, E = [], 0.0, cassa
        assert E > 0, "conto sotto zero"
        R.append((K[t], E / equity_prima - 1, E))
        esposizione.append(lungo / E)
        equity_prima = E
        # decisioni per domani
        for q in pos:
            j = q["j"]
            if not np.isfinite(c[t, j]):
                continue
            seduta = t - q["t0"] + 1
            if c[t, j] < q["stop"]:
                q["vendi"] = (1.0, "stop")
            elif seduta >= 5 and c[t, j] < sma[t, j]:
                q["vendi"] = (1.0, "media")
            elif q["vendi"] is None and v["meta"] and not q["meta"] and seduta >= 5 and c[t, j] > q["entrata"]:
                q["vendi"] = (0.5, "metà"); q["meta"] = True; conta["meta"] += 1
        if t == len(K) - 1:
            continue
        usato = 0.0
        for q in pos:                                           # anche chi domani risulterà finito: all'ora dell'ordine non si sa
            usato += q["n"] * q["ultimo"] * (1 - (q["vendi"][0] if q["vendi"] else 0.0)) / E
        spazio = v["tetto"] - usato
        tenuti = {q["cik"] for q in pos}
        if rng is None:
            for k, j in enumerate(W["segnali"].get(t, [])):
                if cik[t, j] in tenuti:
                    continue
                if spazio <= 1e-9:
                    conta["segnali_senza_spazio"] += 1; continue
                ct, stop = c[t, j], c[t - 1, j]
                peso = min(0.20, 0.005 / ((ct - stop) / ct)) if ct > stop else 0.20
                peso = min(peso, spazio)
                spazio -= peso
                ordini.append(dict(j=j, cik=cik[t, j], ct=ct, stop=stop, peso=peso, dollari=peso * E))
        else:
            pesi = entrate_vere.get(t, [])
            if pesi:
                q = np.nonzero(W["univ"][t] & np.isfinite(c[t - 1]))[0]
                q = rng.permutation(q)
                scorta = (dict(j=int(j), cik=cik[t, j], ct=c[t, j], stop=c[t - 1, j]) for j in q if cik[t, j] not in tenuti)
                scorta, presi = Scorta(scorta), set()
                for p in pesi:
                    peso = min(p, spazio)
                    if peso <= 1e-9:
                        break
                    spazio -= peso
                    ordini.append(dict(scorta=scorta, presi=presi, peso=peso, dollari=peso * E))
    r = pd.DataFrame(R, columns=["data", "r", "conto"]).set_index("data")
    conta["esposizione_media"] = float(np.mean(esposizione))
    conta["aperte_alla_fine"] = len(pos)
    return r, chiuse, pesi_entrate, conta


class Scorta:
    """Elenco a caso letto solo fin dove serve e riletto da capo da ogni ordine."""
    def __init__(self, gen):
        self.gen, self.fatti = gen, []

    def __iter__(self):
        k = 0
        while True:
            if k == len(self.fatti):
                x = next(self.gen, None)
                if x is None:
                    return
                self.fatti.append(x)
            yield self.fatti[k]
            k += 1


def totale(r):
    eq = np.cumprod(1 + np.asarray(r, float))
    return float(eq[-1] - 1), float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())


def registra(riga):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["quando_utc", "versione", "stato", "parametri", "commit", "seme", "operazioni", "annuo", "discesa", "sharpe_252", "spese_dollari", "esito"])
        w.writerow([dt.datetime.now(dt.timezone.utc).strftime("%F %T")] + riga)


def versioni():
    RIS.mkdir(exist_ok=True)
    commit = subprocess.run(["git", "-C", str(QUI), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    W = prepara()
    print(json.dumps(W["info"], default=str)[:600])
    idx = W["K"][60:]
    spy = W["spy"].reindex(idx)
    cont = pd.Series(W["contanti"], index=W["K"]).reindex(idx)
    fatte = {}
    for n, v in VERSIONI.items():
        try:
            r, chiuse, pesi, conta = simula(W, v)
        except BaseException as e:
            registra([n, "errore", json.dumps(v), commit, SEME, "", "", "", "", "", repr(e)[:200]])
            raise
        fatte[n] = (r, chiuse, pesi, conta)
        r.to_csv(RIS / f"serie_v{n}.csv")
        pd.DataFrame(chiuse).to_csv(RIS / f"operazioni_v{n}.csv", index=False)
        m = misure(r.r)
        registra([n, "calcolata", json.dumps(v), commit, SEME, conta["entrate"], round(m["annuo_composto"], 5), round(totale(r.r)[1], 5), round(m["sharpe"], 3), round(conta["spese"], 1), "esame nel file risultati/esame.json"])
    Sh = [sharpe(fatte[n][0].r - cont) for n in VERSIONI]
    Sd = [sharpe(fatte[n][0].r - spy) for n in VERSIONI]
    out = {"info": W["info"]}
    for n in VERSIONI:
        r, chiuse, _, conta = fatte[n]
        x = r.r
        e = esame(x, confronto=spy, contanti=cont, sharpe_versioni=Sh, n_versioni=3)
        diff = esame(x - spy, sharpe_versioni=Sd, n_versioni=3)
        g = giudizio(e)
        anni = {}
        for a, s in x.groupby(x.index.year):
            ca, sa = cont[s.index], spy[s.index]
            anni[int(a)] = dict(conto=float((1 + s).prod() - 1), spy=float((1 + sa).prod() - 1), contanti=float((1 + ca).prod() - 1),
                                oltre_somma=e["per_anno"][int(a)], oltre_composto=float((1 + s).prod() - (1 + ca).prod()))
        tot, dd = totale(x)
        tot_s, dd_s = totale(spy)
        O = pd.DataFrame(chiuse)
        out[n] = dict(totale=tot, discesa=dd, spy_totale=tot_s, spy_discesa=dd_s, annuo=misure(x)["annuo_composto"], spy_annuo=misure(spy)["annuo_composto"],
                      sharpe=sharpe(x), spy_sharpe=sharpe(spy), sharpe_oltre=e["misure"]["sharpe"], spy_sharpe_oltre=e["confronto_spy"]["misure"]["sharpe"],
                      conto_finale=float(r.conto.iloc[-1]), conta=conta, operazioni_chiuse=len(O),
                      vinte=float((O.risultato > 0).mean()), media_op=float(O.risultato.mean()), mediana_op=float(O.risultato.median()),
                      motivi_uscita=O.motivo.value_counts().to_dict(), peggiori=O.nsmallest(5, "risultato")[["titolo", "entrata", "uscita", "risultato"]].to_dict("records"),
                      migliori=O.nlargest(8, "risultato")[["titolo", "entrata", "uscita", "risultato", "sul_conto"]].to_dict("records"),
                      somma_sul_conto=float(O.sul_conto.sum()), somma_prime10=float(O.sul_conto.nlargest(10).sum()),
                      p_batte=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=diff["esame"]["sconto"]["probabilita"],
                      p_esame=e["esame"]["sconto"]["probabilita"], p_senza_sconto=e["in_vigore"]["probabilita"], t=e["in_vigore"]["t_robusto"],
                      giorni=len(x), giorni_efficaci=e["in_vigore"]["giorni_efficaci"], giorni_efficaci_diff=diff["in_vigore"]["giorni_efficaci"],
                      t_tagliato=e["misure"]["sharpe"] * (min(e["in_vigore"]["giorni_efficaci"], len(x)) / 252) ** 0.5,
                      controllo65=e["controllo_65_ritardi"], motivi=g["motivi"], scritta=g["scritta"], anni_in_perdita=g["anni_in_perdita"],
                      anni_in_perdita_composto=[a for a, q in anni.items() if not q["oltre_composto"] > 0], anni=anni)
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=float))
    (RIS / "pesi_v1.json").write_text(json.dumps({str(k): v for k, v in fatte[1][2].items()}, default=float))
    for n in VERSIONI:
        d = out[n]
        print(n, " ".join(f"{k}={d[k]:.3f}" for k in ("totale", "spy_totale", "discesa", "spy_discesa", "annuo", "sharpe", "p_batte", "p_differenza", "p_esame", "t")), d["anni_in_perdita"], d["conta"]["entrate"])
    return W


def caso():
    W = prepara()
    pesi = {int(k): v for k, v in json.loads((RIS / "pesi_v1.json").read_text()).items()}
    idx = W["K"][60:]
    tot_s, dd_s = totale(W["spy"].reindex(idx))
    righe = []
    seme = np.random.SeedSequence(SEME)
    for g, s in enumerate(seme.spawn(GIRI)):
        r, _, _, conta = simula(W, VERSIONI[1], rng=np.random.default_rng(s), entrate_vere=pesi)
        tot, dd = totale(r.r)
        righe.append(dict(giro=g, totale=tot, discesa=dd, sharpe=sharpe(r.r), entrate=conta["entrate"], esposizione=conta["esposizione_media"],
                          passa=bool(tot > tot_s and dd >= dd_s)))
    q = pd.DataFrame(righe)
    q.to_csv(RIS / "caso.csv", index=False)
    print("giri", len(q), "criterio passa", int(q.passa.sum()), "| totale mediano", round(q.totale.median(), 3), "max", round(q.totale.max(), 3),
          "| sharpe mediano", round(q.sharpe.median(), 3), "p95", round(q.sharpe.quantile(.95), 3), "| entrate", int(q.entrate.mean()), "esposizione", round(q.esposizione.mean(), 3))


if __name__ == "__main__":
    {"versioni": versioni, "caso": caso}[sys.argv[1]]()
