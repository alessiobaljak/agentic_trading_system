"""Prova 229: eventi, prezzi, conto, confronti. Regole in REGOLE.md, scelte in AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_229.prova eventi   (nessun rendimento)  |  python3 -m stock.ricerca.prova_229.prova calcola"""
import json, re, sys, time, hashlib
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.legame import legame
from stock.ricerca.rettifiche import correggi
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.vault import controlla_serie
from stock.ricerca.dati_comuni import universo_mensile
from stock.ricerca.prova_001.esame import esame, misure, sharpe
from stock.ricerca.prova_229.prezzi import una, sic_noti, escluso, fondi_per_nome
from stock.ricerca.prova_229.eventi import calendario, entrata, ore_di

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
D = DATI / "p229"
FINE = pd.Timestamp("2024-12-31")
CONTO, POSTI, PESO = 10000.0, 8, 1 / 8
AZIONE, FINRA, FINRA_MAX, SEC = 0.0043, 0.000166, 8.30, 0.0000206
PRESTITO, DEBITO = 0.03, 0.0675
SIM = r"[A-Z]{1,5}(\.[A-Z]{1,2})?"


def spy_tavola():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    s = s[(s.index >= "2015-12-01") & (s.index <= FINE)]
    div = (s.Close.shift() - s.Close * s["Adj Close"].shift() / s["Adj Close"]).where(lambda x: x > 0.05, 0.0)
    t = pd.DataFrame({"o": s.Open, "c": s.Close, "prima": s.Close.shift(), "div": div, "tot": s["Adj Close"].pct_change(),
                      "ao": s.Open * s["Adj Close"] / s.Close, "ac": s["Adj Close"]})
    return t[t.index >= "2016-01-01"]


# ------------------------------------------------------------------ i prezzi
def serie(sim, asof, cal):
    a, r = una(sim, asof, "all"), una(sim, asof, "raw")
    g = a.index.intersection(r.index).intersection(cal)
    if not len(g): return None
    return pd.DataFrame({"o": a.o[g], "c": a.c[g], "ro": r.o[g], "rc": r.c[g], "v": r.v[g]}).reindex(cal)


class Pannello:
    def __init__(self, cal, chiavi_serie):
        self.cal = cal
        T = {k: s for k, s in chiavi_serie.items() if s is not None}
        self.nomi = list(T)
        self.col = {k: i for i, k in enumerate(self.nomi)}
        W = {c: pd.DataFrame({k: T[k][c] for k in self.nomi}, index=cal) for c in ("o", "c", "ro", "rc", "v")}
        # rettifiche: la tavola usa i simboli, quindi le chiavi «SIM@asof» si correggono con il loro simbolo
        # rettifiche: le chiavi «SIM@asof» si correggono con il loro simbolo
        for k in self.nomi:
            u = k.split("@")[0]
            if u in _RETT: W["c"][k], W["o"][k] = correggi_una(W["c"][k], W["o"][k], u)
        self.o, self.c, self.ro, self.rc = (W[x].to_numpy("float64") for x in ("o", "c", "ro", "rc"))
        dol = (W["rc"] * W["v"])
        self.med = dol.rolling(20, min_periods=20).median().shift(1).to_numpy("float64")   # solo le 20 sedute prima
        self.prezzo = W["rc"].shift(1).to_numpy("float64")
        self.c_avanti = pd.DataFrame(self.c).ffill().to_numpy()
        self.rc_avanti = pd.DataFrame(self.rc).ffill().to_numpy()

    def ultima(self, k, e, fino):
        """Ultima barra del titolo entrato in e: si ferma al primo buco di oltre 10 sedute (sparito)."""
        g = np.flatnonzero(np.isfinite(self.c[e:fino + 1, k])) + e
        if not len(g): return e, True
        salti = np.flatnonzero(np.diff(np.append(g, fino + 1)) > 10)
        if len(salti): return int(g[salti[0]]), True
        return int(g[-1]), False


_RETT = pd.read_csv(QUI.parent / "rettifiche_sbagliate.csv", keep_default_na=False)
_RETT = {s: list(x.giorno) for s, x in _RETT.groupby("simbolo")}


