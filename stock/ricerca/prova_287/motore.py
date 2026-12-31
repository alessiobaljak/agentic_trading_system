"""Prova 287: il conto giorno per giorno e la lettura scritta prima. Uso: python3 -m stock.ricerca.prova_287.motore [prova]
Spese: AMBIGUITA.md. Solo dati fino al 31/12/2024. Con `prova` non scrive registro né file, stampa solo i controlli meccanici (nessun rendimento)."""
import datetime as dt, glob, hashlib, json, math, sys, warnings
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as SC, contanti, giudizio
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_287 import prepara as P

QUI, DATI, D = P.QUI, P.DATI, P.D
CONTO, CAP, SEME, GIRI = 10_000.0, 0.04, 287, 500
SEC_TASSA, FINRA_A, FINRA_MAX, ASTA = 20.60e-6, 0.000166, 8.30, 0.0043
DEBITO, PRESTITO = 0.0675, 0.03
VERSIONI = {"V1": dict(lato=0.5, base=1.0, comprate=True), "V2": dict(lato=1.0, base=0.0, comprate=True), "V3": dict(lato=0.5, base=1.0, comprate=False)}


class Dati:
    def __init__(self):
        self.cal = cal = P.calendario()
        Z = pd.read_parquet(D / "eventi.parquet").reset_index(drop=True)
        B = SC.barre(["col", "simbolo", "data", "o_a", "c_a", "c_r"])
        B = B[B.col.isin(set(Z.col))]
        T = {k: B.pivot(index="data", columns="col", values=k).reindex(cal) for k in ("o_a", "c_a", "c_r")}
        nome = B.groupby("col").simbolo.first()
        Rr = pd.read_csv(ELENCO, keep_default_na=False)
        colonne = {}
        for s, g in Rr[["simbolo", "giorno"]].itertuples(index=False):
            g = pd.Timestamp(g)
            if g not in cal: continue
            for c in nome.index[nome == {"UTX": "RTX"}.get(s, s)]:
                if T["c_r"].at[g, c] > 0: colonne.setdefault(s, c)
        if colonne:
            cc = pd.DataFrame({s: T["c_a"][c] for s, c in colonne.items()}); oo = pd.DataFrame({s: T["o_a"][c] for s, c in colonne.items()})
            cc2, _ = correggi(cc, oo)
            for s, c in colonne.items(): T["c_a"][c] = cc2[s]
        cols = T["c_a"].columns
        ix = {c: k for k, c in enumerate(cols)}
        c_a, c_r = T["c_a"].to_numpy(float), T["c_r"].to_numpy(float).copy()
        self.presente = ~np.isnan(c_a)
        f = c_a / c_r
        # aste di chiusura: in casa e scaricate
        a = pd.concat([pd.read_parquet(D / "aste_in_casa.parquet")] + [pd.read_parquet(x) for x in sorted(glob.glob(str(D / "aste" / "*.parquet")))], ignore_index=True)
        a["g"] = pd.to_datetime(a.g)
        a = a[(a.ch > 0) & (a.g <= P.FINE)].drop_duplicates(["sim", "g"])
        x = nome.rename("sim").reset_index().merge(a[["sim", "g", "ch"]], on="sim")
        i = cal.get_indexer(x.g); j = x.col.map(ix).to_numpy()
        ok = i >= 0
        i, j, ch = i[ok], j[ok], x.ch.to_numpy(float)[ok]
        vicino = np.abs(ch / c_r[i, j] - 1) <= 0.05
        self.aste_scartate = int(((~vicino) & ~np.isnan(c_r[i, j])).sum())
        self.asta = np.zeros(c_r.shape, bool)
        c_r[i[vicino], j[vicino]] = ch[vicino]
        self.asta[i[vicino], j[vicino]] = True
        self.pr = pd.DataFrame(c_r).ffill().to_numpy()
        self.pa = pd.DataFrame(c_r * f).ffill().to_numpy()
        spy = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date").reindex(cal)
        self.spy_a, self.spy_c = spy["Adj Close"].to_numpy(float), spy["Close"].to_numpy(float)
        self.i0 = int(cal.searchsorted(pd.Timestamp("2016-12-30")))
        assert cal[self.i0] == pd.Timestamp("2016-12-30")
        self.giorni = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
        Z["j"] = Z.col.map(ix)
        self.Z = Z


