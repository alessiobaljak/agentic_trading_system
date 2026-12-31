"""Prova 273: prezzi d'asta, conto V1 e V2, segnale rimescolato, esame. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_273.conto aste | prova"""
import datetime, hashlib, json, math, os, sys
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_272.completa import chiedi
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_273.dati import C, D, QUI, FINE, spy, prezzi

SEC, FINRA, FINRA_MAX, ASTA = 20.60e-6, 0.000166, 8.30, 0.0043
BASE, GIRI, SEME = 10000.0, 100, 273
SPYCOL = "SPY#"


def giorni_entrata(S, K):
    return {g: K[K.searchsorted(g) + 1] for g in sorted(S.g.unique())}


def aste():
    """Aste d'apertura dei giorni d'entrata per le ammesse del mese e del mese prima."""
    S = pd.read_parquet(C / "segnale.parquet")
    am = S[S.motivo == "ammessa"]
    K = spy().index
    E_ = giorni_entrata(S, K)
    f = C / "aste.parquet"
    fatti = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["sim", "g", "ap"])
    R = [fatti]
    visti = set(fatti.g)
    prima = set()
    for k, (t, d) in enumerate(E_.items()):
        adesso = set(am[am.g == t].sim)
        sim = sorted(adesso | prima)
        prima = adesso
        if str(d.date()) in visti:
            continue
        righe = []
        blocchi = [sim[i:i + 100] for i in range(0, len(sim), 100)]
        while blocchi:
            b = blocchi.pop()
            tok = None
            try:
                while True:
                    p = dict(symbols=",".join(b), start=str(d.date()), end=str(d.date()) + "T23:59:00Z", limit=10000, feed="sip")
                    if tok:
                        p["page_token"] = tok
                    j = chiedi("auctions", p)
                    for s, L in (j.get("auctions") or {}).items():
                        for r in L:
                            if r["d"] == str(d.date()):
                                righe.append((s, r["d"], scegli([x for x in (r.get("o") or []) if x.get("c") in ("O", "Q")])[0]))
                    tok = j.get("next_page_token")
                    if not tok:
                        break
            except ValueError as e:
                if len(b) > 1:
                    blocchi += [b[:len(b) // 2], b[len(b) // 2:]]
                else:
                    print("senza aste:", b[0], str(e)[:80])
        R.append(pd.DataFrame(righe or [("", str(d.date()), np.nan)], columns=["sim", "g", "ap"]))
        if k % 10 == 9 or k == len(E_) - 1:
            pd.concat(R, ignore_index=True).astype({"ap": float}).to_parquet(f)
            print("aste", k + 1, "di", len(E_), flush=True)
    pd.concat(R, ignore_index=True).astype({"ap": float}).to_parquet(f)


class Mercato:
    def __init__(self):
        S = pd.read_parquet(C / "segnale.parquet")
        self.S = S[S.motivo == "ammessa"].copy()
        spyd = spy()
        K = self.K = spyd.index
        self.entrate = giorni_entrata(S, K)
        cik_col = S.drop_duplicates("col")[["col", "cik"]]
        # per le continuazioni servono anche le serie della stessa società non ammesse
        cl = sorted(set(S[S.cik.isin(set(self.S.cik))].col))
        p = prezzi()
        p = p[p.col.isin(set(cl))]
        T = {k: p.pivot(index="data", columns="col", values=k).reindex(K)[cl] for k in ("o_a", "c_a", "c_r")}
        nome = p.groupby("col").simbolo.first().reindex(cl)
        Cc, O, Rr = T["c_a"].copy(), T["o_a"].copy(), T["c_r"]
        Rett = pd.read_csv(ELENCO, keep_default_na=False)
        mappa = {}
        for s, g in Rett[["simbolo", "giorno"]].itertuples(index=False):
            g = pd.Timestamp(g)
            if g > FINE or g not in K:
                continue
            for c in [c for c in cl if c.split("~")[0] == {"UTX": "RTX"}.get(s, s)]:
                if Rr.at[g, c] > 0:
                    mappa.setdefault(s, c)
        self.corretti = len(mappa)
        if mappa:
            cc, oo = correggi(pd.DataFrame({s: Cc[c] for s, c in mappa.items()}), pd.DataFrame({s: O[c] for s, c in mappa.items()}))
            for s, c in mappa.items():
                Cc[c], O[c] = cc[s], oo[s]
        controlla_serie(Cc)
        # apertura d'asta nei giorni d'entrata
        A = pd.read_parquet(C / "aste.parquet")
        A = A[(A.ap > 0)]
        A["g"] = pd.to_datetime(A.g)
        A = A.drop_duplicates(["sim", "g"]).set_index(["sim", "g"]).ap
        Ex, Re = O.copy(), (Rr * O / Cc)                       # prezzo d'esecuzione corretto e grezzo
        self.asta = self.barra = self.scartate = 0
        for d in self.entrate.values():
            for c in cl:
                o = O.at[d, c]
                if not (o > 0 and Cc.at[d, c] > 0):
                    continue
                a = A.get((nome[c], d))
                if a is not None:
                    adj = a * Cc.at[d, c] / Rr.at[d, c]
                    if abs(adj / o - 1) < 0.05:
                        Ex.at[d, c], Re.at[d, c] = adj, a
                        self.asta += 1
                        continue
                    self.scartate += 1
                self.barra += 1
        # titoli che smettono di scambiare: ultimo giorno prima di più di 10 sedute senza barre
        ha = Cc.notna().to_numpy()
        n = len(K)
        stop = np.zeros_like(ha)
        for j in range(len(cl)):
            i = np.flatnonzero(ha[:, j])
            if not len(i):
                continue
            succ = np.append(i[1:], n)
            buco = succ - i - 1 > 10
            stop[i[buco], j] = True
        self.col = list(cl) + [SPYCOL]
        self.idx = {c: j for j, c in enumerate(self.col)}
        agg = lambda M, s: np.column_stack([M.to_numpy("float64"), s.reindex(K).to_numpy("float64")])
        self.ex = agg(Ex.where(Cc.notna()), spyd.o)
        self.exr = agg(Re.where(Cc.notna()), spyd.o_r)
        self.cl = agg(Cc.ffill(), spyd.c)
        self.clr = agg(Rr.ffill(), spyd.c_r)
        self.stop = np.column_stack([stop, np.zeros(n, bool)])
        self.ha = np.column_stack([ha, np.ones(n, bool)])
        self.cik = dict(zip(cik_col.col, cik_col.cik))
        self.per_cik = {}
        for c in cl:
            self.per_cik.setdefault(self.cik[c], []).append(c)
        self.cash = contanti_giornalieri(K).to_numpy()
        self.spy_o, self.spy_c = spyd.o.to_numpy(), spyd.c.to_numpy()

    def continua(self, j, i):
        """Cambio di nome: un'altra serie della stessa società che scambia il giorno dopo a un prezzo entro il 30%."""
        if i + 1 >= len(self.K):
            return None
        for c in self.per_cik.get(self.cik.get(self.col[j]), []):
            k = self.idx[c]
            if k != j and self.ha[i + 1, k] and not self.stop[i, k] and abs(self.clr[i + 1, k] / self.clr[i, j] - 1) < 0.3:
                return k
        return None


def spese(valore, quote, vendita):
    f = ASTA * quote
    if vendita:
        f += math.ceil(valore * SEC * 100 - 1e-9) / 100 + math.ceil(min(quote * FINRA, FINRA_MAX) * 100 - 1e-9) / 100
    return f


def simula(M, liste, quota_spy=0.0, diario=None):
    """liste: {giorno di segnale: [colonne]} (al massimo 50). quota_spy: parte fissa in SPY. Rende i rendimenti giornalieri netti del conto."""
    K = M.K
    entrate = {K.get_loc(d): t for t, d in M.entrate.items()}
    primo = min(entrate)
    q = {}                                    # colonna -> unità al prezzo corretto
    cassa = BASE
    V = np.empty(len(K) - primo)
    spyj = M.idx[SPYCOL]
    costo = 0.0
    scambiato = 0.0
    for i in range(primo, len(K)):
        cassa *= 1 + M.cash[i]
        if i in entrate:
            t = entrate[i]
            val = {j: u * (M.ex[i, j] if M.ha[i, j] else M.cl[i, j]) for j, u in q.items()}
            tot = cassa + sum(val.values())
            nomi = [M.idx[c] for c in liste[t]]
            peso = {j: (1 - quota_spy) / 50 for j in nomi}
            spyw = quota_spy + (1 - quota_spy) * (50 - len(nomi)) / 50
            if spyw > 1e-12:
                peso[spyj] = spyw
            tutti = [j for j in set(q) | set(peso) if M.ha[i, j]]
            fee = 0.0
            for giro in (0, 1):
                base = tot - fee
                delta = {j: peso.get(j, 0.0) * base - val.get(j, 0.0) for j in tutti}
                fee = sum(spese(abs(x), abs(x) / M.ex[i, j] * (M.ex[i, j] / M.exr[i, j]), x < 0) for j, x in delta.items() if abs(x) > 1e-6)
            for j, x in delta.items():
                if peso.get(j, 0.0) == 0.0:
                    q.pop(j, None)
                else:
                    q[j] = q.get(j, 0.0) + x / M.ex[i, j]
                cassa -= x
                scambiato += abs(x) / tot
            cassa -= fee
            costo += fee / tot
            if diario is not None:
                diario.append((K[i], len(nomi), spyw, sum(1 for j in nomi if not M.ha[i, j] and j not in q)))
        V[i - primo] = cassa + sum(u * M.cl[i, j] for j, u in q.items())
        for j in [j for j in q if M.stop[i, j]]:
            k = M.continua(j, i)
            v = q[j] * M.cl[i, j]
            if k is not None:
                q[k] = q.get(k, 0.0) + v / (M.cl[i, k] if M.cl[i, k] > 0 else M.cl[i + 1, k])
                q.pop(j)
                if diario is not None:
                    diario.append(("continua", M.col[j], M.col[k], K[i]))
                continue
            f = spese(v, v / M.clr[i, j], True)
            cassa += v - f
            costo += f / V[i - primo]
            q.pop(j)
            if diario is not None:
                diario.append(("uscita", M.col[j], K[i]))
    r = pd.Series(V / np.concatenate([[BASE], V[:-1]]) - 1, index=K[primo:])
    anni = len(r) / 252
    return r, {"spese_annue": costo / anni, "scambiato_annuo": scambiato / anni, "finale": V[-1]}


def liste_di(am, rng=None):
    out = {}
    for t, x in am.groupby("g"):
        x = x.sort_values(["s63"], ascending=False)
        G = x.G.to_numpy()
        if rng is not None:
            G = rng.permutation(G)
        o = np.argsort(-G, kind="stable")
        out[t] = [x.col.iloc[k] for k in o[:50] if G[k] > 0]
    return out


def composto(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())])
    return float(eq[-1] - 1), float((eq / np.maximum.accumulate(eq) - 1).min()), float(eq[-1] ** (252 / len(r)) - 1)