def correggi_una(c, o, sim):
    """Come rettifiche.correggi con O (notte zero), per una serie."""
    if sim not in _RETT: return c, o
    c, o = c.copy(), o.copy()
    for g in sorted(_RETT[sim]):
        g = pd.Timestamp(g)
        if g not in c.index: continue
        prima = c[:g - pd.Timedelta(days=1)].dropna()
        if prima.empty or not c[g] > 0: continue
        f = (o[g] if o[g] > 0 else c[g]) / prima.iloc[-1]
        c.loc[c.index < g] *= f; o.loc[o.index < g] *= f
    return c, o


# ------------------------------------------------------------------ gli eventi
def prepara():
    cal_lungo = calendario(); cal = cal_lungo[cal_lungo <= FINE]
    A = pd.read_csv(D / "annunci.csv", parse_dates=["ora", "data", "entrata", "cambio"])
    E = A[A.motivo.fillna("") == ""].copy()
    L = legame(); L = L[L.sim.str.fullmatch(SIM)]; per = {c: x for c, x in L.groupby("cik")}
    fondi = fondi_per_nome(); sic = sic_noti()
    nomi = pd.read_csv(D / "serie.csv", keep_default_na=False).sim.tolist()
    t0 = time.time()
    S = {s: serie(s, None, cal) for s in nomi}
    print("serie lette", len(S), round(time.time() - t0), "s", flush=True)
    scelte, fuori = [], {}
    def scarta(e, m): fuori[e.id] = m
    for e in E.itertuples():
        if pd.notna(e.sic) and escluso(e.sic): scarta(e, "settore escluso"); continue
        x = per.get(e.cik)
        if x is None: scarta(e, "società non nel legame"); continue
        y = x[(x.da <= e.entrata) & (x.a >= e.entrata)]
        if not len(y): scarta(e, "legame non valido quel giorno"); continue
        t = cal.get_loc(e.entrata); meglio, motivo = None, "nessuna serie con 20 sedute prima"
        for r in y.itertuples():
            if r.sim in fondi or r.sim == "CRTO": motivo = "fondo o certificato estero"; continue
            quando = str(e.entrata.date())
            for asof in ([quando, None] if r.tipo == "simbolo" else [None, quando]):
                k = r.sim if asof is None else f"{r.sim}@{asof}"
                if k not in S: S[k] = serie(r.sim, asof, cal)
                s = S[k]
                if s is None or t < 20: continue
                p = s.iloc[t - 20:t]
                if p.rc.notna().sum() == 20 and pd.notna(s.o.iloc[t]):
                    peso = float((p.rc * p.v).median())
                    if meglio is None or peso > meglio[0]: meglio = (peso, k, float(p.rc.iloc[-1]))
                    break
        if meglio is None: scarta(e, motivo); continue
        if meglio[2] < 5: scarta(e, "prezzo sotto 5 $"); continue
        if meglio[0] < 5e6: scarta(e, "dollari sotto 5 milioni"); continue
        scelte.append(dict(id=e.id, cik=e.cik, k=meglio[1], dollari=meglio[0]))
    P = Pannello(cal, S)

    # rinvii e annulli
    R = pd.read_csv(D / "rinvii_buoni.csv") if (D / "rinvii_buoni.csv").exists() else pd.DataFrame(columns=["acc", "cik", "deposito"])
    Or = ore_di(R) if len(R) else {}
    disdette = {}
    for r in R.itertuples(): disdette.setdefault(r.cik, []).append(Or[r.acc])
    A2 = E.set_index("id"); ev = []
    for s in scelte:
        a = A2.loc[s["id"]]; t = cal.get_loc(a.entrata)
        j = int(cal_lungo.searchsorted(a.data, side="right")) - 1          # ultima seduta <= giorno dell'evento
        prima = int(cal_lungo.searchsorted(a.data, side="left")) - 1       # ultima seduta prima dell'evento
        cambi = [x for x in disdette.get(a.cik, []) if a.ora < x and x.normalize() <= a.data]
        if pd.notna(a.cambio): cambi.append(a.cambio)
        quando = min(cambi) if cambi else None
        k_cambio = entrata(cal_lungo, quando) if quando is not None else None
        if k_cambio is not None and k_cambio <= t: fuori[s["id"]] = "rinviata prima dell'entrata"; continue
        ev.append(dict(s, nome=a["nome"], ora=a.ora, data=a.data, e=t, k=P.col[s["k"]], sim=s["k"], x1=j + 5, x2=prima, cambio=k_cambio))
    return cal, P, ev, fuori, E, sic, fondi