def candidati(Z, basso, alto, comprate):
    """Righe (j, entra, esce, lato) con lato +1 comprata, -1 venduta."""
    R = [Z[basso][["j", "iT", "iesce", "col", "simbolo", "T", "z"]].assign(lato=-1)]
    if comprate: R.append(Z[alto][["j", "iT", "iesce", "col", "simbolo", "T", "z"]].assign(lato=1))
    x = pd.concat(R)
    x["entra"] = x.iT - 3
    return x.sort_values(["entra", "j"]).reset_index(drop=True)


def simula(X, cand, lato, base, comprate, prestito=PRESTITO, scarto=0.0, scarto_spy=0.0, compensa=False):
    n = len(X.cal)
    cand = cand[cand.entra > X.i0].reset_index(drop=True)
    j, entra, esce, sg = (cand[k].to_numpy() for k in ("j", "entra", "iesce", "lato"))
    m = len(cand)
    q = np.zeros(m)          # quote vere (positive)
    u = np.zeros(m)          # unità a prezzo corretto
    pnl = np.zeros(m); aperta_mai = np.zeros(m, bool)
    esce = esce.copy()
    da = np.searchsorted(entra, np.arange(n + 1))
    attivi = np.zeros(0, int)
    eq = np.full(n, np.nan)
    E0 = CONTO
    c = dict(commissioni=0.0, tasse=0.0, scarto=0.0, prestito=0.0, debito=0.0, pnl_comprate=0.0, pnl_vendute=0.0, pnl_spy=0.0, ammessi=0, corti_ammessi=0, non_apribili=0,
             senza_barra=0, doppi=0, forzate=0, margine_min=9.0, leva_max=0.0, somma_b=0, somma_a=0, max_b=0, max_a=0, lato_b=0.0, lato_a=0.0, scambi=0, scambi_asta=0, uscite_tardi=0)

    def spese(delta, prezzo, sc):
        """delta: quote con segno (negativo = vendita)."""
        d = np.abs(delta); v = d * prezzo
        com = d * ASTA
        tas = np.where(delta < 0, v * SEC_TASSA + np.minimum(d * FINRA_A, FINRA_MAX), 0.0)
        return com, tas, v * sc

    def paga(com, tas, sc):
        c["commissioni"] += float(np.sum(com)); c["tasse"] += float(np.sum(tas)); c["scarto"] += float(np.sum(sc))
        return float(np.sum(com) + np.sum(tas) + np.sum(sc))

    spy = base * E0 / X.spy_c[X.i0]     # quote di SPY con segno, a prezzo non corretto
    spy_v = base * E0                    # valore di SPY
    E0 -= paga(*spese(np.array([spy]), X.spy_c[X.i0], scarto_spy)) if spy else 0.0
    eq[X.i0] = E0
    for t in range(X.i0 + 1, n):
        E_ieri = eq[t - 1]
        g = X.giorni[t]
        a = attivi
        v_ieri = u[a] * X.pa[t - 1, j[a]]
        corte_ieri = v_ieri[sg[a] < 0].sum() + max(-spy_v, 0.0)
        lunghe_ieri = v_ieri[sg[a] > 0].sum() + max(spy_v, 0.0)
        debito = DEBITO / 360 * g * max(0.0, lunghe_ieri - E_ieri - (corte_ieri if compensa else 0.0))
        nolo = prestito / 360 * g * corte_ieri
        guad = sg[a] * u[a] * (X.pa[t, j[a]] - X.pa[t - 1, j[a]])
        pnl[a] += guad
        r = X.spy_a[t] / X.spy_a[t - 1] - 1
        g_spy = spy_v * r
        spy_v += g_spy
        E = E_ieri + guad.sum() + g_spy - debito - nolo
        c["debito"] += debito; c["prestito"] += nolo
        c["pnl_comprate"] += guad[sg[a] > 0].sum(); c["pnl_vendute"] += guad[sg[a] < 0].sum(); c["pnl_spy"] += g_spy
        pr, pa = X.pr[t], X.pa[t]
        barra = X.presente[t]
        # margine, prima degli ordini
        v = u[a] * pa[j[a]]
        corte = sg[a] < 0
        req_corte = np.where(pr[j[a]] >= 5, np.maximum(5.0 * q[a], 0.30 * v), np.maximum(2.5 * q[a], v))
        req = 0.30 * abs(spy_v) + 0.25 * v[~corte].sum() + req_corte[corte & (q[a] > 0)].sum()
        if req > 0: c["margine_min"] = min(c["margine_min"], E / req)
        if E < req:
            c["forzate"] += int((q[a] > 0).sum()); esce[a] = t
        # uscite e entrate
        fine = (esce[a] <= t) & (barra[j[a]] | (t >= n - 1) | ~X.presente[t:t + 30, j[a]].any(axis=0))
        c["uscite_tardi"] += int(((esce[a] < t) & fine).sum())
        nuovi = np.arange(da[t], da[t + 1])
        if len(nuovi):
            ha = barra[j[nuovi]]
            c["senza_barra"] += int((~ha).sum()); nuovi = nuovi[ha]
            occupate = set(j[a[~fine]].tolist())
            tieni = []
            for k in nuovi:
                if j[k] in occupate: c["doppi"] += 1
                else: occupate.add(j[k]); tieni.append(k)
            nuovi = np.array(tieni, int)
        resta = np.r_[a[~fine], nuovi]
        nuovo = np.r_[np.zeros(len(a) - fine.sum(), bool), np.ones(len(nuovi), bool)]
        # pesi e quote
        nb, na = int((sg[resta] < 0).sum()), int((sg[resta] > 0).sum())
        w = np.where(sg[resta] < 0, min(CAP, lato / nb) if nb else 0.0, min(CAP, lato / na) if na else 0.0)
        prima = X.pr[t - 1, j[resta]]
        prima = np.where(np.isnan(prima), pr[j[resta]], prima)
        voglio = w * E_ieri / prima
        voglio = np.where(sg[resta] < 0, np.floor(voglio), voglio)
        ha_quote = q[resta] > 0
        c["ammessi"] += len(nuovi); c["corti_ammessi"] += int((sg[nuovi] < 0).sum()) if len(nuovi) else 0
        c["non_apribili"] += int((nuovo & (voglio < 1) & (sg[resta] < 0)).sum())
        aperta_mai[resta[nuovo & (voglio > 0)]] = True
        voglio = np.where(aperta_mai[resta], voglio, 0.0)
        # posizioni attuali in quote di oggi
        ora = np.where(ha_quote, u[resta] * pa[j[resta]] / pr[j[resta]], 0.0)
        ora = np.where(sg[resta] < 0, np.round(ora), ora)
        voglio = np.where(barra[j[resta]], voglio, ora)
        delta = sg[resta] * (voglio - ora)           # positivo = acquisto
        delta = np.where(np.abs(delta) < 1e-9, 0.0, delta)
        costo = 0.0
        if len(resta):
            com, tas, sc = spese(delta, pr[j[resta]], scarto)
            costo += paga(com, tas, sc); pnl[resta] -= com + tas + sc
            muovi = delta != 0
            c["scambi"] += int(muovi.sum()); c["scambi_asta"] += int((muovi & X.asta[t, j[resta]]).sum())
        # chiusure
        usc = a[fine]
        if len(usc):
            px = pr[j[usc]]
            fuori = np.where(q[usc] > 0, u[usc] * pa[j[usc]] / px, 0.0)
            com, tas, sc = spese(-sg[usc] * fuori, px, scarto)
            costo += paga(com, tas, sc); pnl[usc] -= com + tas + sc
            muovi = fuori > 0
            c["scambi"] += int(muovi.sum()); c["scambi_asta"] += int((muovi & X.asta[t, j[usc]]).sum())
            q[usc] = 0; u[usc] = 0
        q[resta] = voglio
        u[resta] = np.where(voglio > 0, voglio * pr[j[resta]] / np.where(voglio > 0, pa[j[resta]], 1.0), 0.0)
        attivi = resta
        E -= costo
        # SPY
        v = u[resta] * np.where(q[resta] > 0, pa[j[resta]], 0.0)
        L, S = v[sg[resta] > 0].sum(), v[sg[resta] < 0].sum()
        voluto = base * E + S - L
        quote = voluto / X.spy_c[t]
        if voluto < 0: quote = -np.floor(-quote)
        ora_spy = spy_v / X.spy_c[t]
        com, tas, sc = spese(np.array([quote - ora_spy]), X.spy_c[t], scarto_spy)
        E -= paga(com, tas, sc)
        spy_v = quote * X.spy_c[t]
        assert E > 0
        eq[t] = E
        c["leva_max"] = max(c["leva_max"], (L + S + abs(spy_v)) / E)
        nbq, naq = int(((sg[resta] < 0) & (q[resta] > 0)).sum()), int(((sg[resta] > 0) & (q[resta] > 0)).sum())
        c["somma_b"] += nbq; c["somma_a"] += naq; c["max_b"] = max(c["max_b"], nbq); c["max_a"] = max(c["max_a"], naq)
        c["lato_b"] += S / E; c["lato_a"] += L / E
    s = pd.Series(eq[X.i0:], index=X.cal[X.i0:])
    r = s.pct_change().iloc[1:]
    r.iloc[0] = s.iloc[1] / CONTO - 1
    N = n - X.i0 - 1
    for k in ("somma_b", "somma_a", "lato_b", "lato_a"): c[k] /= N
    c["operazioni"] = int(aperta_mai.sum()); c["operazioni_vendite"] = int((aperta_mai & (sg < 0)).sum())
    c["spese_totali"] = c["commissioni"] + c["tasse"] + c["scarto"] + c["prestito"] + c["debito"]
    c["finale"] = float(eq[-1])
    ops = cand[aperta_mai].assign(guadagno=pnl[aperta_mai])
    return r, ops, c


