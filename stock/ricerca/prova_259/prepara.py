"""Prova 259, primo passo (nessun rendimento di strategia): calendario delle finestre, i 500 di ogni fine mese, i due gruppi di 30,
corti che non si aprono con 10.000 $, controlli dei dati. Uso: python3 -m stock.ricerca.prova_259.prepara"""
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca import vault
from stock.ricerca.legame import attacca, legame

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
D = DATI / "p259"
INIZIO, FINE = pd.Timestamp("2017-01-31"), pd.Timestamp("2024-12-31")
NUOVA = pd.Timestamp("2024-05-28")
ESCLUSI = {"USO", "UNG", "SCZ", "EPD", "ET", "MPLX", "PAA", "SXL"}


def carica():
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date"))
    s = s[s.index >= "2016-01-01"]
    M = {k: pd.read_parquet(DATI / "p249" / f"m_{k}.parquet") for k in ("cr", "ca", "vr")}
    assert all(x.index.equals(s.index) for x in M.values()), "calendario diverso dallo SPY"
    vault.controlla_serie(M["cr"]); vault.controlla_serie(s)
    return s, M


def calendario(cal):
    fine = pd.Series(np.arange(len(cal)), index=cal).groupby(cal.to_period("M")).max()
    R = []
    for p, t in fine.items():
        if p < pd.Period("2017-02", "M"):
            continue
        a, b = (9, 3) if cal[t] >= NUOVA else (10, 4)
        R.append(dict(mese=str(p), segnale=cal[fine[p - 1]], tau=cal[t], entrata=cal[t - a], prima_seduta=cal[t - a + 1], uscita=cal[t - b],
                      i_segnale=int(fine[p - 1]), i_entrata=int(t - a), i_uscita=int(t - b)))
    return pd.DataFrame(R)


def inizio_tratto(cr):
    """Per ogni (seduta, titolo): posizione della prima seduta del tratto continuo (buchi oltre 10 sedute = altro titolo); -1 se non c'è."""
    pres = cr.notna().to_numpy(); out = np.full(pres.shape, -1, "int32")
    for j in range(pres.shape[1]):
        idx = np.flatnonzero(pres[:, j])
        if not len(idx):
            continue
        for x in np.split(idx, np.flatnonzero(np.diff(idx) > 11) + 1):
            out[x[0]:x[-1] + 1, j] = x[0]
    return out


def universo(C, M):
    cr, ca, vr = M["cr"], M["ca"], M["vr"]
    nomi = cr.columns.to_numpy()
    ini = inizio_tratto(cr)
    A, V, Ca = cr.to_numpy(), vr.to_numpy(), ca.to_numpy()
    L = legame()
    U, G, note = [], [], []
    for r in C.itertuples():
        i = r.i_segnale
        med = np.median(np.nan_to_num(A[i - 62:i + 1] * V[i - 62:i + 1]), axis=0)
        ok = (A[i] >= 10) & (ini[i] >= 0) & (ini[i] <= i - 251) & (med > 0) & ~np.isin(nomi, list(ESCLUSI))
        j = np.flatnonzero(ok)
        x = pd.DataFrame(dict(g=r.segnale, sim=nomi[j], j=j, med=med[j], prezzo=A[i, j]))
        x = attacca(x, L).sort_values("med", ascending=False)
        x = x[x.cik.notna()]
        x = x[~x.cik.duplicated()].head(1500)
        # nome vecchio e nuovo con due numeri di società diversi: stesso prezzo grezzo e stesso controvalore
        p, m, tieni = x.prezzo.to_numpy(), x["med"].to_numpy(), np.ones(len(x), bool)
        for k in range(len(x)):
            if tieni[k]:
                uguali = np.flatnonzero((np.abs(p / p[k] - 1) < 1e-3) & (np.abs(m / m[k] - 1) < 0.01))
                tieni[uguali[uguali > k]] = False
        note.append(int((~tieni[:520]).sum()))
        x = x[tieni].head(500).copy()
        assert len(x) == 500
        w = Ca[i - 251:i + 1][:, x.j.to_numpy()]
        x["rapporto"] = Ca[i, x.j.to_numpy()] / np.nanmax(w, axis=0)
        x["sedute_presenti"] = np.isfinite(w).sum(0)
        x["mese"] = r.mese
        assert x.rapporto.notna().all()
        v = x.sort_values(["rapporto", "med"], ascending=[False, False]).head(30).assign(gruppo="vicini")
        l = x.sort_values(["rapporto", "med"], ascending=[True, False]).head(30).assign(gruppo="lontani")
        U.append(x); G.append(pd.concat([v, l]))
    print("doppioni nome vecchio/nuovo tolti (nei primi 520), media e massimo per mese:", round(float(np.mean(note)), 2), max(note))
    return pd.concat(U, ignore_index=True), pd.concat(G, ignore_index=True)


