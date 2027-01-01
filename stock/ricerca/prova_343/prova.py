"""Prova 343 (regole: REGOLE.md, letture: AMBIGUITA.md). Prima le barre: dati/p343/tmp/scarica.py oppure scarica.py qui accanto.
Uso: python3 -m stock.ricerca.prova_343.prova volume     (controllo dei dati, nessun rendimento)
     python3 -m stock.ricerca.prova_343.prova conto      (versioni, esame, segnale rimescolato; registra in varianti.csv)"""
import csv, json, math, sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati" / "p343"
SCARTO, ASTA, SEC, FINRA, PRESTITO, CONTO = 0.0005, 0.0043, 20.60e-6, 0.000166, 0.03, 10000.0
SEME, GIRI = 343, 100


def carica():
    yh = pd.read_csv(QUI.parent / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    yh = vault.taglia(yh)
    spy = yh.pct_change()["2016-01-01":]
    M, A = {}, {}
    for s in ("USO", "UCO", "SCO"):
        d = pd.concat([pd.read_parquet(DATI / f"min_{s}_{a}.parquet") for a in range(2016, 2025)])
        M[s] = {g: x.set_index("m") for g, x in d.groupby("g")}
        a = pd.read_parquet(DATI / f"aste_{s}.parquet").drop_duplicates("g", keep="last")
        t = pd.to_datetime(a["t"], utc=True, format="ISO8601").dt.tz_convert("America/New_York")
        A[s] = {g: (p, h) for g, p, h in zip(a["g"], a["p"], t.dt.hour)}
    return spy, M, A


def giorni_scelti(sedute):
    feste = set(USFederalHolidayCalendar().holidays("2015-12-01", "2024-12-31"))
    out = []
    for g in sedute:
        if g.weekday() == 2 and not any((g - pd.Timedelta(days=k)) in feste for k in (0, 1, 2)):
            out.append(g)
    return out


def volume(M, scelti):
    su, manca, no = 0, 0, []
    for g in scelti:
        d = M["USO"].get(str(g.date()))
        if d is None:
            manca += 1; continue
        a = d.loc[(d.index >= 630) & (d.index < 660), "v"].sum(); b = d.loc[(d.index >= 600) & (d.index < 630), "v"].sum()
        if a > b: su += 1
        else: no.append(str(g.date()))
    return su, len(scelti) - manca, manca, no


def segnale(M, g):
    d = M["USO"].get(g)
    if d is None or 630 not in d.index or 659 not in d.index:
        return None
    return float(d.at[659, "c"] / d.at[630, "o"] - 1)


def corta(A, g):
    return g in A["USO"] and A["USO"][g][1] < 15


def divieto201(M, A, sedute, i):
    """Vendita allo scoperto di USO vietata: calo del 10% oggi (fino alle 15:29) o il giorno prima, sulla chiusura precedente."""
    def sotto(j, fino):
        g, p = str(sedute[j].date()), str(sedute[j - 1].date())
        d = M["USO"].get(g)
        if j < 1 or d is None or p not in A["USO"]:
            return False
        return bool(d.loc[d.index < fino, "l"].min() <= 0.9 * A["USO"][p][0])
    return sotto(i, 930) or (i > 1 and sotto(i - 1, 960))


def operazione(M, A, g, sim, verso, E_, prestito=1.0):
    """verso +1 compra, -1 vende allo scoperto. Rende (guadagno in $, spese in $, investito/conto, lordo, uscita senza asta) o None."""
    d = M[sim].get(g)
    if d is None or 930 not in d.index:
        return None
    o = float(d.at[930, "o"]); pe = o * (1 + verso * SCARTO)
    n = math.floor(E_ / pe)
    if n < 1:
        return None
    riserva = g not in A[sim]
    if riserva:
        px0 = float(d["c"].iloc[-1]); px = px0 * (1 - verso * SCARTO); asta = 0.0
    else:
        px0 = px = float(A[sim][g][0]); asta = ASTA * n
    venduto = n * (px if verso > 0 else pe)
    tasse = SEC * venduto + min(FINRA * n, 8.30)
    pr = PRESTITO / 360 * n * pe * prestito if verso < 0 else 0.0
    netto = verso * n * (px - pe) - asta - tasse - pr
    lordo = verso * (px0 / o - 1)
    return netto, verso * n * (px0 - o) - netto, n * pe / E_, lordo, riserva


def corri(spy, M, A, versi, versione, contanti, prestito=1.0, quota=1.0, solo_acquisti=False, interessi=True):
    """versi: {data: +1 / -1}. Rende la serie giornaliera del conto e l'elenco delle operazioni."""
    sedute = list(spy.index); E_ = CONTO; r = np.zeros(len(sedute)); ops = []
    for i, g0 in enumerate(sedute):
        g = str(g0.date()); verso = versi.get(g0); pnl = 0.0
        if verso and not corta(A, g):
            if versione == 2:
                sim, v = "USO", verso
                if v < 0 and (solo_acquisti or divieto201(M, A, sedute, i)):
                    v = 0
            else:
                sim, v = ("UCO" if verso > 0 else "SCO"), 1
            z = operazione(M, A, g, sim, v, E_ * quota, prestito) if v else None
            if z:
                pnl = z[0]
                ops.append(dict(g=g, anno=g0.year, sim=sim, verso=v, netto=z[0] / E_, spese=z[1], spese_q=z[1] / E_, inv=z[2] * quota, lordo=z[3], riserva=z[4]))
        if versione == 3:
            r[i] = spy.iloc[i] + pnl / E_ - (0.0002 if i == 0 else 0.0)
        else:
            r[i] = (contanti.iloc[i] if interessi else 0.0) + pnl / E_
        E_ *= 1 + r[i]
        if E_ <= 0:
            raise RuntimeError("conto sotto zero")
    return pd.Series(r, index=spy.index), pd.DataFrame(ops)


def riassunto(x):
    eq = np.cumprod(1 + x.to_numpy()); m = (1 + x).groupby([x.index.year, x.index.month])
    mesi = m.prod()[m.size() >= 10] - 1
    picco = np.maximum.accumulate(np.maximum(eq, 1.0))
    return dict(totale=float(eq[-1] - 1), annuo=float(eq[-1] ** (252 / len(x)) - 1), discesa=float((eq / picco - 1).min()),
                sharpe=E.sharpe(x), mesi_su_cento=float(100 * (mesi > 0).mean()), finale=float(CONTO * eq[-1]))


def criterio(x, spy):
    a, b = riassunto(x), riassunto(spy)
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def anni(x, spy, c):
    out = {}
    for a, s in x.groupby(x.index.year):
        k = s.index
        out[int(a)] = dict(conto=float((1 + s).prod() - 1), spy=float((1 + spy[k]).prod() - 1), contanti=float((1 + c[k]).prod() - 1),
                           oltre_somma=float((s - c[k]).mean() * 252), oltre_composto=float((1 + s).prod() - (1 + c[k]).prod()))
    return out


def valuta(x, spy, c, sv, sd):
    e = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sv, n_versioni=3)
    g = giudizio(e)
    d = x - spy
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ed = E.esame(d, sharpe_versioni=sd, n_versioni=3)
    iv = e["in_vigore"]; m = e["misure"]; n = min(iv["giorni_efficaci"], len(x))
    sh_spy = e["confronto_spy"]["misure"]["sharpe"]
    an = anni(x, spy, c)
    return dict(riassunto(x), criterio=criterio(x, spy), p_battere=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                p_differenza=ed["esame"]["sconto"]["probabilita"], sharpe_oltre=m["sharpe"], t=iv["t_robusto"],
                p_esame=e["esame"]["sconto"]["probabilita"], giorni=len(x), giorni_eff=iv["giorni_efficaci"],
                t_limitato=m["sharpe"] * math.sqrt(n / 252),
                p_battere_limitato=E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], sh_spy),
                esame=g["scritta"], anni_perdita=g["anni_in_perdita"],
                anni_perdita_composti=[a for a, z in an.items() if z["oltre_composto"] <= 0], anni=an)