def discesa(r):
    e = np.concatenate([[1.0], np.cumprod(1 + r.to_numpy())])
    return float((e / np.maximum.accumulate(e) - 1).min())


def totale(r):
    return float((1 + r).prod() - 1)


def rimescola(Z, rng):
    z = Z.z.to_numpy().copy()
    for idx in Z.groupby(Z.sig.dt.to_period("M")).indices.values():
        z[idx] = z[rng.permutation(idx)]
    return z <= Z.lim_basso.to_numpy(), z >= Z.lim_alto.to_numpy()


def evento_medio(X, cand):
    """Informazione: rendimento lordo dall'entrata all'uscita meno SPY, per lato."""
    c = cand[(cand.entra > X.i0) & X.presente[cand.entra, cand.j]]
    r = X.pa[c.iesce, c.j] / X.pa[c.entra, c.j] - 1 - (X.spy_a[c.iesce] / X.spy_a[c.entra] - 1)
    d = pd.DataFrame(dict(lato=c.lato.to_numpy(), anno=c["T"].dt.year.to_numpy(), r=r)).dropna()
    out = {("venduti" if k < 0 else "comprati"): dict(n=len(x), media=float(x.r.mean()), mediana=float(x.r.median())) for k, x in d.groupby("lato")}
    p = d.groupby(["anno", "lato"]).r.mean().unstack()
    out["per_anno_comprati_meno_venduti"] = {int(a): float(v) for a, v in (p[1] - p[-1]).items()}
    return out