def corti(C, G, cr, conto=10000.0, lordo=1.0):
    A = cr.to_numpy(); R = []
    for r in C.itertuples():
        g = G[(G.mese == r.mese) & (G.gruppo == "lontani")]
        p = A[r.i_entrata - 1, g.j.to_numpy()]
        vivi = np.isfinite(p) & np.isfinite(A[r.i_entrata, g.j.to_numpy()])
        s = vivi.copy()
        while s.any():
            parte = conto * lordo / s.sum(); via = s & (p > parte)
            if not via.any():
                break
            s &= ~via
        q = np.floor(conto * lordo / s.sum() / p[s])
        R.append(dict(mese=r.mese, senza_barra=int((~vivi).sum()), non_apribili=int((vivi & ~s).sum()), aperti=int(s.sum()),
                      nomi_non_apribili=" ".join(g.sim.to_numpy()[vivi & ~s]), esposizione_corta=float((q * p[s]).sum() / conto)))
    return pd.DataFrame(R)


def controlli(C, U, G, s, M):
    cr, ca = M["cr"], M["ca"]
    r = ca / ca.shift(1) - 1; rr = cr / cr.shift(1) - 1
    A, B = r.to_numpy(), rr.to_numpy()
    buchi, strani, correz = 0, [], []
    tot = 0
    for x in C.itertuples():
        g = G[G.mese == x.mese]; j = g.j.to_numpy()
        a, b = x.i_entrata + 1, x.i_uscita + 1
        buchi += int((~np.isfinite(cr.to_numpy()[a - 2:b][:, j])).sum()); tot += (b - a + 2) * len(j)
        for k, t in zip(*np.nonzero(np.abs(np.nan_to_num(A[a:b][:, j])) > 0.4)):
            strani.append((cr.index[a + k].date(), g.sim.iloc[t], round(float(A[a + k, j[t]]), 3), round(float(B[a + k, j[t]]), 3)))
        for k, t in zip(*np.nonzero(np.abs(np.nan_to_num(A[a:b][:, j] - B[a:b][:, j])) > 0.15)):
            correz.append((cr.index[a + k].date(), g.sim.iloc[t], round(float(A[a + k, j[t]]), 3), round(float(B[a + k, j[t]]), 3)))
    print(f"caselle senza barra nelle finestre (gruppi scelti): {buchi} su {tot}")
    print("mosse corrette oltre 40% in un giorno nelle finestre:", len(strani), strani[:12])
    print("giorni con corretto e grezzo diversi oltre 15 punti nelle finestre:", len(correz), correz[:12])
    pd.DataFrame(strani + correz, columns=["giorno", "sim", "corretto", "grezzo"]).to_csv(QUI / "mosse_grandi.csv", index=False)
    print("SPY: sedute", len(s), "| per anno", s.groupby(s.index.year).size().tolist(), "| buchi", int(s[["Close", "Adj Close"]].isna().sum().sum()))
    print("controvalore del 500esimo, mediana sui mesi (milioni $):", round(float(U.groupby("mese")["med"].min().median() / 1e6), 1),
          "| nei 500 con meno di 250 chiusure nelle 252:", int((U.sedute_presenti < 250).sum()), "su", len(U))


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    s, M = carica()
    C = calendario(s.index)
    C.to_csv(QUI / "calendario.csv", index=False)
    U, G = universo(C, M)
    U[["mese", "g", "sim", "j", "cik", "prezzo", "med", "rapporto", "sedute_presenti"]].to_parquet(D / "universo.parquet")
    G[["mese", "g", "gruppo", "sim", "j", "cik", "prezzo", "med", "rapporto"]].to_csv(QUI / "gruppi.csv", index=False)
    K = corti(C, G, M["cr"]); K.to_csv(QUI / "corti_10000.csv", index=False)
    K2 = corti(C, G, M["cr"], lordo=0.5)
    print("mesi", len(C), C.mese.iloc[0], C.mese.iloc[-1], "| sedute di finestra", int((C.i_uscita - C.i_entrata).sum()))
    print("V1 corti non apribili con 10.000 $: totale", int(K.non_apribili.sum()), "su", int(K.non_apribili.sum() + K.aperti.sum()), "| mesi con almeno uno", int((K.non_apribili > 0).sum()),
          "| massimo in un mese", int(K.non_apribili.max()), "| senza barra", int(K.senza_barra.sum()), "| esposizione corta media", round(float(K.esposizione_corta.mean()), 3))
    print("V2 (corti al 50%) non apribili: totale", int(K2.non_apribili.sum()), "| esposizione media su 50%:", round(float(K2.esposizione_corta.mean()), 3))
    controlli(C, U, G, s, M)
