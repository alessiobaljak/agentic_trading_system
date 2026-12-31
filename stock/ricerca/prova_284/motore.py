"""Prova 284: il motore giorno per giorno e la lettura scritta prima. Uso: python3 -m stock.ricerca.prova_284.motore
Spese: vedi AMBIGUITA.md, punti 13-21. Solo dati fino al 31/12/2024."""
import datetime as dt, hashlib, json, math, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as SC, contanti, giudizio
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_284 import scarica as S

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_284")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p284"
CONTO = 10_000.0
QUOTA, POSTI = 0.04, 12
SEC_TASSA, FINRA_A, FINRA_MAX = 20.60e-6, 0.000166, 8.30
ASTA, ETF_SCARTO = 0.0043, 0.0002
DEBITO, PRESTITO = 0.0675, 0.03
G0 = pd.Timestamp("2016-01-04")


class Dati:
    def __init__(self):
        C = pd.read_parquet(D / "comunicati.parquet")
        self.cal = S.cal()
        col = sorted(set(C.col[C.S.notna()]))
        B = SC.barre(["col", "data", "o_a", "c_a", "c_r"])
        B = B[B.col.isin(col)]
        T = {k: B.pivot(index="data", columns="col", values=k).reindex(self.cal) for k in ("o_a", "c_a", "c_r")}
        R = pd.read_csv(ELENCO, keep_default_na=False)
        colonne = {}
        for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
            g = pd.Timestamp(g)
            if g not in self.cal: continue
            for c in T["c_a"].columns[[x.split("~")[0] == {"UTX": "RTX"}.get(s, s) for x in T["c_a"].columns]]:
                if T["c_r"].at[g, c] > 0: colonne.setdefault(s, c)
        if colonne:
            cc = pd.DataFrame({s: T["c_a"][c] for s, c in colonne.items()})
            oo = pd.DataFrame({s: T["o_a"][c] for s, c in colonne.items()})
            cc2, oo2 = correggi(cc, oo)
            for s, c in colonne.items():
                T["c_a"][c] = cc2[s]; T["o_a"][c] = oo2[s]
        self.ix = {c: k for k, c in enumerate(T["c_a"].columns)}
        self.c_a = T["c_a"].to_numpy(float)
        self.presente = ~np.isnan(self.c_a)
        self.f = self.c_a / T["c_r"].to_numpy(float)
        self.o_r = T["o_a"].to_numpy(float) / self.f
        self.c_r = T["c_r"].to_numpy(float)
        self.ca_f = T["c_a"].ffill().to_numpy(float)
        self.cr_f = T["c_r"].ffill().to_numpy(float)
        self.f_f = self.ca_f / self.cr_f
        # aste: in casa e scaricate
        serve = S.servono()
        a = S.in_casa(serve)
        gi = {g: i for i, g in enumerate(self.cal)}
        self.asta = {(s, gi[g]): (ap, ch) for s, g, ap, ch in zip(a.sim, a.g, a.ap, a.ch) if g in gi}
        self.sim = dict(zip(C.col, C.simbolo))
        self.scartate = set()
        for nome, f in (("SPY", "SPY.csv"), ("QQQ", "QQQ.csv")):
            x = pd.read_csv(DATI / f, parse_dates=["Date"]).set_index("Date").reindex(self.cal)
            assert x["Adj Close"].notna().all()
            setattr(self, nome, x["Adj Close"].to_numpy(float)); setattr(self, nome + "_c", x["Close"].to_numpy(float))
        C["i_r0"] = self.cal.searchsorted(C.r0.to_numpy())
        self.C = C

    def prezzo(self, col, i, quando):
        """(prezzo vero, True se d'asta). quando: 'ap' o 'ch'. None se quel giorno non c'è la barra."""
        k = self.ix[col]
        if not self.presente[i, k]: return None, False
        barra = self.o_r[i, k] if quando == "ap" else self.c_r[i, k]
        a = self.asta.get((self.sim[col], i))
        if a is not None:
            p = a[0 if quando == "ap" else 1]
            if p == p and p > 0:
                if abs(p / barra - 1) <= (0.10 if quando == "ap" else 0.05): return float(p), True
                self.scartate.add((col, i, quando))
        return float(barra), False