def main(solo_prova=False):
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    X = Dati()
    Z = X.Z
    cand = {k: candidati(Z, Z.basso, Z.alto, p["comprate"]) for k, p in VERSIONI.items()}
    if solo_prova:
        r, ops, c = simula(X, cand["V1"], **VERSIONI["V1"])
        print({k: round(v, 2) for k, v in c.items() if k not in ("finale", "pnl_comprate", "pnl_vendute", "pnl_spy")}, "aste scartate", X.aste_scartate)
        return
    info = {"V1_prestito_zero": dict(prestito=0.0), "V1_scarto_005": dict(scarto=0.0005, scarto_spy=0.0002), "V1_debito_compensato": dict(compensa=True)}
    ris = {k: simula(X, cand[k], **p) for k, p in VERSIONI.items()}
    for k, p in info.items():
        ris[k] = simula(X, cand["V1"], **VERSIONI["V1"], **p)
    idx = ris["V1"][0].index
    spy = pd.Series(X.spy_a, index=X.cal).pct_change().reindex(idx)
    cc = contanti.contanti_giornalieri(idx)
    serie = pd.DataFrame({k: v[0] for k, v in ris.items()}).assign(SPY=spy, contanti=cc)
    controlla_serie(serie)
    serie.to_csv(QUI / "serie_giornaliere.csv", index_label="data")
    ris["V1"][1].drop(columns=["j"]).to_csv(QUI / "operazioni_V1.csv", index=False)

    sh = [E.sharpe(ris[k][0] - cc) for k in VERSIONI]
    shd = [E.sharpe(ris[k][0] - spy) for k in VERSIONI]
    out = {"aste_scartate": X.aste_scartate, "candidati": {k: len(v) for k, v in cand.items()}}
    for nome, (r, ops, conta) in ris.items():
        es = E.esame(r, confronto=spy, contanti=cc, sharpe_versioni=sh, n_versioni=3)
        g = giudizio.giudizio(es)
        d = E.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        n = len(r)
        iv = es["in_vigore"]; ne = min(iv["giorni_efficaci"], n); m = es["misure"]
        dm = d["misure"]; dne = min(d["in_vigore"]["giorni_efficaci"], n)
        cap = dict(giorni=n, efficaci=iv["giorni_efficaci"], usati=ne, t=m["sharpe"] * math.sqrt(ne / 252),
                   prob_spy=E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=es["confronto_spy"]["misure"]["sharpe"]),
                   prob_sconto=es["esame"]["sconto"]["probabilita"], differenza_efficaci=d["in_vigore"]["giorni_efficaci"],
                   differenza_senza_sconto=E.prob_non_fortuna(dm["sharpe"], dne, dm["asimmetria"], dm["curtosi"]))
        anni = {}
        for a, x in r.groupby(r.index.year):
            anni[int(a)] = dict(strategia=totale(x), spy=totale(spy[x.index]), contanti=totale(cc[x.index]), oltre_somma=es["per_anno"][int(a)], oltre_composto=es["per_anno_composto"][int(a)])
        out[nome] = dict(totale=totale(r), annuo=float((1 + totale(r)) ** (252 / n) - 1), discesa=discesa(r), sharpe=E.sharpe(r), sharpe_oltre=m["sharpe"],
                         spy_totale=totale(spy), spy_annuo=float((1 + totale(spy)) ** (252 / n) - 1), spy_discesa=discesa(spy), spy_sharpe=E.sharpe(spy),
                         prob_batte_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"], differenza_sharpe=dm["sharpe"], differenza_prob_sconto=d["esame"]["sconto"]["probabilita"],
                         t=iv["t_robusto"], prob_sconto=es["esame"]["sconto"]["probabilita"], giudizio=g, con_tetto=cap,
                         anni_persi_composto=[a for a, v in anni.items() if not v["oltre_composto"] > 0],
                         anni_persi_conto=[a for a, v in anni.items() if not (1 + v["strategia"]) > (1 + v["contanti"])],
                         anni=anni, conta=conta, in_guadagno=float((ops.guadagno > 0).mean()))
    out["evento_medio"] = evento_medio(X, cand["V1"])

    R = []
    for k in range(GIRI):
        b, a = rimescola(Z, np.random.default_rng(SEME + k))
        r, ops, conta = simula(X, candidati(Z, b, a, True), **VERSIONI["V1"])
        R.append(dict(giro=k, seme=SEME + k, totale=totale(r), discesa=discesa(r), operazioni=conta["operazioni"], passa=totale(r) > totale(spy) and discesa(r) >= discesa(spy)))
    R = pd.DataFrame(R)
    R.to_csv(QUI / "rimescolato.csv", index=False)
    out["rimescolato"] = dict(passano=int(R.passa.sum()), giri=len(R), totale_mediano=float(R.totale.median()), totale_massimo=float(R.totale.max()),
                              discesa_mediana=float(R.discesa.median()), quanti_sotto_V1=int((R.totale < out["V1"]["totale"]).sum()))
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    ora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    righe = []
    for nome in ris:
        p = dict(VERSIONI[nome[:2]], tetto=CAP, conto=CONTO, **info.get(nome, {}))
        js = json.dumps(p, sort_keys=True)
        o = out[nome]
        righe.append(dict(ora_utc=ora, prova=287, variante=nome, parametri=js, impronta=hashlib.sha256(js.encode()).hexdigest()[:12], scala="giorno (aste)", commit="non letto", seme=SEME,
                          operazioni=o["conta"]["operazioni"], giorni=o["con_tetto"]["giorni"], totale=round(o["totale"], 4), discesa=round(o["discesa"], 4), sharpe=round(o["sharpe"], 3),
                          spy_totale=round(o["spy_totale"], 4), prob_batte_spy=round(o["prob_batte_spy"], 3), esito=o["giudizio"]["scritta"],
                          note="solo informazione" if nome in info else ("decide" if nome == "V1" else "accanto")))
    pd.DataFrame(righe).to_csv(f, mode="a", header=nuovo, index=False)
    for nome in ris:
        o = out[nome]
        print(f"{nome}: anno {o['annuo']:.3f}/{o['spy_annuo']:.3f} DD {o['discesa']:.3f}/{o['spy_discesa']:.3f} Sh {o['sharpe']:.2f}/{o['spy_sharpe']:.2f} p_spy {o['prob_batte_spy']:.3f} p_diff {o['differenza_prob_sconto']:.3f} t {o['t']:.2f} op {o['conta']['operazioni']}")
    print("V1", out["V1"]["giudizio"]["scritta"])
    print("rimescolato", out["rimescolato"])


if __name__ == "__main__":
    main(len(sys.argv) > 1)
