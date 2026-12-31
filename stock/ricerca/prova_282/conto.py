"""Prova 282: conti delle versioni A, B, C, lettura ed esame, segnale rimescolato. Si lancia solo se i controlli passano.
Uso: python3 -m stock.ricerca.prova_282.conto aste | rendimenti | rimescolato"""
import datetime as dt, hashlib, json, os, sys, time
import numpy as np, pandas as pd
from stock.ricerca.prova_282.comune import *
from stock.ricerca.prova_282.scarica import candidati, pagine, minuti, seduta, RICHIESTE
from stock.ricerca.prova_282.pause import serie_giorno
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, misure, sharpe, prob_non_fortuna
from stock.ricerca.giudizio import giudizio

SCARTO = 0.002
SEC, FINRA, FINRA_MAX, ASTA = 20.60e-6, 0.000166, 8.30, 0.0043
QUOTA, POSTI, CONTO = 0.25, 4, 10000.0


# ---------------------------------------------------------------- aste di chiusura
def scarica_aste(servono, nome):
    """servono: tavola (data, simbolo, c_r). Chiusura d'asta grezza per giorno, con ripresa. Vale se entro il 10% della chiusura giornaliera."""
    f = D / f"{nome}.parquet"
    note = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["data", "simbolo", "asta", "fonte"])
    fatti = set(zip(note.data, note.simbolo))
    nuove = []
    G = list(servono.drop_duplicates(["data", "simbolo"]).groupby("data"))
    t0 = time.time()
    for n, (g, x) in enumerate(G):
        attesi = {s: c for s, c in zip(x.simbolo, x.c_r) if (g, s) not in fatti}
        resta = sorted(attesi)
        for asof in (False, True):
            if not resta:
                break
            par = dict(start=f"{g:%Y-%m-%d}", end=f"{g:%Y-%m-%d}T23:59:00Z", feed="sip")
            if asof:
                par["asof"] = f"{g:%Y-%m-%d}"
            for i in range(0, len(resta), 200):
                for s, r in pagine("auctions", resta[i:i + 200], par, "auctions"):
                    p = scegli([z for z in (r.get("c") or []) if z["t"][:10] == r["d"]])[0]
                    if r["d"] == f"{g:%Y-%m-%d}" and p and s in attesi and abs(p / attesi[s] - 1) <= 0.10:
                        nuove.append((g, s, float(p), "asta")); fatti.add((g, s))
            resta = [s for s in resta if (g, s) not in fatti]
        nuove += [(g, s, float(attesi[s]), "barra") for s in resta]
        if n % 50 == 0 or n == len(G) - 1:
            if nuove:
                note = pd.concat([note, pd.DataFrame(nuove, columns=note.columns)], ignore_index=True) if len(note) else pd.DataFrame(nuove, columns=["data", "simbolo", "asta", "fonte"])
                nuove = []
                note.to_parquet(f, index=False)
            (QUI / "avanzamento_aste.txt").write_text(f"{nome} {n + 1}/{len(G)}, {RICHIESTE[0]} richieste, {round(time.time() - t0)} s\n")
    return note.set_index(["data", "simbolo"])


def eventi():
    d = pd.read_parquet(D / "pause.parquet")
    return d[d.valida & d.e.notna()].copy()


def aste():
    ev = eventi()
    A = scarica_aste(ev[["data", "simbolo", "c_r"]], "aste_eventi")
    q = A.reindex(pd.MultiIndex.from_frame(ev[["data", "simbolo"]])).fonte.value_counts().to_dict()
    print("aste degli eventi:", q)


# ---------------------------------------------------------------- operazioni
def netto(p_in, p_out, q_per_dollaro, nozionale, scarto_in=SCARTO, asta=True, scarto_out=0.0):
    """Rendimento netto di un'operazione da `nozionale` dollari."""
    paga = p_in * (1 + scarto_in)
    q = nozionale / paga
    incasso = q * p_out * (1 - (0.0 if asta else scarto_out))
    spese = SEC * incasso + min(FINRA * q, FINRA_MAX) + (ASTA * q if asta else 0.0)
    return (incasso - spese) / nozionale - 1


