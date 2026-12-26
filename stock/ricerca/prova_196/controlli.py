"""Controllo 1: 50 righe a caso (seme 196), ogni dato rifatto riga per riga dalle fonti tagliate a g-1, con un codice a parte. Controllo 3: copertura e nessuna riga dal 2025.
Uso: python3 -m stock.ricerca.prova_196.controlli"""
import glob
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_196 import dati as P

Q = Path("/home/user/agentic_trading_system/stock/ricerca/prova_196"); DATI = P.DATI; D = P.D


def serie_fonte(sim):
    """Barre corrette e grezze del titolo, rilette dai file."""
    base = sim.split("#")[0]
    d, g = P.barre({base})
    d = d.set_index("ora").sort_index()[["Open", "Close", "Volume"]]
    return d, g.set_index("ora").Craw.sort_index()


def uguale(a, b, tol=2e-3):
    a, b = float(a) if a is not None else np.nan, float(b) if b is not None else np.nan
    if np.isnan(a) or np.isnan(b):
        return bool(np.isnan(a) and np.isnan(b))
    return bool(abs(a - b) <= tol * max(1.0, abs(b)))


def attesi_prezzo(x, s):
    cal = s.index[s.index <= x.g1]
    d, gr = serie_fonte(x.sim)
    d = d[d.index <= x.g1].reindex(cal).astype("float64")
    if "#" in x.sim:
        da = pd.read_csv(D / "pezzi.csv", parse_dates=["da"], keep_default_na=False).set_index("nome").da[x.sim]
        d[d.index < da] = np.nan
    base = x.sim.split("#")[0]
    Ct, Ot = correggi(pd.DataFrame({base: d.Close}), pd.DataFrame({base: d.Open}))
    c0, o, v = Ct[base].to_numpy(), Ot[base].to_numpy(), d.Volume.to_numpy()
    c = pd.Series(c0).ffill(limit=10).to_numpy()
    n = len(c)
    ret = np.full(n, np.nan)
    ret[1:] = c[1:] / c[:-1] - 1
    rs = s.Close.reindex(cal).pct_change().to_numpy()
    E = {}
    for k in (5, 21, 63, 126):
        E[f"r{k}"] = c[-1] / c[-1 - k] - 1 if n > k else np.nan
    E["r252_21"] = c[-22] / c[-253] - 1 if n > 252 else np.nan

    def fin(a, k, minimo):
        a = a[-k:]
        a = a[~np.isnan(a)]
        return a if len(a) >= minimo and n >= minimo else None
    a = fin(ret, 21, 19); E["osc21"] = np.nan if a is None else a.std(ddof=1); E["max21"] = np.nan if a is None else a.max()
    a = fin(ret, 252, 227); E["osc252"] = np.nan if a is None else a.std(ddof=1)
    m = ~np.isnan(ret[-252:])
    E["beta252"] = np.cov(ret[-252:][m], rs[-252:][m], ddof=0)[0, 1] / np.var(rs[-252:][m]) if m.sum() >= 227 else np.nan
    a = fin(c, 252, 227); E["dist_max"] = np.nan if a is None else c[-1] / a.max()
    a = fin(c0 * v, 21, 19); E["scambi"] = np.nan if a is None else np.median(a)
    E["prezzo"] = gr.get(x.g1, np.nan)
    notte = np.full(n, np.nan); notte[1:] = o[1:] / c[:-1] - 1
    a = fin(notte, 252, 227); E["notte252"] = np.nan if a is None else a.mean()
    a = fin(c0 / o - 1, 252, 227); E["giorno252"] = np.nan if a is None else a.mean()
    return E, cal.max()