def uscita(ev, P, versione, k=None):
    """(seduta, 'o'|'c', fine_dati) dell'uscita; seduta None = ancora aperta al 31/12/2024."""
    n = len(P.cal); k = ev["k"] if k is None else k
    x = ev["x2"] if versione == "V2" else ev["x1"]; quando = "c"
    if ev["cambio"] is not None and ev["cambio"] <= x: x, quando = ev["cambio"], "o"
    u, sparito = P.ultima(k, ev["e"], min(x, n - 1))
    if sparito or (x <= n - 1 and u < x and (quando == "c" or not np.isfinite(P.o[x, k]))):
        return max(u, ev["e"]), "c"                                   # titolo sparito o senza barra: ultimo prezzo con volume
    if x > n - 1: return None, "c"
    if quando == "o" and not np.isfinite(P.o[x, k]): return max(u, ev["e"]), "c"
    return x, quando


# ------------------------------------------------------------------ il conto
def vendita_fissa(azioni): return min(FINRA * azioni, FINRA_MAX)


def simula(versione, eventi, P, spy, cont, top):
    """Rende (rendimenti giornalieri, operazioni, diario). eventi: dict con e, k, esce, quando, cik, dollari."""
    cal = P.cal; n = len(cal); v3 = versione == "V3"
    O, C, RO, RC = P.o, P.c_avanti, P.ro, P.rc_avanti
    entrano = {}
    for ev in eventi: entrano.setdefault(ev["e"], []).append(ev)
    so, sc, prima, div, ao, ac = (spy[x].to_numpy() for x in ("o", "c", "prima", "div", "ao", "ac"))
    F, corto, quote_spy, costi = CONTO, 0, 0.0, 0.0
    pos, oper, rend, imp, lista = [], [], np.zeros(n), np.zeros(n), []
    scoperto, saltati, saltati_altro, margine_min, debito_giorni, chiusure_forzate = [], 0, 0, np.inf, 0, 0
    precedente = CONTO
    giorni = np.diff(np.concatenate([[cal[0].value - 4 * 86400 * 10**9], cal.asi8 if cal.unit == "ns" else cal.as_unit("ns").asi8])) / (86400 * 10**9)
    giorni[0] = 4

    def tasso(sim_k, t): return 0.0002 if (cal[t].to_period("M"), P.nomi[sim_k].split("@")[0]) in top else 0.0005

    def muovi_spy(q, px, chiusura):
        """V3: compra (q>0) o vende quote di SPY a prezzo corretto px; rende il contante che entra (negativo se esce)."""
        nonlocal costi
        val = abs(q) * px; az = val / (sc[t] if chiusura else so[t])
        c = 0.0002 * val + (AZIONE * az if chiusura else 0)
        if q < 0: c += SEC * val + vendita_fissa(az)
        costi += c
        return -q * px - c

    def rifai_corto(prezzo, chiusura):
        nonlocal F, corto, costi
        valore = sum(p["q"] * (C[t, p["k"]] if chiusura else (O[t, p["k"]] if np.isfinite(O[t, p["k"]]) else C[t - 1, p["k"]])) for p in pos)
        nuovo = int(valore // prezzo); d = nuovo - corto
        if d:
            val = abs(d) * prezzo
            c = 0.0002 * val + (AZIONE * abs(d) if chiusura else 0)
            if d > 0: c += SEC * val + vendita_fissa(d)          # aprire il corto è una vendita
            F -= c; costi += c
        corto = nuovo
        if pos: scoperto.append((valore - corto * prezzo) / valore)

    def chiudi(p, px, raw, chiusura):
        nonlocal F, quote_spy, costi
        val = p["q"] * px; az = val / raw
        c = tasso(p["k"], t) * val + SEC * val + vendita_fissa(az) + (AZIONE * az if chiusura else 0)
        costi += c; incasso = val - c
        o = oper[p["n"]]; o.update(uscita=t, netto=incasso / o["speso"] - 1, costo=(o["costo"] + c) / o["speso"],
                                   spy=(ac if chiusura else ao)[t] / ao[o["entrata"]] - 1)
        if v3: compra_spy(incasso, chiusura)
        else: F += incasso
        pos.remove(p)

    def compra_spy(denaro, chiusura):
        nonlocal quote_spy, costi
        px = ac[t] if chiusura else ao[t]
        tass = 0.0002 + (AZIONE / sc[t] if chiusura else 0)
        quote_spy += denaro / (1 + tass) / px; costi += denaro - denaro / (1 + tass)

    for t in range(n):
        if v3:
            if t == 0: compra_spy(CONTO, False)
        else:
            if t:                                                     # notte: interessi sul contante del giorno prima, prestito, dividendi, corto
                interesse = F * cont[t] if F > 0 else F * DEBITO * giorni[t] / 360
                if F < 0: debito_giorni += 1
                F += interesse - corto * prima[t] * PRESTITO / 252 - corto * div[t] - corto * (so[t] - prima[t])
            else: F += F * cont[0]
        mosso = False
        for p in [p for p in pos if p["esce"] == t and p["quando"] == "o"]:
            chiudi(p, O[t, p["k"]], RO[t, p["k"]], False); mosso = True
        for ev in sorted(entrano.get(t, []), key=lambda z: -z["dollari"]):
            k = ev["k"]
            if any(p["cik"] == ev["cik"] for p in pos) or not np.isfinite(O[t, k]): saltati_altro += 1; continue
            if len(pos) >= POSTI: saltati += 1; continue
            azioni = sum(p["q"] * (O[t, p["k"]] if np.isfinite(O[t, p["k"]]) else C[t - 1, p["k"]]) for p in pos)
            conto = azioni + (quote_spy * ao[t] if v3 else F)
            val = min(PESO * conto, quote_spy * ao[t] if v3 else F)
            if val <= 1: saltati_altro += 1; continue
            if v3:
                q_spy = val / ao[t]; netto = muovi_spy(-q_spy, ao[t], False); quote_spy -= q_spy
            else: netto = val; F -= val
            r = tasso(k, t); q = netto / (1 + r) / O[t, k]
            costi += netto - q * O[t, k]
            pos.append(dict(k=k, cik=ev["cik"], q=q, esce=ev["esce"], quando=ev["quando"], n=len(oper)))
            oper.append(dict(id=ev.get("id"), sim=P.nomi[k], entrata=t, uscita=None, speso=val, costo=val - q * O[t, k])); mosso = True
        if not v3:
            if mosso: rifai_corto(so[t], False)
            F -= corto * (sc[t] - so[t])
        chiusi = [p for p in pos if p["esce"] == t and p["quando"] == "c"]
        for p in chiusi: chiudi(p, C[t, p["k"]], RC[t, p["k"]], True)
        if chiusi and not v3: rifai_corto(sc[t], True)
        lunghi = sum(p["q"] * C[t, p["k"]] for p in pos)
        if v3:
            fondo = quote_spy * ac[t]; conto = lunghi + fondo; serve = 0.25 * lunghi + 0.30 * fondo
        else:
            conto = F + lunghi; serve = 0.25 * lunghi + (max(5 * corto, 0.30 * corto * sc[t]) if corto else 0)
        if serve > 0: margine_min = min(margine_min, conto / serve)
        if conto < serve: chiusure_forzate += 1
        assert conto > 0
        rend[t] = conto / precedente - 1; precedente = conto; imp[t] = lunghi / conto; lista.append(len(pos))
    for p in pos:                                                     # ancora aperte al 31/12/2024
        o = oper[p["n"]]; o.update(netto=p["q"] * C[n - 1, p["k"]] / o["speso"] - 1, costo=o["costo"] / o["speso"], spy=ac[n - 1] / ao[o["entrata"]] - 1, aperta=True)
    diario = dict(posizioni_medie=float(np.mean(lista)), giorni_vuoti=float(np.mean(np.array(lista) == 0)), saltati_pieno=saltati, saltati_altro=saltati_altro,
                  scoperto_quote_intere=float(np.mean(scoperto)) if scoperto else 0.0, margine_minimo=float(margine_min), sotto_margine=chiusure_forzate,
                  giorni_in_debito=debito_giorni, costi_dollari=costi, conto_finale=precedente, impegno_medio=float(imp.mean()))
    return pd.Series(rend, index=cal), oper, diario


def tot(r): return float(np.prod(1 + np.asarray(r)) - 1)
def discesa(r):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(r))]); return float((eq / np.maximum.accumulate(eq) - 1).min())
def criterio(r, m): return bool(tot(r) > tot(m) and discesa(r) >= discesa(m))


