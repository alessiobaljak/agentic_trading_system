"""Prova 249: le tre versioni, il rimescolamento, l'esame. Uso: python3 -m stock.ricerca.prova_249.prova richieste|corri"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import elenco_titoli
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_249.prepara import calendario
from stock.ricerca.prova_249.scarica import D, DATI, barre, tavola

QUI = Path(__file__).parent
CONTO = 10000.0
VERSIONI = {"V1": dict(lungo="bassi", sempre=False), "V2": dict(lungo="iwm", sempre=False), "V3": dict(lungo="bassi", sempre=True)}


def prestabili():
    e = elenco_titoli()
    attive = e[e.stato == "active"]
    no = set(attive.simbolo[~attive.facile_prestito.astype(str).str.lower().eq("true")])
    return no, set(attive.simbolo)


def scelte(p, no, attive, senza_uscite=False):
    """Per ogni mese: (alti = corti, bassi = lunghi)."""
    R = {}
    for g, x in p.dropna(subset=["punteggio"]).groupby("g"):
        c = x[~x.sim.isin(no)].sort_values(["punteggio", "dollari"], ascending=False).head(20)
        y = x[x.punteggio > 0].sort_values(["punteggio", "dollari"], ascending=[True, False])
        b = y.head(int(np.ceil(len(y) / 10))).sort_values("dollari", ascending=False).head(20)
        corti = list(c.sim)
        if senza_uscite:
            corti = [s for s in corti if s in attive]
        R[g] = (corti, list(b.sim))
    return R


def iwm_grezze():
    f = D / "IWM_raw.parquet"
    if not f.exists():
        tavola(barre(["IWM"], "1Day", "raw")).to_parquet(f)
    return pd.read_parquet(f).set_index("g")


def entrate():
    """Giorno del segnale -> prima seduta del mese dopo."""
    cal = calendario().index
    G = sorted(pd.read_parquet(D / "punteggi.parquet", columns=["g"]).g.unique())
    return {pd.Timestamp(g): cal[cal > g][0] for g in G}


def richieste():
    p = pd.read_parquet(D / "punteggi.parquet").dropna(subset=["punteggio"])
    T = entrate()
    mesi = {g: set(x.sim) for g, x in p.groupby("g")}
    G = sorted(T)
    Q = {str(T[g].date()): sorted(mesi[g] | (mesi[G[i - 1]] if i else set()) | {"IWM"}) for i, g in enumerate(G)}
    D.joinpath("aste_richieste.json").write_text(json.dumps(Q))
    print("giorni d'asta", len(Q), "simboli per giorno in media", round(np.mean([len(x) for x in Q.values()])))


class Mondo:
    """Matrici giorni x titoli (IWM e SPY comprese)."""

    def __init__(self, sim):
        cal = calendario().index
        self.cal = cal
        M = {k: pd.read_parquet(D / f"m_{k}.parquet") for k in ("or", "cr", "oa", "ca")}
        col = [s for s in sim if s in M["ca"].columns]
        M = {k: x.reindex(index=cal, columns=col) for k, x in M.items()}
        ir = iwm_grezze().reindex(cal)
        ia = pd.read_csv(DATI / "alpaca_IWM_1Day_2015-01-01_2024-12-31_all.csv.gz")
        ia.index = pd.to_datetime(ia.ora.astype(str).str[:10])
        ia = ia.reindex(cal)
        sp = calendario()
        k = sp["Adj Close"] / sp["Close"]
        for nome, x in (("IWM", dict(or_=ir.o, cr=ir.c, oa=ia.Open, ca=ia.Close)), ("SPY", dict(or_=sp.Open, cr=sp.Close, oa=sp.Open * k, ca=sp["Adj Close"]))):
            for c, s in x.items():
                M[c.rstrip("_")][nome] = s.to_numpy()
        aste = pd.concat([pd.read_parquet(f) for f in sorted((D / "aste").glob("*.parquet"))]).dropna(subset=["ap"]).drop_duplicates(["sim", "g"])
        assert aste.g.max() <= pd.Timestamp("2024-12-31")
        self.col = list(M["ca"].columns)
        self.j = {s: n for n, s in enumerate(self.col)}
        ap = aste.pivot(index="g", columns="sim", values="ap").reindex(index=cal, columns=self.col)
        ap["SPY"] = np.nan
        self.ca, self.cr, self.oa, self.orr = (M[k][self.col].to_numpy("float64") for k in ("ca", "cr", "oa", "or"))
        ap = ap.to_numpy("float64")
        # prezzo grezzo d'apertura: asta, altrimenti apertura della barra; un'asta lontana oltre il 30% dalla barra e' tenuta e contata
        self.asta_manca = np.isnan(ap)
        self.ar = np.where(np.isnan(ap), self.orr, ap)
        fattore = self.ca / self.cr
        self.apa = np.where(np.isnan(ap), self.oa, ap * fattore)
        ha = ~np.isnan(self.ca)
        idx = np.where(ha, np.arange(len(cal))[:, None], -1)
        self.ultimo = np.maximum.accumulate(idx, axis=0)          # ultima seduta con barra fino a oggi compresa


def corri(W, T, S, acceso, lungo="bassi", sempre=False, prestito=0.03, compensato=False, dettagli=False):
    cal = W.cal
    spy = W.j["SPY"]
    giorni = {cal.get_loc(T[g]): g for g in T if g in S}
    cassa = CONTO
    pos = {}                       # colonna -> [valore (negativo = corto), prezzo corretto di riferimento, ultima seduta con barra, morto]
    serie = np.full(len(cal), np.nan)
    conta = dict(corti_non_aperti=0, corti_chiesti=0, senza_barra=0, asta_mancante=0, ordini=0, margine=0, spese=0.0, interessi=0.0, prestito=0.0, turnover=0.0)
    debito_prima = corti_prima = 0.0

    def scambia(j, delta, prezzo):
        q = abs(delta) / prezzo
        c = abs(delta) * 0.0005 + q * (0.000003 + 0.0043)
        if delta < 0:
            c += abs(delta) * 20.60e-6 + min(q * 0.000166, 8.30)
        conta["spese"] += c
        conta["ordini"] += 1
        conta["turnover"] += abs(delta)
        return -delta - c

    for t in range(len(cal)):
        if t:
            gg = (cal[t] - cal[t - 1]).days
            i = debito_prima * 0.0675 * gg / 360
            b = corti_prima * prestito * gg / 360
            cassa -= i + b
            conta["interessi"] += i
            conta["prestito"] += b
        apertura = t in giorni
        if apertura or t == 0:
            for j, v in pos.items():                                          # dalla chiusura di ieri all'asta di oggi
                if not v[3] and np.isfinite(W.apa[t, j]) and t - v[2] <= 11:
                    v[0] *= W.apa[t, j] / v[1]
                    v[1] = W.apa[t, j]
            eq = cassa + sum(v[0] for v in pos.values())
            voglio = {spy: eq}
            if apertura:
                g = giorni[t]
                if sempre or acceso[g]:
                    corti, lunghi = S[g]
                    if lungo == "iwm":
                        voglio[W.j["IWM"]] = 0.5 * eq
                    else:
                        for s in lunghi:
                            j = W.j.get(s)
                            if j is None or not np.isfinite(W.apa[t, j]):
                                conta["senza_barra"] += 1
                                continue
                            voglio[j] = voglio.get(j, 0) + 0.025 * eq
                    for s in corti:
                        conta["corti_chiesti"] += 1
                        j = W.j.get(s)
                        if j is None or not np.isfinite(W.apa[t, j]):
                            conta["senza_barra"] += 1
                            conta["corti_non_aperti"] += 1
                            continue
                        n = np.floor(0.025 * eq / W.ar[t, j])
                        if n == 0:
                            conta["corti_non_aperti"] += 1
                            continue
                        voglio[j] = voglio.get(j, 0) - n * W.ar[t, j]
            for j in set(pos) | set(voglio):
                v = pos.get(j)
                ha = np.isfinite(W.apa[t, j]) and (v is None or (not v[3] and t - v[2] <= 11))
                prima = v[0] if v else 0.0
                dopo = voglio.get(j, 0.0)
                if not ha:                                                    # uscito dalla borsa: chiusura all'ultimo prezzo
                    if v:
                        cassa += scambia(j, -prima, v[1] * W.cr[v[2], j] / W.ca[v[2], j])
                        del pos[j]
                    continue
                delta = dopo - prima
                if abs(delta) > 0.01:
                    cassa += scambia(j, delta, W.ar[t, j])
                    if j != spy and W.asta_manca[t, j]:
                        conta["asta_mancante"] += 1
                if dopo == 0:
                    pos.pop(j, None)
                else:
                    pos[j] = [dopo, W.apa[t, j], t, False]
        for j, v in pos.items():                                              # alla chiusura
            if v[3]:
                continue
            if np.isfinite(W.ca[t, j]):
                if t - v[2] > 11:
                    v[3] = True
                    continue
                v[0] *= W.ca[t, j] / v[1]
                v[1], v[2] = W.ca[t, j], t
        lun = sum(v[0] for v in pos.values() if v[0] > 0)
        cor = -sum(v[0] for v in pos.values() if v[0] < 0)
        eq = cassa + lun - cor
        richiesto = 0.0
        for j, v in pos.items():
            if v[0] > 0:
                richiesto += v[0] * (0.30 if W.col[j] in ("SPY", "IWM") else 0.25)
            else:
                pr = W.cr[v[2], j]
                q = -v[0] / pr
                richiesto += q * (max(2.5, pr) if pr < 5 else max(5.0, 0.30 * pr))
        if eq < richiesto:
            conta["margine"] += 1
            for j in [j for j in pos if j != spy]:
                cassa += scambia(j, -pos[j][0], W.cr[pos[j][2], j])
                del pos[j]
            lun = sum(v[0] for v in pos.values())
            cor = 0.0
            eq = cassa + lun
        assert eq > 0, "conto sotto zero " + str(cal[t])
        debito_prima = max(0.0, lun - eq - (cor if compensato else 0.0))
        corti_prima = cor
        serie[t] = eq
    s = pd.Series(serie, index=cal)
    r = s / s.shift(1) - 1
    r.iloc[0] = s.iloc[0] / CONTO - 1
    return (r, conta) if dettagli else r


def riassunto(r):
    eq = np.cumprod(1 + r.to_numpy())
    dd = (eq / np.maximum.accumulate(np.r_[1, eq])[1:] - 1).min()
    return dict(totale=float(eq[-1] - 1), annuo=float(eq[-1] ** (252 / len(r)) - 1), discesa=float(dd), sharpe=E.sharpe(r))


def controlli(W, T, S):
    """Controlli dei dati sui titoli scelti, sui giorni in cui sono tenuti."""
    cal = W.cal
    G = sorted(g for g in T if g in S)
    salti, buchi, lontane, n = [], 0, [], 0
    for i, g in enumerate(G):
        a = cal.get_loc(T[g])
        b = cal.get_loc(T[G[i + 1]]) if i + 1 < len(G) else len(cal) - 1
        for s in set(S[g][0]) | set(S[g][1]):
            j = W.j.get(s)
            if j is None:
                continue
            c = pd.Series(W.ca[a - 1:b + 1, j], index=cal[a - 1:b + 1])
            buchi += int(c.isna().sum())
            r = c.ffill().pct_change()
            salti += [(s, str(d.date()), round(float(v), 3)) for d, v in r[(r.abs() > 0.5)].items()]
            if np.isfinite(W.orr[a, j]) and not W.asta_manca[a, j]:
                d = W.ar[a, j] / W.orr[a, j] - 1
                if abs(d) > 0.05:
                    lontane.append((s, str(cal[a].date()), round(float(d), 3)))
            n += 1
    return dict(posizioni_mese=n, giorni_senza_barra=buchi, salti_oltre_50=salti, asta_lontana_oltre_5=lontane)


def fuori_interessi_composto(r, c):
    return {int(a): float((1 + x).prod() - (1 + c[x.index]).prod()) for a, x in r.groupby(r.index.year)}


def principale():
    p = pd.read_parquet(D / "punteggi.parquet")
    T = entrate()
    cop = pd.read_csv(QUI / "copertura.csv", parse_dates=["mese_segnale"])
    acceso = dict(zip(cop.mese_segnale, cop.luce_accesa.astype(bool)))
    no, attive = prestabili()
    S = scelte(p, no, attive)
    W = Mondo(sorted(set(p.dropna(subset=["punteggio"]).sim)))
    C = controlli(W, T, S)
    (QUI / "controlli_dati.json").write_text(json.dumps(C, indent=1))
    print("controlli: posizioni-mese", C["posizioni_mese"], "| giorni senza barra", C["giorni_senza_barra"], "| salti oltre 50%", len(C["salti_oltre_50"]), "| asta lontana oltre 5%", len(C["asta_lontana_oltre_5"]))

    # elenco mensile dei 40
    R = []
    q = p.set_index(["g", "sim"])
    for g, (corti, lunghi) in sorted(S.items()):
        for lato, L in (("corto", corti), ("lungo", lunghi)):
            for s in L:
                x = q.loc[(g, s)]
                R.append((str(g.date()), str(T[g].date()), bool(acceso[g]), lato, s, x.cik, x.sic, round(float(x.punteggio), 4), str(x.bilancio.date()), str(x.deposito.date()), round(float(x.dollari) / 1e6, 1), s in attive))
    el = pd.DataFrame(R, columns=["segnale", "entrata", "luce", "lato", "simbolo", "cik", "sic", "punteggio", "bilancio", "deposito", "scambi_milioni", "attiva_oggi"])
    el.to_csv(QUI / "elenco_mensile.csv", index=False)

    ris, dett, serie = {}, {}, {}
    for v, kw in VERSIONI.items():
        serie[v], dett[v] = corri(W, T, S, acceso, dettagli=True, **kw)
    r0 = serie["V1"]
    vault.controlla_serie(r0, prova=249)
    sp = calendario()
    spy = sp["Adj Close"].pct_change()
    spy.iloc[0] = sp["Adj Close"].iloc[0] / (sp.Open.iloc[0] * sp["Adj Close"].iloc[0] / sp.Close.iloc[0]) - 1
    contanti = contanti_giornalieri(spy.index)
    info = {"V1 prestito zero": corri(W, T, S, acceso, prestito=0.0), "V1 senza uscite dalla borsa": corri(W, T, scelte(p, no, attive, True), acceso),
            "V1 debito compensato": corri(W, T, S, acceso, compensato=True)}
    tab = {k: riassunto(x) for k, x in {"SPY": spy, **serie, **info}.items()}
    pd.DataFrame(tab).T.to_csv(QUI / "tabella.csv")
    pd.DataFrame({"SPY": spy, "contanti": contanti, **serie, **info}).to_csv(QUI / "serie_giornaliere.csv.gz")
    anni = pd.DataFrame({k: x.groupby(x.index.year).apply(lambda y: (1 + y).prod() - 1) for k, x in {"SPY": spy, **serie, "contanti": contanti, **info}.items()})
    anni.to_csv(QUI / "per_anno.csv")

    # 1: criterio sullo SPY
    ris["criterio1"] = bool(tab["V1"]["totale"] > tab["SPY"]["totale"] and tab["V1"]["discesa"] >= tab["SPY"]["discesa"])
    # 2 e 4
    sh_v = [E.sharpe(x - contanti) for x in serie.values()]
    sh_d = [E.sharpe(x - spy) for x in serie.values()]
    esami = {}
    for v, x in serie.items():
        a = E.esame(x, spy, contanti=contanti, sharpe_versioni=sh_v, n_versioni=3)
        d = E.esame(x - spy, sharpe_versioni=sh_d, n_versioni=3)
        g = giudizio(a)
        iv, m, n = a["in_vigore"], a["misure"], len(x)
        ne = min(iv["giorni_efficaci"], n)
        veri = dict(giorni=n, giorni_efficaci_esame=iv["giorni_efficaci"], t=m["sharpe"] * np.sqrt(ne / 252),
                    prob_sharpe_sopra_spy=E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=a["confronto_spy"]["misure"]["sharpe"]),
                    prob_strategia_scontata=a["esame"]["sconto"]["probabilita"], prob_differenza_scontata=d["esame"]["sconto"]["probabilita"])
        comp = fuori_interessi_composto(x, contanti)
        esami[v] = dict(scritta=g["scritta"], motivi=g["motivi"], anni_in_perdita=g["anni_in_perdita"], t_robusto=iv["t_robusto"], sharpe_oltre=m["sharpe"],
                        prob_sharpe_sopra_spy=a["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza_scontata=d["esame"]["sconto"]["probabilita"],
                        prob_strategia_scontata=a["esame"]["sconto"]["probabilita"], giorni_veri=veri,
                        anni_in_perdita_composti=[k for k, y in comp.items() if y <= 0], oltre_interessi_composto=comp)
    ris["esami"] = esami
    # senza il 2020
    senza = {k: riassunto(x[x.index.year != 2020]) for k, x in {"SPY": spy, **serie}.items()}
    ris["senza_2020"] = senza
    # 3: rimescolato
    passati, tot = 0, []
    base = p.dropna(subset=["punteggio"])
    for k in range(100):
        rng = np.random.default_rng(249000 + k)
        x = base.copy()
        x["punteggio"] = x.groupby("g").punteggio.transform(lambda y: rng.permutation(y.to_numpy()))
        r = riassunto(corri(W, T, scelte(x, no, attive), acceso))
        ok = r["totale"] > tab["SPY"]["totale"] and r["discesa"] >= tab["SPY"]["discesa"]
        passati += ok
        tot.append((249000 + k, r["totale"], r["discesa"], r["sharpe"], bool(ok)))
    mes = pd.DataFrame(tot, columns=["seme", "totale", "discesa", "sharpe", "passa"])
    mes.to_csv(QUI / "rimescolati.csv", index=False)
    ris["rimescolati"] = dict(passano=int(passati), su=100, mediana_totale=float(mes.totale.median()), massimo_totale=float(mes.totale.max()),
                              quanti_sotto_v1=int((mes.totale < tab["V1"]["totale"]).sum()))
    ris["conti"] = dett
    # settori dei corti e dei lunghi nei mesi accesi
    def settore(s):
        if not np.isfinite(s):
            return "non noto"
        h = int(s // 100)
        for a, b, nome in ((1, 9, "agricoltura"), (10, 14, "miniere e petrolio"), (15, 17, "costruzioni"), (20, 39, "industria"), (40, 48, "trasporti e telecomunicazioni"), (50, 51, "ingrosso"), (52, 59, "dettaglio"), (70, 89, "servizi"), (90, 99, "altro")):
            if a <= h <= b:
                return nome
        return "altro"

    on = el[el.luce]
    ris["settori"] = {lato: (x.sic.map(settore).value_counts(normalize=True).round(3).to_dict()) for lato, x in on.groupby("lato")}
    ris["due_cifre_corti"] = (on[on.lato == "corto"].sic // 100).value_counts(normalize=True).head(5).round(3).to_dict()
    ris["corti_usciti_dalla_borsa"] = float((~el[el.lato == "corto"].attiva_oggi).mean())
    ris["prezzo_corti_non_aperti"] = None
    ris["punteggi_oltre_1_fra_i_corti"] = int((el[el.lato == "corto"].punteggio > 1).sum())
    ris["mesi_accesi_negoziati"] = int(sum(acceso[g] for g in S))
    ris["mesi_negoziabili"] = len(S)
    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=float))

    # registro delle versioni (sola aggiunta)
    ora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    righe = []
    for v, x in {**serie, **info}.items():
        t = tab[v]
        e = esami.get(v)
        righe.append(dict(ora_utc=ora, prova=249, versione=v, tipo="versione" if v in serie else "informazione", parametri=json.dumps(VERSIONI.get(v, {"base": "V1"})), giorni=len(x),
                          rendimento_annuo=round(t["annuo"], 5), totale=round(t["totale"], 5), discesa=round(t["discesa"], 5), sharpe=round(t["sharpe"], 3),
                          esito=e["scritta"] if e else "solo informazione"))
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    for k, t in tab.items():
        print(f"{k:28s} annuo {t['annuo']*100:6.2f}% totale {t['totale']*100:7.1f}% discesa {t['discesa']*100:6.1f}% sharpe {t['sharpe']:.2f}")
    e = esami["V1"]
    print("criterio1", ris["criterio1"], "| prob", round(e["prob_sharpe_sopra_spy"], 3), round(e["prob_differenza_scontata"], 3), "| rimescolati", passati, "|", e["scritta"])


if __name__ == "__main__":
    {"richieste": richieste, "corri": principale}[sys.argv[1]]()