def tagliati(x, iv, soglia=0.0):
    m = E.misure(x)
    n = min(iv["giorni_efficaci"], len(x))
    return n, m["sharpe"] * math.sqrt(n / 252), E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=soglia)


def prova():
    M = Mercato()
    K = M.K
    L = liste_di(M.S)
    primo = min(M.entrate.values())
    spyr = pd.Series(M.spy_c, index=K).pct_change()
    spyr[primo] = M.spy_c[K.get_loc(primo)] / M.spy_o[K.get_loc(primo)] - 1
    spyr = spyr[primo:]
    cash = contanti_giornalieri(spyr.index)
    R, info = {}, {}
    diario = []
    R["V1"], info["V1"] = simula(M, L, 0.0, diario)
    R["V2"], info["V2"] = simula(M, L, 0.5)
    for x in list(R.values()) + [spyr]:
        controlla_serie(x)
    pd.DataFrame(dict(V1=R["V1"], V2=R["V2"], SPY=spyr, contanti=cash)).to_csv(QUI / "serie.csv")
    sh = [E.sharpe(R[v] - cash) for v in ("V1", "V2")]
    shd = [E.sharpe(R[v] - spyr) for v in ("V1", "V2")]
    ris = {}
    sc = composto(spyr)
    for v in ("V1", "V2"):
        r = R[v]
        e = E.esame(r, confronto=spyr, contanti=cash, sharpe_versioni=sh, n_versioni=2)
        d = E.esame(r - spyr, sharpe_versioni=shd, n_versioni=2)
        x, xs = r - cash, spyr - cash
        n, t, p = tagliati(x, e["in_vigore"])
        pc = tagliati(x, e["in_vigore"], soglia=E.sharpe(xs))[2]
        nd = min(d["in_vigore"]["giorni_efficaci"], len(r))
        td = E.sharpe(r - spyr) * math.sqrt(nd / 252)
        anni = {int(a): float((1 + r[r.index.year == a]).prod() - (1 + cash[cash.index.year == a]).prod()) for a in sorted(set(r.index.year))}
        anni_spy = {int(a): float((1 + r[r.index.year == a]).prod() - (1 + spyr[spyr.index.year == a]).prod()) for a in sorted(set(r.index.year))}
        c = composto(r)
        ris[v] = dict(totale=c[0], annuo=c[2], discesa=c[1], sharpe=E.sharpe(r), sharpe_oltre=E.sharpe(x), sharpe_spy_oltre=E.sharpe(xs), finale=info[v]["finale"],
                      crit1=bool(c[0] > sc[0] and c[1] >= sc[1]), prob_sharpe=e["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_diff=d["esame"]["sconto"]["probabilita"],
                      sharpe_diff=E.sharpe(r - spyr), t_diff=d["in_vigore"]["t_robusto"], nd=nd, t_diff_tagliato=td,
                      t=e["in_vigore"]["t_robusto"], prob=e["esame"]["sconto"]["probabilita"], prob_senza=e["esame"]["sconto"]["probabilita_senza"],
                      n_eff=e["in_vigore"]["giorni_efficaci"], n_veri=len(r), rapporto=e["in_vigore"]["rapporto"], n_tagliato=n, t_tagliato=t, prob_tagliata_senza_sconto=p, prob_sharpe_tagliata=pc,
                      t65=e["controllo_65_ritardi"]["t_robusto"], p65=e["controllo_65_ritardi"]["probabilita"],
                      giudizio=giudizio(e)["scritta"], anni_somma={k: round(v_, 4) for k, v_ in e["per_anno"].items()}, anni_composto_oltre=anni, anni_contro_spy=anni_spy,
                      anni_persi_composto=[a for a, v_ in anni.items() if not v_ > 0], **{k: info[v][k] for k in ("spese_annue", "scambiato_annuo")})
    ris["SPY"] = dict(totale=sc[0], annuo=sc[2], discesa=sc[1], sharpe=E.sharpe(spyr), sharpe_oltre=E.sharpe(spyr - cash))
    # RSP, solo come informazione
    f = D / "alpaca_RSP_1Day_2015-01-01_2024-12-31_all.csv.gz"
    z = pd.read_csv(f, usecols=["ora", "Open", "Close"])
    z.index = pd.to_datetime(z.ora.astype(str).str[:10])
    z = z[z.index <= FINE].reindex(spyr.index)
    rsp = z.Close.pct_change()
    rsp.iloc[0] = z.Close.iloc[0] / z.Open.iloc[0] - 1
    c = composto(rsp.fillna(0))
    ris["RSP"] = dict(totale=c[0], annuo=c[2], discesa=c[1], sharpe=E.sharpe(rsp), mancanti=int(z.Close.isna().sum()))
    # segnale rimescolato
    rng = np.random.default_rng(SEME)
    G = []
    for k in range(GIRI):
        r = simula(M, liste_di(M.S, rng), 0.0)[0]
        c = composto(r)
        G.append((k, c[0], c[2], c[1], E.sharpe(r), bool(c[0] > sc[0] and c[1] >= sc[1])))
    G = pd.DataFrame(G, columns=["giro", "totale", "annuo", "discesa", "sharpe", "crit1"])
    G.to_csv(QUI / "rimescolati.csv", index=False)
    ris["rimescolato"] = dict(passa=int(G.crit1.sum()), annuo_mediano=float(G.annuo.median()), annuo_min=float(G.annuo.min()), annuo_max=float(G.annuo.max()),
                              battono_V1=int((G.totale >= ris["V1"]["totale"]).sum()), rende_sopra_spy=int((G.totale > sc[0]).sum()), discesa_non_peggiore=int((G.discesa >= sc[1]).sum()))
    # conteggi
    S = pd.read_parquet(C / "segnale.parquet")
    fine_col = prezzi().groupby("col").data.max()
    finite = {c for c in M.col[:-1] if fine_col[c] < pd.Timestamp("2024-12-02")}
    am = M.S
    scelte = pd.concat([am[(am.g == t) & am.col.isin(set(l))] for t, l in L.items()])
    fam = lambda x: x.map({"A": "nuova", "B": "nuova", "C": "vecchia", "D": "vecchia"})
    conti = {}
    for a, x in am.groupby(am.g.dt.year):
        s = scelte[scelte.g.dt.year == a]
        cik_usciti = {cik for cik, cc in M.per_cik.items() if all(c in finite for c in cc)}
        conti[int(a)] = dict(mesi=int(x.g.nunique()), ammesse_media=round(len(x) / x.g.nunique(), 1), ammesse_min=int(x.groupby("g").size().min()), positive_media=round((x.G > 0).sum() / x.g.nunique(), 1),
                             societa=int(x.cik.nunique()), uscite_poi=int(len(set(x.cik) & cik_usciti)), scelte_societa=int(s.cik.nunique()), scelte_uscite_poi=int(len(set(s.cik) & cik_usciti)),
                             voci_diverse_ammesse=round(float((x.m1 != x.m0).mean()), 3), voci_diverse_scelte=round(float((s.m1 != s.m0).mean()), 3),
                             regola_cambiata_ammesse=round(float((fam(x.m1) != fam(x.m0)).mean()), 3), regola_cambiata_scelte=round(float((fam(s.m1) != fam(s.m0)).mean()), 3))
    ris["conti"] = conti
    ris["esecuzione"] = dict(asta=M.asta, barra=M.barra, asta_scartata=M.scartate, serie_corrette=M.corretti,
                             uscite_in_mano=[(x[1], str(x[2].date())) for x in diario if x[0] == "uscita"], continuate=[(x[1], x[2], str(x[3].date())) for x in diario if x[0] == "continua"],
                             non_comprabili=int(sum(x[3] for x in diario if isinstance(x[0], pd.Timestamp))), mesi_con_spy=int(sum(x[2] > 1e-9 for x in diario if isinstance(x[0], pd.Timestamp))),
                             primo=str(primo.date()), ultimo=str(K[-1].date()))
    # le mosse di un giorno più grandi fra i titoli tenuti
    mosse = []
    T = list(M.entrate.items())
    for k, (t, d) in enumerate(T):
        a = K.get_loc(d)
        b = K.get_loc(T[k + 1][1]) if k + 1 < len(T) else len(K) - 1
        for c in L[t]:
            j = M.idx[c]
            v = M.cl[a:b + 1, j]
            m = v[1:] / v[:-1] - 1
            for h in np.flatnonzero(np.abs(np.nan_to_num(m)) > 0.4):
                mosse.append((c, str(K[a + 1 + h].date()), round(float(m[h]), 3)))
    ris["mosse_oltre_40"] = mosse
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=float))
    scelte[["g", "col", "sim", "cik", "nome_sec", "G", "m1", "m0", "data_bil"]].to_csv(QUI / "liste.csv", index=False)
    # registro delle versioni
    ora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    righe = []
    for v, q in (("V1", 0.0), ("V2", 0.5)):
        par = dict(n=50, quota_spy=q, g_min=0, anticipi_min=0.02, attivo_max=0.25, universo=1500, prezzo_min=5, bilancio_giorni=130, base=BASE)
        x = ris[v]
        righe.append(dict(ora_utc=ora, prova=273, variante=v, parametri=json.dumps(par), impronta=hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12], scala="giorni (ribilancio mensile)", seme=SEME,
                          giorni=x["n_veri"], annuo=round(x["annuo"], 4), discesa=round(x["discesa"], 4), sharpe=round(x["sharpe"], 3), t=round(x["t"], 2), probabilita=round(x["prob"], 3),
                          prob_sopra_spy=round(x["prob_sharpe"], 3), prob_differenza=round(x["prob_diff"], 3), esito=x["giudizio"], note="solo sviluppo 2016-2024"))
    pd.DataFrame(righe).to_csv(QUI / "varianti.csv", mode="a", index=False, header=not (QUI / "varianti.csv").exists())
    for v in ("V1", "V2", "SPY", "RSP"):
        x = ris[v]
        print(v, "annuo %.2f%% discesa %.1f%% sharpe %.2f" % (100 * x["annuo"], 100 * x["discesa"], x["sharpe"]))
    x = ris["V1"]
    print("crit1", x["crit1"], "| p sharpe %.3f (tagl %.3f) p diff %.3f | t %.2f (tagl %.2f) p %.3f | n %d/%d" % (x["prob_sharpe"], x["prob_sharpe_tagliata"], x["prob_diff"], x["t"], x["t_tagliato"], x["prob"], x["n_eff"], x["n_veri"]))
    print(x["giudizio"], "| anni persi composto", x["anni_persi_composto"])
    print("rimescolato", ris["rimescolato"])


if __name__ == "__main__":
    {"aste": aste, "prova": prova}[sys.argv[1]]()
    sys.stdout.flush()
    os._exit(0)