def attesi_conti(x):
    """I bilanci rifatti dai file trimestrali, solo le righe accettate entro le 16:00 di g-1."""
    E = {k: np.nan for k in ("utile", "patrimonio", "attivita", "azioni", "lordo_attivita", "utile_patrimonio", "accantonamenti", "cresc_attivita", "cresc_azioni", "utile_trim", "giorni_bilancio")}
    if x.cik < 0:
        return E, None
    d = pd.concat([pd.read_parquet(f, filters=[("cik", "=", int(x.cik))]) for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet")))])
    d = d[d.form.str.replace("/A", "").isin(P.MODULI) & (d.accettato <= x.g1 + pd.Timedelta(hours=16))]
    d = d[((d.tag.isin(P.T_AZ)) & (d.uom == "shares")) | (~d.tag.isin(P.T_AZ) & (d.uom == "USD"))]
    d = d[d.period.str.len() == 8]
    if not len(d):
        return E, None
    d = d.sort_values(["accettato", "adsh"], kind="stable")
    ultimo = d.accettato.max()
    E["giorni_bilancio"] = (x.g1 - ultimo.normalize()).days
    if E["giorni_bilancio"] > 400:
        return E, ultimo
    fine = d.period.astype(int).max()
    mese = lambda z: (z // 10000) * 12 + (z // 100) % 100 - 1
    fine = mese(fine)
    V = {(t, m, q): v for t, m, q, v in zip(d.tag, mese(d.ddate.astype(int)), d.qtrs.astype(int), d.value)}

    def primo(tags, m, q):
        return next((V[(t, m, q)] for t in tags if (t, m, q) in V), None)

    def dodici(tags, m):
        for t in tags:
            k = next((k for k in (4, 3, 2, 1) if (t, m, k) in V), 0)
            if k == 4:
                return V[(t, m, 4)]
            if k and (t, m - 12, k) in V and (t, m - 3 * k, 4) in V:
                return V[(t, m - 3 * k, 4)] + V[(t, m, k)] - V[(t, m - 12, k)]
        return None

    def trimestre(t, m):
        if (t, m, 1) in V:
            return V[(t, m, 1)]
        k = next((k for k in (4, 3, 2) if (t, m, k) in V), 0)
        if k and (t, m - 3, k - 1) in V:
            return V[(t, m, k)] - V[(t, m - 3, k - 1)]
        return None
    ut = dodici(P.T_UT, fine); lo = dodici(["GrossProfit"], fine)
    if lo is None:
        r, c = dodici(P.T_RIC, fine), dodici(P.T_COS, fine)
        lo = r - c if r is not None and c is not None else None
    cf = dodici(P.T_CFO, fine); at = primo(["Assets"], fine, 0); at0 = primo(["Assets"], fine - 12, 0); pa = primo(P.T_PAT, fine, 0)
    q = next((q for q in (1, 2, 3, 4) if primo(P.T_AZ, fine, q) is not None), None)
    az = primo(P.T_AZ, fine, q) if q else None; az0 = primo(P.T_AZ, fine - 12, q) if q else None
    dq = next((trimestre(t, fine) - trimestre(t, fine - 12) for t in P.T_UT if trimestre(t, fine) is not None and trimestre(t, fine - 12) is not None), None)
    n = lambda z: np.nan if z is None else z
    E.update(utile=n(ut), patrimonio=n(pa), attivita=n(at), azioni=az if az and az > 0 else np.nan)
    if at and at > 0:
        E["lordo_attivita"] = np.nan if lo is None else lo / at
        E["accantonamenti"] = np.nan if ut is None or cf is None else (ut - cf) / at
        E["cresc_attivita"] = at / at0 - 1 if at0 and at0 > 0 else np.nan
        E["utile_trim"] = np.nan if dq is None else dq / at
    E["utile_patrimonio"] = ut / pa if ut is not None and pa is not None and pa > 0 else np.nan
    E["cresc_azioni"] = az / az0 - 1 if az and az0 and az > 0 and az0 > 0 else np.nan
    return E, ultimo


def main():
    u = pd.read_parquet(D / "tavola.parquet")
    s = P.spy()
    ins = P.leggi_ins()
    campione = u.iloc[np.random.default_rng(196).choice(len(u), 50, replace=False)]
    R, male = [], []
    for x in campione.itertuples():
        Ep, ultima_barra = attesi_prezzo(x, s)
        Ec, accettato = attesi_conti(x)
        assert ultima_barra < x.g
        E = dict(Ep)
        E.update({k: Ec[k] for k in ("utile", "patrimonio", "attivita", "azioni", "lordo_attivita", "utile_patrimonio", "accantonamenti", "cresc_attivita", "cresc_azioni", "utile_trim", "giorni_bilancio")})
        valore = E["azioni"] * x.frazionamento * E["prezzo"]
        assurdo = x.assurdo
        E["utili_valore"] = np.nan if assurdo else E["utile"] / valore
        E["patrimonio_valore"] = np.nan if assurdo else E["patrimonio"] / valore
        if assurdo:
            E["cresc_azioni"] = np.nan
        ult_dep = None
        E["ins_compra"] = E["ins_vende"] = np.nan
        if x.cik >= 0 and x.g1 - pd.Timedelta(days=90) >= pd.Timestamp("2016-07-01"):
            y = ins[(ins.cik == x.cik) & (ins.deposito >= x.g1 - pd.Timedelta(days=90)) & (ins.deposito < x.g1)]
            E["ins_compra"], E["ins_vende"] = y[y.codice == "P"].persona.nunique(), y[y.codice == "S"].persona.nunique()
            ult_dep = y.deposito.max() if len(y) else None
        sedute = s.index[s.index < x.g1]
        base = P.simbolo(x.sim.split("#")[0])
        for k, n, mi in (("scoperto5", 5, 3), ("scoperto21", 21, 15)):
            v = []
            for t in sedute[-n:]:
                f = DATI / "p184" / "finra" / f"{t:%Y%m%d}.parquet"
                if f.exists():
                    z = pd.read_parquet(f); z = z[z.sim == base].q.dropna(); v += z.head(1).tolist()
            E[k] = np.mean(v) if len(v) >= mi else np.nan
        sbagliati = [k for k in P.TUTTE if not uguale(getattr(x, k), E[k])]
        if sbagliati:
            male.append((x.g.date(), x.sim, {k: (float(getattr(x, k)), float(E[k])) for k in sbagliati}))
        R.append(dict(g=x.g.date(), sim=x.sim, cik=x.cik, ultima_barra=ultima_barra.date(), bilancio_accettato=accettato, ultimo_deposito_amministratori=None if ult_dep is None else ult_dep.date(),
                      ultimo_scoperto=sedute[-1].date(), sbagliati=",".join(sbagliati), **{k: E[k] for k in P.TUTTE}))
        for data in (ultima_barra, ult_dep, sedute[-1], None if accettato is None else accettato.normalize()):
            assert data is None or data < x.g, (x.sim, x.g, data)
    pd.DataFrame(R).to_csv(Q / "controllo_50_righe.csv", index=False)
    piena = u[["utile", "patrimonio", "attivita"]].notna().all(axis=1)
    print("controllo 1: righe 50, dati per riga", len(P.TUTTE), "righe con differenze", len(male), "| con società", int((campione.cik >= 0).sum()))
    for m in male[:8]:
        print(m)
    print("controllo 3: copertura conti per anno", piena.groupby(u.g.dt.year).mean().round(3).to_dict())
    print("righe dal 2025:", int((u.g >= "2025-01-01").sum()), "| ultima", u.g.max().date(), "| ultimo bilancio", u.accettato.max(), "| ultimo bersaglio", u.fine_y.max().date())


if __name__ == "__main__":
    main()
