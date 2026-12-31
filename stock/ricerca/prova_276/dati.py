"""Prova 276: prezzi, società, segmenti, universo di fine mese, segnale e cancello. Nessun rendimento del portafoglio qui."""
import numpy as np
import pandas as pd

from stock.ricerca import rettifiche, serie_complete
from stock.ricerca.prova_276 import segmenti as S

DATI = S.D.parent
FONDI = {6221, 6722, 6726}
FINE = pd.Timestamp("2024-12-31")


def prezzi():
    """Tavole giorni x serie: o (apertura corretta), c (chiusura corretta), r (chiusura grezza), v (controvalore); passate da correggi()."""
    b = serie_complete.barre()
    b = b[b.data <= FINE]
    simbolo = b.groupby("col").simbolo.first()
    T = {k: b.pivot(index="data", columns="col", values=n) for k, n in (("o", "o_a"), ("c", "c_a"), ("r", "c_r"), ("v", "dollari"))}
    nomi = set(pd.read_csv(rettifiche.ELENCO, keep_default_na=False).simbolo)
    da = simbolo[simbolo.isin(nomi)]
    giro = da.groupby(da).cumcount()
    for k in sorted(giro.unique()):
        x = da[giro == k]
        col, sim = list(x.index), list(x)
        C = T["c"][col].set_axis(sim, axis=1)
        O = T["o"][col].set_axis(sim, axis=1)
        C, O = rettifiche.correggi(C, O)
        T["c"][col], T["o"][col] = C.to_numpy(), O.to_numpy()
    return T, simbolo


def mensile(T, simbolo):
    """Una riga per fine mese e serie che ha una barra quel giorno: prezzo grezzo, mediana del controvalore, rendimento del mese, società."""
    giorni = T["c"].index
    fine = pd.Series(giorni, index=giorni).groupby(giorni.to_period("M")).max().tolist()
    C, V, R = T["c"].to_numpy(), T["v"].to_numpy(), T["r"].to_numpy()
    pos = {g: i for i, g in enumerate(giorni)}
    out, prima = [], None
    for t in fine:
        i = pos[t]
        v = V[max(0, i - 62): i + 1]
        n = (~np.isnan(v)).sum(0)
        ok = np.where((n >= 40) & (C[i] > 0) & (R[i] > 0))[0]
        if len(ok):
            x = pd.DataFrame(dict(data=t, col=T["c"].columns[ok], c_r=R[i][ok], med=np.nanmedian(v[:, ok], axis=0)))
            x["ret"] = C[i][ok] / C[prima][ok] - 1 if prima is not None else np.nan
            out.append(x)
        prima = i
    u = pd.concat(out, ignore_index=True)
    u["simbolo"] = simbolo.reindex(u.col).to_numpy()
    return serie_complete.attacca_serie(u)


def bilanci():
    """Per ogni 10-K: cik, giorno di deposito, SIC, numero di segmenti buoni, quote per industria."""
    s = S.depositi()
    r = S.segmenti()
    r = r[r.adsh.isin(s.adsh)]
    r["ind"] = r.parole.map(S.assegna(r.parole.unique()))
    s["sic_ind"] = S.da_sic(s.sic)
    n = r.groupby("adsh").size()
    s["nseg"] = s.adsh.map(n).fillna(0).astype(int)
    pesi = {}
    for adsh, x in r[r.adsh.isin(set(s.adsh[s.nseg >= 2]))].groupby("adsh"):
        tot = x.value.sum()
        a = x[x.ind > 0].groupby("ind").value.sum()
        if a.sum() / tot >= 0.70 and (a / tot >= 0.10).sum() >= 2:
            pesi[adsh] = (a / a.sum()).to_dict()
    return s, pesi, r


def universo(u, s, pesi):
    """Universo di ogni fine mese e segnale. Rende (ammesse, righe per il cancello)."""
    u = u[u.cik.notna()].copy()
    u["cik"] = u.cik.astype("int64")
    s = s.sort_values(["filed", "period"])
    u = u.sort_values("data")
    u["data"], s = u.data.astype("datetime64[ns]"), s.assign(filed=s.filed.astype("datetime64[ns]"))
    u = pd.merge_asof(u, s[["cik", "filed", "adsh", "sic", "sic_ind", "nseg"]], left_on="data", right_on="filed", by="cik")
    u = u[u.filed.notna() & (u.filed > u.data - pd.DateOffset(months=18))]
    u = u[~u.sic.isin(FONDI) & (u.c_r >= 5)]
    u = u.sort_values("med", ascending=False).drop_duplicates(["data", "cik"])
    u["posto"] = u.groupby("data").med.rank(ascending=False, method="first")
    amm, conta = [], []
    for t, x in u.groupby("data"):
        soli = x[(x.nseg <= 1) & (x.sic_ind > 0) & x.ret.notna()]
        g = soli.groupby("sic_ind").ret.agg(["mean", "size"])
        rend = g["mean"].to_dict()
        m = x[(x.posto <= 1500) & x.adsh.isin(pesi)]
        n = 0
        for riga in m.itertuples():
            w = pesi[riga.adsh]
            disp = {k: v for k, v in w.items() if k in rend}
            if not disp or riga.sic_ind not in rend:
                continue
            tot = sum(disp.values())
            somma = sum(v * rend[k] for k, v in disp.items()) / tot
            amm.append((t, riga.col, riga.simbolo, riga.cik, riga.posto, somma - rend[riga.sic_ind], somma))
            n += 1
        conta.append((t, n, int((g["size"] >= 5).sum()), len(soli), len(x)))
    A = pd.DataFrame(amm, columns=["data", "col", "simbolo", "cik", "posto", "segnale", "senza_sottrazione"])
    K = pd.DataFrame(conta, columns=["data", "ammesse", "industrie5", "soli", "tutte"])
    alti = u[["data", "col", "posto"]]
    return A, K, alti