def scegli_operazioni(ev, versione):
    """Ordine di arrivo, a pari minuto il più scambiato; al massimo 4 insieme."""
    prese = []
    saltate = 0
    for g, x in ev.sort_values(["data", "e", "posto"]).groupby("data", sort=True):
        aperte = []
        for r in x.itertuples():
            occupati = len([m for m in aperte if versione != "C" or m > r.e])
            if occupati >= POSTI:
                saltate += 1
                continue
            aperte.append(r.m_c)
            prese.append(r.Index)
    return ev.loc[prese], saltate


def serie(ev, versione, K, base, contanti, scarto=SCARTO):
    """Serie giornaliera del conto. base: rendimento totale dello SPY. Rende (x, operazioni, conto pieno, quote che non si aprono)."""
    op, saltate = scegli_operazioni(ev, versione)
    op = op.copy()
    per_giorno = {g: x for g, x in op.groupby("data")}
    E, x, netti, zero = CONTO, [], {}, 0
    for i, g in enumerate(K):
        r = base[i] if versione == "B" else contanti[i]
        if versione == "B" and i == 0:
            r -= 0.0002
        if g in per_giorno:
            for o in per_giorno[g].itertuples():
                n = QUOTA * E
                if versione == "C":
                    v = netto(o.p_in, o.p_c, None, n, scarto, asta=False, scarto_out=SCARTO)
                else:
                    v = netto(o.p_in, o.chiusura, None, n, scarto, asta=True)
                netti[o.Index] = v
                zero += int(n < o.p_in * (1 + scarto))
                r += QUOTA * v
        x.append(r)
        E *= 1 + r
    op["netto"] = pd.Series(netti)
    return pd.Series(x, index=K), op, saltate, zero


def confronto_criterio(x, s):
    """Criterio del proprietario: rende di più e non scende di più."""
    a, b = float(np.prod(1 + x) - 1), float(np.prod(1 + s) - 1)
    da, db = misure(x)["discesa_max"], misure(s)["discesa_max"]
    return dict(totale=a, totale_spy=b, discesa=da, discesa_spy=db, passa=bool(a > b and da >= db))


def base_dati():
    K = sedute()
    primo = pd.read_parquet(D / "universo.parquet", columns=["data"]).data.min()
    s = spy()["Adj Close"].pct_change()
    K = K[K >= primo]
    return K, s.reindex(K), contanti_giornalieri(K)


def margine_b(op, K):
    """Caso peggiore della giornata: tutti i minimi insieme. Conta le giornate in cui il conto scenderebbe sotto il minimo richiesto."""
    s = spy()
    sb = (s.Low / s.Close.shift(1)).to_dict()
    sotto, peggio = 0, 9.9
    for g, x in op.groupby("data"):
        spy_min = sb.get(g, 1.0)
        perdita = sum(QUOTA * (min(o.basso, o.p_in) / (o.p_in * (1 + SCARTO)) - 1) for o in x.itertuples())
        titoli = sum(QUOTA * min(o.basso, o.p_in) / o.p_in for o in x.itertuples())
        conto = spy_min + perdita
        richiesto = 0.30 * spy_min + 0.25 * titoli
        sotto += int(conto < richiesto)
        peggio = min(peggio, conto / richiesto)
    return sotto, peggio


def registra(righe):
    f = QUI / "varianti.csv"
    d = pd.DataFrame(righe)
    if f.exists():
        d = pd.concat([pd.read_csv(f), d], ignore_index=True)
    d.to_csv(f, index=False)


def riga(vid, parametri, n, x, s, esito, note):
    m = misure(x)
    p = json.dumps(parametri, sort_keys=True)
    return dict(ora_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), prova=282, variante=vid, parametri=p, impronta=hashlib.sha256(p.encode()).hexdigest()[:12],
                scala="1 minuto, chiusura in giornata", seme=282, operazioni=n, giorni=len(x), rendimento_totale=round(float(np.prod(1 + x) - 1), 4), annuo=round(m["annuo_composto"], 4),
                discesa_max=round(m["discesa_max"], 4), sharpe_252=round(m["sharpe"], 3), spy_totale=round(float(np.prod(1 + s) - 1), 4), esito=esito, note=note)