def per_ops(o, n_anni=9):
    if not len(o):
        return {}
    return dict(operazioni=len(o), lordo_medio=float(o.lordo.mean()), netto_medio=float(o.netto.mean()), giuste=float((o.lordo > 0).mean()),
                spese_dollari=float(o.spese.sum()), spese_annue=float(o.spese_q.sum() / n_anni), investito=float(o.inv.mean()),
                senza_asta=int(o.riserva.sum()), acquisti=int((o.verso > 0).sum()), vendite=int((o.verso < 0).sum()))


def registra(nome, tipo, s):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    campi = ["ora_utc", "nome", "tipo", "operazioni", "annuo", "discesa", "sharpe", "spese_dollari", "criterio", "p_battere", "p_differenza", "t", "p_esame", "esito"]
    with f.open("a", newline="") as h:
        w = csv.DictWriter(h, campi, extrasaction="ignore")
        if nuovo:
            w.writeheader()
        w.writerow(dict({k: (round(v, 5) if isinstance(v, float) else v) for k, v in s.items()}, ora_utc=f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%M}",
                        nome=nome, tipo=tipo, esito=s.get("esame", s.get("errore", "informazione"))))


def main(cosa):
    spy, M, A = carica()
    sedute = list(spy.index); scelti = giorni_scelti(sedute)
    su, n, manca, no = volume(M, scelti)
    print(f"mercoledi scelti {len(scelti)}; volume 10:30 sopra la mezz'ora prima {su}/{n} = {su/n:.3f}; senza barre {manca}", flush=True)
    print("per anno", pd.Series([g.year for g in scelti]).value_counts().sort_index().to_dict())
    print("primi giorni senza salto", no[:12], "totale", len(no))
    assert su / n >= 0.8, "controllo del volume fallito"
    if cosa != "conto":
        return
    c = contanti_giornalieri(spy.index)
    assert spy.index.max() <= vault.FINE_SVILUPPO and not spy.isna().any()
    sig = {g: segnale(M, str(g.date())) for g in scelti}
    versi = {g: (1 if s > 0 else -1) for g, s in sig.items() if s is not None and s != 0}
    scarti = dict(senza_segnale=sum(s is None for s in sig.values()), segnale_zero=sum(s == 0 for s in sig.values()),
                  giornate_corte=sum(corta(A, str(g.date())) for g in scelti))
    X, O = {}, {}
    for v in (1, 2, 3):
        try:
            X[v], O[v] = corri(spy, M, A, versi, v, c)
        except Exception as ex:
            registra(f"versione {v}", "versione", dict(errore=f"errore: {ex}")); raise
    sv = [E.sharpe(X[v] - c) for v in (1, 2, 3)]; sd = [E.sharpe(X[v] - spy) for v in (1, 2, 3)]
    R = {"scarti": scarti, "volume": [su, n, manca, no], "mercoledi": len(scelti), "spy": dict(riassunto(spy), anni=anni(spy, spy, c), sharpe_oltre=E.sharpe(spy - c))}
    for v in (1, 2, 3):
        o = O[v]; R[f"v{v}"] = dict(valuta(X[v], spy, c, sv, sd), **per_ops(o))
        R[f"v{v}"]["ops_anno"] = {int(a): dict(n=len(g), lordo=float(g.lordo.mean()), netto=float(g.netto.mean()), giuste=float((g.lordo > 0).mean()), spese=float(g.spese.sum())) for a, g in o.groupby("anno")}
        registra(f"versione {v}" + (" (fissata)" if v == 1 else ""), "versione", R[f"v{v}"])
    # segnale rimescolato
    rng = np.random.default_rng(SEME); gg = [pd.Timestamp(x) for x in O[1].g]; vv = np.array([versi[g] for g in gg])
    R["rimescolato"] = {}
    for v in (1,):
        rng = np.random.default_rng(SEME); ann = []; passa = 0
        for _ in range(GIRI):
            x, _o = corri(spy, M, A, dict(zip(gg, rng.permutation(vv).tolist())), v, c)
            ann.append(riassunto(x)["annuo"]); passa += criterio(x, spy)
        R["rimescolato"] = dict(passano=int(passa), giri=GIRI, annuo_medio=float(np.mean(ann)), annuo_95=float(np.quantile(ann, 0.95)), annuo_max=float(max(ann)),
                                sopra_la_vera=int(sum(a >= R["v1"]["annuo"] for a in ann)))
    registra("versione 1 rimescolata, 100 giri", "controllo", dict(esito=0, errore=f"passano {passa} su {GIRI}"))
    # informazioni
    def info(nome, v, vr=versi, **kw):
        x, o = corri(spy, M, A, vr, v, c, **kw)
        R[nome] = dict(valuta(x, spy, c, [E.sharpe(x - c) if i == v - 1 else sv[i] for i in range(3)], [E.sharpe(x - spy) if i == v - 1 else sd[i] for i in range(3)]), **per_ops(o))
        registra(nome, "informazione", {k: w for k, w in R[nome].items() if k != "esame"})
        return x, o
    info("v2 prestito zero", 2, prestito=0.0)
    info("v2 prestito cinque volte", 2, prestito=5.0)
    info("v2 solo acquisti (USO oggi non vendibile)", 2, solo_acquisti=True)
    info("v1 contanti senza interesse", 1, interessi=False)
    info("v2 contanti senza interesse", 2, interessi=False)
    info("v3 con UCO o SCO al 50 per cento", 3, quota=0.5)
    sett = {g - pd.Timedelta(days=2) for g in scelti}
    for nome, giorni in (("giovedi e venerdi senza scorte", (3, 4)), ("solo giovedi", (3,)), ("solo venerdi", (4,))):
        vr = {}
        for g in sedute:
            if g.weekday() in giorni and g - pd.Timedelta(days=g.weekday()) in sett:
                s = segnale(M, str(g.date()))
                if s:
                    vr[g] = 1 if s > 0 else -1
        info(nome, 1, vr=vr)
    (QUI / "esiti.json").write_text(json.dumps(R, indent=1, default=float))
    O[1].to_csv(QUI / "operazioni_v1.csv", index=False)
    for k in ("spy", "v1", "v2", "v3"):
        z = R[k]
        print(k, f"annuo {z['annuo']:.4f} discesa {z['discesa']:.3f} sharpe {z['sharpe']:.2f} mesi {z['mesi_su_cento']:.0f}", z.get("esame", ""))
    print("rimescolato", R["rimescolato"])


if __name__ == "__main__":
    main(sys.argv[1])