def spese_vendita(valore, quote):
    return valore * SEC_TASSA + min(quote * FINRA_A, FINRA_MAX)


def simula(X, cand, entra=1, esce=4, copertura="QQQ", prestito=PRESTITO):
    """cand: righe (col, i_r0, S, posto). Restituisce (serie dei rendimenti, operazioni, conti)."""
    n = len(X.cal)
    per_giorno = {}
    for r in cand.itertuples():
        e = r.i_r0 + entra
        if e < n: per_giorno.setdefault(e, []).append(r)
    spy, hed = CONTO, 0.0
    cassa_costi = spy * ETF_SCARTO
    spy -= cassa_costi
    eq = [spy]
    aperte, ops = [], []
    conta = dict(ammessi=0, non_apribili=0, senza_barra=0, senza_posto=0, forzate=0, giorni_debito=0, margine_min=9.0,
                 spese_titoli=0.0, spese_fondi=cassa_costi, prestito=0.0, debito=0.0, pnl_corti=0.0, pnl_copertura=0.0, max_aperte=0, somma_aperte=0)
    spese_sim = lambda v, q, asta, posto: q * ASTA if asta else v * (0.0002 if posto <= 100 else 0.0005)
    for t in range(1, n):
        E0 = eq[-1]
        giorni = (X.cal[t] - X.cal[t - 1]).days
        corti0 = sum(p["u"] * p["prec"] for p in aperte)
        interesse = DEBITO / 360 * giorni * max(0.0, spy + (hed if copertura == "QQQ" else 0.0) - E0)
        noleggio = prestito / 360 * giorni * corti0
        conta["debito"] += interesse; conta["prestito"] += noleggio; conta["giorni_debito"] += interesse > 0
        r_spy, r_q = X.SPY[t] / X.SPY[t - 1] - 1, X.QQQ[t] / X.QQQ[t - 1] - 1
        guadagno = spy * r_spy
        spy *= 1 + r_spy
        if copertura == "QQQ":
            guadagno += hed * r_q; conta["pnl_copertura"] += hed * r_q
            hed *= 1 + r_q
        E = E0 + guadagno - interesse - noleggio
        # entrate all'asta d'apertura
        for r in sorted(per_giorno.get(t, []), key=lambda z: -z.S):
            k = X.ix[r.col]
            if any(p["col"] == r.col for p in aperte): continue
            p0, asta = X.prezzo(r.col, t, "ap")
            if p0 is None: conta["senza_barra"] += 1; continue
            conta["ammessi"] += 1
            q = int(QUOTA * E0 // X.cr_f[t - 1, k])
            if q < 1: conta["non_apribili"] += 1; continue
            if len(aperte) >= POSTI: conta["senza_posto"] += 1; continue
            f0 = X.f[t, k]
            v = q * p0
            costo = spese_vendita(v, q) + spese_sim(v, q, asta, r.posto)
            E -= costo; conta["spese_titoli"] += costo
            aperte.append(dict(col=r.col, q=q, u=q / f0, prec=p0 * f0, uscita=min(t + esce - entra, n - 1), posto=r.posto,
                               entra=t, p0=p0, asta0=asta, S=r.S, pnl=-costo, cik=r.cik))
        conta["max_aperte"] = max(conta["max_aperte"], len(aperte)); conta["somma_aperte"] += len(aperte)
        # chiusura: corti segnati e ricomprati
        restano = []
        for p in aperte:
            k = X.ix[p["col"]]
            fine = t >= p["uscita"]
            if fine:
                p1, asta = X.prezzo(p["col"], t, "ch")
                if p1 is None: p1, asta = float(X.cr_f[t, k]), False
                adj = p1 * X.f_f[t, k]
            else:
                adj = X.ca_f[t, k]
            g = -p["u"] * (adj - p["prec"])
            E += g; conta["pnl_corti"] += g; p["pnl"] += g; p["prec"] = adj
            if fine:
                v = p["u"] * adj
                costo = spese_sim(v, p["q"], asta, p["posto"])
                E -= costo; conta["spese_titoli"] += costo; p["pnl"] -= costo
                ops.append(dict(col=p["col"], cik=p["cik"], entrata=X.cal[p["entra"]], uscita=X.cal[t], S=p["S"], quote=p["q"], prezzo_entrata=p["p0"],
                                prezzo_uscita=p1, asta_entrata=p["asta0"], asta_uscita=asta, guadagno=p["pnl"], valore=p["q"] * p["p0"]))
            else:
                restano.append(p)
        aperte = restano
        # margine
        req = 0.30 * (spy + (hed if copertura == "QQQ" else 0.0))
        for p in aperte:
            v = p["u"] * p["prec"]; px = X.cr_f[t, X.ix[p["col"]]]
            req += max(5.0 * p["q"], 0.30 * v) if px >= 5 else max(2.50 * p["q"], v)
        if req > 0: conta["margine_min"] = min(conta["margine_min"], E / req)
        if E < req:
            conta["forzate"] += len(aperte)
            for p in aperte: p["uscita"] = t + 1
        # ribilancio alla chiusura
        corti = sum(p["u"] * p["prec"] for p in aperte)
        if copertura == "QQQ":
            costi = 0.0
            for vecchio, nuovo, px in ((spy, E, X.SPY_c[t]), (hed, corti, X.QQQ_c[t])):
                d = nuovo - vecchio
                costi += abs(d) * ETF_SCARTO + (spese_vendita(-d, -d / px) if d < 0 else 0.0)
            E -= costi
            spy, hed = E, corti
        else:
            d = E + corti - spy
            costi = abs(d) * ETF_SCARTO + (spese_vendita(-d, -d / X.SPY_c[t]) if d < 0 else 0.0)
            E -= costi
            spy, hed = E + corti, 0.0
        conta["spese_fondi"] += costi
        assert E > 0
        eq.append(E)
    eq = pd.Series(eq, index=X.cal)
    r = eq.pct_change().iloc[1:]
    r.iloc[0] = eq.iloc[1] / CONTO - 1
    conta["finale"] = float(eq.iloc[-1])
    conta["media_aperte"] = conta.pop("somma_aperte") / (n - 1)
    return r, pd.DataFrame(ops), conta


def discesa(r):
    e = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())])
    return float((e / np.maximum.accumulate(e) - 1).min())