def rendimenti():
    ev = eventi()
    A = scarica_aste(ev[["data", "simbolo", "c_r"]], "aste_eventi")
    ch = A.reindex(pd.MultiIndex.from_frame(ev[["data", "simbolo"]]))
    ev["chiusura"], ev["fonte_chiusura"] = ch.asta.to_numpy(), ch.fonte.to_numpy()
    ev = ev.reset_index(drop=True)
    K, s, c = base_dati()
    base, cont = s.to_numpy(), c.to_numpy()
    X, OP, info = {}, {}, {}
    for v in "ABC":
        x, op, saltate, zero = serie(ev, v, K, base, cont)
        X[v], OP[v] = x, op
        info[v] = dict(operazioni=len(op), conto_pieno=saltate, quote_intere_zero=zero, netto_medio=float(op.netto.mean()), netto_mediano=float(op.netto.median()), in_guadagno=float((op.netto > 0).mean()))
    sv = [sharpe(X[v] - c) for v in "ABC"]
    sd = [sharpe(X[v] - s) for v in "ABC"]
    out = {"sedute": len(K), "da": str(K[0].date()), "a": str(K[-1].date()), "eventi": len(ev), "chiusure": ev.fonte_chiusura.value_counts().to_dict(), "versioni": {}}
    for v in "ABC":
        x = X[v]
        r = esame(x, confronto=s, contanti=c, sharpe_versioni=sv, n_versioni=3)
        g = giudizio(r)
        rd = esame(x - s, sharpe_versioni=sd, n_versioni=3)
        e = x - c
        n_cap = min(r["in_vigore"]["giorni_efficaci"], len(x))
        sh = r["misure"]["sharpe"]
        comp = ((1 + x).groupby(K.year).prod() - (1 + c).groupby(K.year).prod())
        anni = pd.DataFrame(dict(versione=(1 + x).groupby(K.year).prod() - 1, spy=(1 + s).groupby(K.year).prod() - 1, contanti=(1 + c).groupby(K.year).prod() - 1,
                                 somma_oltre=e.groupby(K.year).sum()))
        # regola nuova del proprietario: nessun anno in perdita, contato anche col guadagno composto
        negativi = [int(a) for a, z in comp.items() if not z > 0]
        if negativi and not g["anni_in_perdita"]:
            motivi = g["motivi"] + [f"anni in perdita col guadagno composto ({', '.join(map(str, negativi))})"]
            g = dict(g, passa=False, motivi=motivi, scritta="esame intero: no (" + "; ".join(motivi) + ")")
        out["versioni"][v] = dict(
            info[v], criterio=confronto_criterio(x, s), annuo=misure(x)["annuo_composto"], sharpe=sharpe(x), sharpe_oltre=sh,
            t=r["in_vigore"]["t_robusto"], prob=r["in_vigore"]["probabilita"], giorni_efficaci=r["in_vigore"]["giorni_efficaci"],
            prob_sconto=r["esame"]["sconto"]["probabilita"], t_cap=sh * (n_cap / 252) ** 0.5,
            prob_cap=prob_non_fortuna(sh, n_cap, r["misure"]["asimmetria"], r["misure"]["curtosi"]),
            prob_batte_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"],
            prob_batte_spy_cap=prob_non_fortuna(sh, n_cap, r["misure"]["asimmetria"], r["misure"]["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"]),
            sharpe_spy_oltre=r["confronto_spy"]["misure"]["sharpe"],
            prob_differenza=rd["esame"]["sconto"]["probabilita"], giorni_efficaci_differenza=rd["in_vigore"]["giorni_efficaci"],
            esame=g["scritta"], anni_in_perdita=g["anni_in_perdita"], anni_in_perdita_composto=[int(a) for a, z in comp.items() if not z > 0],
            anni=anni.round(4).to_dict("index"))
    a = OP["A"]
    marzo = (a.data >= "2020-03-01") & (a.data <= "2020-03-31")
    xm, _, _, _ = serie(ev[~((ev.data >= "2020-03-01") & (ev.data <= "2020-03-31"))], "A", K, base, cont)
    out["marzo_2020"] = dict(operazioni=int(marzo.sum()), somma_netti=float(a[marzo].netto.sum() * QUOTA), somma_netti_tutti=float(a.netto.sum() * QUOTA),
                             senza_marzo=confronto_criterio(xm, s))
    costi = {}
    for sc in (0.0005, 0.002, 0.005):
        x, op, _, _ = serie(ev, "A", K, base, cont, scarto=sc)
        tutti = np.array([netto(o.p_in, o.chiusura, None, 2500.0, sc) for o in ev.itertuples()])
        costi[f"{sc:.2%}"] = dict(netto_medio_A=float(op.netto.mean()), netto_medio_tutti=float(tutti.mean()), criterio=confronto_criterio(x, s))
    out["costi"] = costi
    out["margine_B"] = dict(zip(("giornate_sotto", "rapporto_peggiore"), margine_b(OP["B"], K)))
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    pd.DataFrame(X).assign(spy=s, contanti=c).to_csv(QUI / "serie_giornaliere.csv")
    for v in "ABC":
        OP[v][["data", "simbolo", "col", "t", "u", "e", "p_in", "p_c", "m_c", "chiusura", "fonte_chiusura", "netto", "uscita_borsa"]].to_csv(QUI / f"operazioni_{v}.csv", index=False)
    R = []
    for v in "ABC":
        z = out["versioni"][v]
        R.append(riga(v, dict(versione=v, quota=QUOTA, posti=POSTI, scarto_in=SCARTO, scarto_out=SCARTO if v == "C" else 0, uscita="60 minuti" if v == "C" else "asta", spy=v == "B"),
                      z["operazioni"], X[v], s, z["esame"], "versione scritta nelle regole"))
    for sc in (0.0005, 0.005):
        x, op, _, _ = serie(ev, "A", K, base, cont, scarto=sc)
        R.append(riga(f"A scarto {sc:.2%}", dict(versione="A", quota=QUOTA, posti=POSTI, scarto_in=sc, uscita="asta"), len(op), x, s, "solo informazione", "fuori dall'esame, scritto nelle regole"))
    registra(R)
    for v in "ABC":
        z = out["versioni"][v]
        k = z["criterio"]
        print(f"{v}: op {z['operazioni']} tot {k['totale']:+.1%} spy {k['totale_spy']:+.1%} disc {k['discesa']:.1%}/{k['discesa_spy']:.1%} Sh {z['sharpe']:.2f} netto {z['netto_medio']:+.3%} pSPY {z['prob_batte_spy']:.2f} pDiff {z['prob_differenza']:.2f} {z['esame']}")