def con_uscite(ev, P, versione, k=None):
    x, q = uscita(ev, P, versione, k)
    return dict(ev, esce=x, quando=q, k=ev["k"] if k is None else k)


def calcola():
    cal, P, ev, fuori, E, sic, fondi = prepara()
    spy = spy_tavola(); assert spy.index.equals(cal)
    cont = contanti_giornalieri(cal); m = spy.tot.copy()
    U = universo_mensile(100); top = set(zip(U.mese.dt.to_period("M"), U.simbolo))
    ris, serie_v, ops, diari = {}, {}, {}, {}
    for v in ("V1", "V2", "V3"):
        serie_v[v], ops[v], diari[v] = simula(v, [con_uscite(e, P, v) for e in ev], P, spy, cont.to_numpy(), top)
        controlla_serie(serie_v[v], prova=229)
    sh = [sharpe(serie_v[v] - cont) for v in serie_v]
    diff = {v: serie_v[v] - m for v in serie_v}; shd = [sharpe(diff[v]) for v in diff]
    for v, r in serie_v.items():
        a = esame(r, confronto=m, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        b = esame(diff[v], sharpe_versioni=shd, n_versioni=3)
        g = giudizio(a)
        composti = [int(y) for y, x in r.groupby(r.index.year) if not (1 + x).prod() > (1 + cont[x.index]).prod()]
        o = pd.DataFrame(ops[v])
        ris[v] = dict(totale=tot(r), annuo=float((1 + tot(r)) ** (252 / len(r)) - 1), discesa=discesa(r), criterio=criterio(r, m), sharpe_oltre_contanti=sharpe(r - cont),
                      t_robusto=a["in_vigore"]["t_robusto"], prob_a=a["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_b=b["esame"]["sconto"]["probabilita"],
                      prob_sconto=a["esame"]["sconto"]["probabilita"], esame=g["scritta"], esame_passa=g["passa"], anni_persi=g["anni_in_perdita"], anni_persi_composti=composti,
                      operazioni=len(o), per_evento_netto=float(o.netto.mean()), per_evento_sopra_spy=float((o.netto - o.spy).mean()), mediana_sopra_spy=float((o.netto - o.spy).median()),
                      costo_medio=float(o.costo.mean()), tot_2023_2024=tot(r["2023":]), spy_2023_2024=tot(m["2023":]), **diari[v])
        ris[v]["per_anno"] = {int(y): [tot(x), tot(m[x.index]), tot(cont[x.index])] for y, x in r.groupby(r.index.year)}
        o.assign(entrata=o.entrata.map(lambda i: cal[i].date()), uscita=o.uscita.map(lambda i: "" if pd.isna(i) else cal[int(i)].date())).to_csv(QUI / "risultati" / f"operazioni_{v}.csv", index=False)

    # segnale rimescolato
    ciks = cik_per_giorno(P, sic, fondi)
    rng = np.random.default_rng(229); pozzi = []
    base = [con_uscite(e, P, "V1") for e in ev]
    for e in base:
        t = e["e"]; u = np.flatnonzero((ciks[t] > 0) & (P.prezzo[t] >= 5) & (P.med[t] >= 5e6) & np.isfinite(P.o[t]))
        soglie = np.quantile(P.med[t, u], [.2, .4, .6, .8])
        q = int(np.searchsorted(soglie, e["dollari"], side="right"))
        u = u[(np.searchsorted(soglie, P.med[t, u], side="right") == q) & (ciks[t, u] != e["cik"])]
        pozzi.append(u)
    giri = []
    for g in range(100):
        finti = []
        for e, u in zip(ev, pozzi):
            k = int(rng.choice(u))
            finti.append(con_uscite(dict(e, cik=int(ciks[e["e"], k])), P, "V1", k))
        r, _, _ = simula("V1", finti, P, spy, cont.to_numpy(), top)
        giri.append(dict(giro=g, totale=tot(r), discesa=discesa(r), criterio=criterio(r, m)))
    G = pd.DataFrame(giri); G.to_csv(QUI / "risultati" / "rimescolato.csv", index=False)

    rias = dict(spy=dict(totale=tot(m), annuo=float((1 + tot(m)) ** (252 / len(m)) - 1), discesa=discesa(m), tot_2023_2024=tot(m["2023":])),
                versioni=ris, sharpe_versioni=sh, sharpe_differenze=shd,
                rimescolato=dict(giri=100, passano=int(G.criterio.sum()), mediana_totale=float(G.totale.median()), massimo=float(G.totale.max()),
                                 quota_sotto_V1=float((G.totale < ris["V1"]["totale"]).mean()), pozzo_medio=float(np.mean([len(u) for u in pozzi]))),
                eventi=dict(annunci_distanza_giusta=len(E), usati=len(ev), fuori=pd.Series(fuori).value_counts().to_dict() if fuori else {},
                            per_anno=pd.Series([cal[e["e"]].year for e in ev]).value_counts().sort_index().to_dict(), con_cambio=sum(e["cambio"] is not None for e in ev)))
    c = rias["versioni"]["V1"]
    rias["lettura"] = {"1_criterio": c["criterio"], "2_probabilita": bool(c["prob_a"] >= .8 and c["prob_b"] >= .8), "3_rimescolato": bool(rias["rimescolato"]["passano"] <= 5),
                       "4_esame": c["esame_passa"]}
    rias["passa"] = all(rias["lettura"].values())
    pd.DataFrame(serie_v).assign(spy=m, contanti=cont).to_csv(QUI / "risultati" / "giornaliero.csv")
    (QUI / "risultati" / "riassunto.json").write_text(json.dumps(rias, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x), ensure_ascii=False))
    registra(rias, cal)
    print(json.dumps(rias["lettura"]), "passa", rias["passa"])
    for v, c in ris.items():
        print(v, f"tot {c['totale']:.3f} dd {c['discesa']:.3f} a {c['prob_a']:.3f} b {c['prob_b']:.3f} t {c['t_robusto']:.2f} n {c['operazioni']} | {c['esame']}")


def cik_per_giorno(P, sic, fondi):
    """Matrice sedute x serie: la società (cik) se la serie è un'azione ammessa quel giorno, altrimenti 0. Solo le serie con il simbolo di oggi."""
    L = legame(); n = len(P.cal); M = np.zeros((n, len(P.nomi)), dtype="int64")
    for r in L.itertuples():
        k = P.col.get(r.sim)
        if k is None or r.sim in fondi or r.cik not in sic or escluso(sic[r.cik]): continue
        M[P.cal.searchsorted(r.da):P.cal.searchsorted(r.a, side="right"), k] = r.cik
    return M


def registra(rias, cal):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    commit = "non letto (vietata la storia di git)"
    with f.open("a") as g:
        if nuovo: g.write("ora_utc,prova,variante,parametri,impronta,scala,commit,seme,operazioni,giorni,rendimento,discesa,sharpe_oltre_contanti,costo_medio,esito,note\n")
        for v, c in rias["versioni"].items():
            par = {"V1": "coperta SPY; esce 5 sedute dopo l'evento", "V2": "coperta SPY; esce alla vigilia", "V3": "al posto dello SPY; esce 5 sedute dopo"}[v]
            g.write(",".join(map(str, [pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"), 229, v, f'"{par}; 1/8; max 8"', hashlib.sha1(par.encode()).hexdigest()[:10],
                                       "giorno", f'"{commit}"', 229, c["operazioni"], len(cal), round(c["totale"], 4), round(c["discesa"], 4), round(c["sharpe_oltre_contanti"], 3),
                                       round(c["costo_medio"], 5), f'"{c["esame"]}"', f'"prob {c["prob_a"]:.3f}/{c["prob_b"]:.3f}; dopo la correzione di AMBIGUITA 18"'])) + "\n")


def eventi():
    cal, P, ev, fuori, E, sic, fondi = prepara()
    pd.DataFrame([{k: e[k] for k in ("id", "cik", "nome", "sim", "ora", "data", "dollari")} | {"entrata": cal[e["e"]].date(), "cambio": "" if e["cambio"] is None else calendario()[e["cambio"]].date()} for e in ev]).to_csv(QUI / "eventi.csv", index=False)
    print("annunci", len(E), "usati", len(ev), pd.Series(fuori).value_counts().to_dict())
    print(pd.Series([cal[e["e"]].year for e in ev]).value_counts().sort_index().to_dict(), "serie nel pannello", len(P.nomi))


if __name__ == "__main__":
    (QUI / "risultati").mkdir(exist_ok=True)
    {"eventi": eventi, "calcola": calcola}[sys.argv[1]]()