def totale(r):
    return float((1 + r).prod() - 1)


def esclusi_merger(X, C, entra):
    """Comunicati con un 8-K 1.01 che contiene «merger» nei 365 giorni prima dell'entrata."""
    m = S.lista_101()
    letti = pd.read_csv(D / "merger.csv")
    mancano = set(m.acc) - set(letti.acc)
    assert not mancano, f"depositi non letti: {len(mancano)}"
    m = m[m.acc.isin(set(letti.acc[letti.merger == 1]))]
    e = m[f"e{entra}"]
    m = m[(m.ny < e + pd.Timedelta(9.5, "h")) & (m.ny >= e - pd.Timedelta(365, "D"))]
    return set(m.acc_com)


def casuali(X, veri, pool, seme):
    rng = np.random.default_rng(seme)
    libero = {i: list(g) for i, g in pool.groupby("i_r0").indices.items()}
    giorni = np.array(sorted(libero))
    scelti = []
    for i in veri.i_r0.to_numpy():
        if not libero.get(i):
            vivi = [g for g in giorni if libero[g]]
            i = min(vivi, key=lambda g: (abs(g - i), g))
        L = libero[i]
        scelti.append(L.pop(int(rng.integers(len(L)))))
    return pool.iloc[scelti]


def main():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    X = Dati()
    C = X.C
    alto = C[C.alto]
    V = {"V1": dict(entra=1, esce=4, copertura="QQQ"), "V2": dict(entra=1, esce=4, copertura="SPY"), "V3": dict(entra=2, esce=5, copertura="QQQ")}
    cand, esc = {}, {}
    for nome, p in V.items():
        fuori = esclusi_merger(X, C, p["entra"])
        esc[nome] = len(fuori)
        cand[nome] = alto[~alto.acc.isin(fuori)]
    ris = {nome: simula(X, cand[nome], **p) for nome, p in V.items()}
    zero = simula(X, cand["V1"], prestito=0.0, **V["V1"])
    idx = ris["V1"][0].index
    spy = pd.Series(X.SPY, index=X.cal).pct_change().iloc[1:]
    cc = contanti.contanti_giornalieri(idx)
    serie = pd.DataFrame({"V1": ris["V1"][0], "V2": ris["V2"][0], "V3": ris["V3"][0], "V1_prestito_zero": zero[0], "SPY": spy, "contanti": cc})
    controlla_serie(serie)
    serie.to_csv(QUI / "serie_giornaliere.csv", index_label="data")
    ris["V1"][1].to_csv(QUI / "operazioni_V1.csv", index=False)

    sh = [E.sharpe(ris[k][0] - cc) for k in V]
    shd = [E.sharpe(ris[k][0] - spy) for k in V]
    out = {"esclusi_merger": esc, "candidati": {k: len(v) for k, v in cand.items()}}
    for nome, (r, ops, conta) in list(ris.items()) + [("V1_prestito_zero", zero)]:
        es = E.esame(r, confronto=spy, contanti=cc, sharpe_versioni=sh, n_versioni=3)
        g = giudizio.giudizio(es)
        d = E.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        n = len(r)
        iv = es["in_vigore"]; ne = min(iv["giorni_efficaci"], n); m = es["misure"]
        cap = dict(giorni=n, efficaci=iv["giorni_efficaci"], usati=ne, t=m["sharpe"] * math.sqrt(ne / 252),
                   prob_spy=E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=es["confronto_spy"]["misure"]["sharpe"]),
                   prob=es["esame"]["sconto"]["probabilita"])
        dm = d["misure"]; dne = min(d["in_vigore"]["giorni_efficaci"], n)
        cap["prob_differenza_senza_sconto"] = E.prob_non_fortuna(dm["sharpe"], dne, dm["asimmetria"], dm["curtosi"])
        anni = {}
        for a, x in r.groupby(r.index.year):
            anni[int(a)] = dict(strategia=totale(x), spy=totale(spy[x.index]), contanti=totale(cc[x.index]),
                                oltre_somma=es["per_anno"][int(a)], oltre_composto=es["per_anno_composto"][int(a)])
        out[nome] = dict(totale=totale(r), annuo=float((1 + totale(r)) ** (252 / n) - 1), discesa=discesa(r), sharpe=E.sharpe(r), sharpe_oltre=m["sharpe"],
                         spy_totale=totale(spy), spy_annuo=float((1 + totale(spy)) ** (252 / n) - 1), spy_discesa=discesa(spy), spy_sharpe=E.sharpe(spy), spy_sharpe_oltre=es["confronto_spy"]["misure"]["sharpe"],
                         prob_batte_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"], differenza_sharpe=dm["sharpe"], differenza_prob_sconto=d["esame"]["sconto"]["probabilita"],
                         differenza_prob_senza=d["in_vigore"]["probabilita"], t=iv["t_robusto"], prob_sconto=es["esame"]["sconto"]["probabilita"], giudizio=g, con_tetto=cap,
                         anni_persi_composto=[a for a, v in anni.items() if not v["oltre_composto"] > 0],
                         anni_persi_conto=[a for a, v in anni.items() if not (1 + v["strategia"]) > (1 + v["contanti"])],
                         anni=anni, operazioni=len(ops), conta=conta,
                         costo_medio=(conta["spese_titoli"]) / max(1, len(ops)),
                         operazioni_in_guadagno=float((ops.guadagno > 0).mean()), aste_entrata=float(ops.asta_entrata.mean()), aste_uscita=float(ops.asta_uscita.mean()))
    out["aste_scartate"] = len(X.scartate)

    # informazione: quinto alto meno quinto basso, quattro sedute lorde
    def quattro(x):
        R = []
        for r in x.itertuples():
            e, u = r.i_r0 + 1, r.i_r0 + 4
            if u >= len(X.cal): continue
            a, _ = X.prezzo(r.col, e, "ap"); b, _ = X.prezzo(r.col, u, "ch")
            if a is None or b is None: continue
            k = X.ix[r.col]
            R.append((X.cal[e].year, b * X.f[u, k] / (a * X.f[e, k]) - 1))
        return pd.DataFrame(R, columns=["anno", "r"])
    v = C[C.S.notna() & C.soglia.notna()]
    qa, qb = quattro(v[v.alto]), quattro(v[v.S <= v.soglia_bassa])
    out["quinti"] = dict(alto=float(qa.r.mean()), basso=float(qb.r.mean()), differenza=float(qa.r.mean() - qb.r.mean()), n_alto=len(qa), n_basso=len(qb),
                         per_anno={int(a): float(x) for a, x in (qa.groupby("anno").r.mean() - qb.groupby("anno").r.mean()).items()})

    # criterio 3: segnale rimescolato
    pool = v[~v.alto].reset_index(drop=True)
    veri = cand["V1"][cand["V1"].i_r0 + 1 < len(X.cal)]
    R = []
    for k in range(100):
        r, ops, conta = simula(X, casuali(X, veri, pool, 284 + k), **V["V1"])
        passa = totale(r) > totale(spy) and discesa(r) >= discesa(spy)
        R.append(dict(giro=k, seme=284 + k, totale=totale(r), discesa=discesa(r), operazioni=len(ops), passa=passa))
    R = pd.DataFrame(R)
    R.to_csv(QUI / "rimescolato.csv", index=False)
    out["rimescolato"] = dict(passano=int(R.passa.sum()), giri=len(R), totale_mediano=float(R.totale.median()), totale_massimo=float(R.totale.max()),
                              quanti_sotto_V1=int((R.totale < out["V1"]["totale"]).sum()), operazioni_medie=float(R.operazioni.mean()))

    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    # registro delle versioni, in sola aggiunta
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    ora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    righe = []
    for nome in ["V1", "V2", "V3", "V1_prestito_zero"]:
        p = dict(V[nome.split("_")[0]], prestito=0.0 if "zero" in nome else PRESTITO, quota=QUOTA, posti=POSTI, conto=CONTO)
        js = json.dumps(p, sort_keys=True)
        o = out[nome]
        righe.append(dict(ora_utc=ora, prova=284, variante=nome, parametri=js, impronta=hashlib.sha256(js.encode()).hexdigest()[:12], scala="giorno (aste)", commit="non letto", seme=284,
                          operazioni=o["operazioni"], giorni=o["con_tetto"]["giorni"], totale=round(o["totale"], 4), discesa=round(o["discesa"], 4), sharpe=round(o["sharpe"], 3),
                          spy_totale=round(o["spy_totale"], 4), prob_batte_spy=round(o["prob_batte_spy"], 3), esito=o["giudizio"]["scritta"],
                          note="solo informazione" if "zero" in nome else ("decide" if nome == "V1" else "informazione accanto")))
    pd.DataFrame(righe).to_csv(f, mode="a", header=nuovo, index=False)
    for nome in ["V1", "V2", "V3", "V1_prestito_zero"]:
        o = out[nome]
        print(f"{nome}: tot {o['totale']:.3f} SPY {o['spy_totale']:.3f} DD {o['discesa']:.3f}/{o['spy_discesa']:.3f} Sh {o['sharpe']:.3f}/{o['spy_sharpe']:.3f} p_spy {o['prob_batte_spy']:.3f} p_diff {o['differenza_prob_sconto']:.3f} t {o['t']:.2f} op {o['operazioni']}")
        print("   ", o["giudizio"]["scritta"])
    print("rimescolato", out["rimescolato"])


if __name__ == "__main__":
    main()