def rimescolato():
    u, _ = candidati()
    A = pd.read_csv(QUI / "operazioni_A.csv", parse_dates=["data"])
    P = pd.read_parquet(D / "pause.parquet")
    con = set(zip(P.data, P.simbolo))
    rng = np.random.default_rng(282)
    U = {g: x[["simbolo", "c_r"]] for g, x in u[u.data.isin(set(A.data))].groupby("data")}
    E = []
    for i, o in enumerate(A.itertuples()):
        x = U[o.data]
        x = x[[(o.data, s) not in con for s in x.simbolo]]
        k = rng.choice(len(x), 130, replace=False)
        E.append(pd.DataFrame(dict(op=i, ordine=np.arange(130), data=o.data, e=int(o.e), simbolo=x.simbolo.to_numpy()[k], c_r=x.c_r.to_numpy()[k])))
    E = pd.concat(E, ignore_index=True)
    dest = D / "rimescolato"
    dest.mkdir(exist_ok=True)
    t0 = time.time()
    n_op = E.op.nunique()
    for i, x in E.groupby("op"):
        f = dest / f"{i:05d}.parquet"
        if f.exists():
            continue
        g, e = x.data.iloc[0], int(x.e.iloc[0])
        base_ = pd.Timestamp(f"{g:%Y-%m-%d}", tz="America/New_York")
        inizio, fine = ((base_ + pd.Timedelta(minutes=z)).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for z in (e, min(e + 10, 959)))
        attesi = dict(zip(x.simbolo, x.c_r))
        resta, R = sorted(attesi), []
        for asof in (False, True):
            d = minuti(g, resta, asof=asof, inizio=inizio, fine=fine)
            if len(d):
                p = d.sort_values("m").groupby("sim").o.first()
                buoni = {s: v for s, v in p.items() if s in attesi and abs(v / attesi[s] - 1) <= 0.30}
                R += list(buoni.items())
                resta = [s for s in resta if s not in buoni]
            if len(attesi) - len(resta) >= 110 or not resta:
                break
        pd.DataFrame(R, columns=["simbolo", "p_in"]).to_parquet(f, index=False)
        if i % 50 == 0 or i == n_op - 1:
            (QUI / "avanzamento_rimescolato.txt").write_text(f"{i + 1}/{n_op} operazioni, {RICHIESTE[0]} richieste, {round(time.time() - t0)} s\n")
    P_ = pd.concat([pd.read_parquet(dest / f"{i:05d}.parquet").assign(op=i) for i in range(n_op)], ignore_index=True)
    E = E.merge(P_, on=["op", "simbolo"]).sort_values(["op", "ordine"])
    E["k"] = E.groupby("op").cumcount()
    conta_ = E.groupby("op").size().reindex(range(n_op)).fillna(0)
    E = E[E.k < 100]
    As = scarica_aste(E[["data", "simbolo", "c_r"]], "aste_rimescolato")
    ch = As.reindex(pd.MultiIndex.from_frame(E[["data", "simbolo"]]))
    E["chiusura"], E["fonte"] = ch.asta.to_numpy(), ch.fonte.to_numpy()
    K, s, c = base_dati()
    passa, tot, medi = 0, [], []
    for k in range(100):
        x = c.copy()
        E0 = CONTO
        # il giro k usa il k-esimo titolo con prezzo (se ce ne sono meno di 100 si ricomincia da capo)
        g_ = E[E.k == (k % np.maximum(E.op.map(conta_).clip(upper=100), 1))]
        v = netto_vettore(g_.p_in.to_numpy(float), g_.chiusura.to_numpy(float))
        agg = pd.Series(QUOTA * v, index=g_.data).groupby(level=0).sum()
        x = x.add(agg.reindex(K).fillna(0.0))
        z = confronto_criterio(x, s)
        passa += z["passa"]
        tot.append(z["totale"])
        medi.append(float(v.mean()))
    out = dict(giri=100, passano=int(passa), totale_mediano=float(np.median(tot)), totale_min=float(np.min(tot)), totale_max=float(np.max(tot)), netto_medio=float(np.mean(medi)),
               netto_medio_max=float(np.max(medi)), operazioni=int(n_op), con_meno_di_100=int((conta_ < 100).sum()), senza_prezzo=int((conta_ == 0).sum()),
               chiusure=E.fonte.value_counts().to_dict())
    (QUI / "rimescolato.json").write_text(json.dumps(out, indent=1))
    registra([riga("segnale rimescolato (mediana di 100 giri)", dict(giri=100, seme=282), int(n_op), c, s, f"{passa} giri su 100 passano il criterio", f"totale mediano {out['totale_mediano']:.4f}; le colonne di rendimento di questa riga sono quelle dei soli contanti")])
    print(out)


def netto_vettore(p_in, p_out, n=2500.0, scarto=SCARTO):
    q = n / (p_in * (1 + scarto))
    incasso = q * p_out
    return (incasso - SEC * incasso - np.minimum(FINRA * q, FINRA_MAX) - ASTA * q) / n - 1


if __name__ == "__main__":
    {"aste": aste, "rendimenti": rendimenti, "rimescolato": rimescolato}[sys.argv[1]]()
    sys.stdout.flush()
    os._exit(0)
