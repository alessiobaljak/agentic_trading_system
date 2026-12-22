"""Verifiche della prova 133. Dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_133.verifiche_prova133
Non registra varianti e non scrive file: stampa un riepilogo e i tre giorni fatti a mano."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_133 import prova as P
from stock.ricerca.prova_133 import scarica as S

ok = []


def verifica(nome, cond):
    ok.append(bool(cond))
    print(("ok   " if cond else "ERRORE ") + nome)


Y = {s: S.yahoo(s) for s in P.ATT}
A = {s: S.alpaca(s, "all") for s in P.ATT}
G = {s: S.alpaca(s, "raw") for s in P.ATT}
D = P.Dati()
ser = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)

# 1. dati
verifica("nessun dato dopo il 31/12/2024", max(max(x.index.max() for x in z.values()) for z in (Y, A, G)) <= pd.Timestamp("2024-12-31") and ser.index.max() <= pd.Timestamp("2024-12-31"))
cal = D.idx
verifica("stessi giorni di borsa in Yahoo e Alpaca dal 2016 per i 5 simboli", all(cal.equals(Y[s].loc["2016-01-04":].index) and cal.equals(A[s].index) and cal.equals(G[s].index) for s in P.ATT))
scarti = {s: int(((Y[s].AdjClose.reindex(cal).pct_change() - A[s].Close.pct_change()).abs() > 0.01).sum()) for s in P.ATT}
verifica(f"rendimenti Yahoo e Alpaca con correlazione oltre 0,99 (giorni con scarto oltre 1%: {scarti})",
         all(Y[s].AdjClose.reindex(cal).pct_change().corr(A[s].Close.pct_change()) > 0.99 for s in P.ATT))
for s, atteso in (("UNG", {"2018-01-05": 4, "2024-01-24": 4}), ("USO", {"2020-04-29": 8}), ("UNL", {}), ("USL", {})):
    f = (G[s].Close / A[s].Close).pct_change() + 1
    salti = {str(d.date()): round(v) for d, v in f[(f - 1).abs() > 0.05].items()}
    verifica(f"frazionamenti inversi di {s}: {salti}", salti == atteso)
    verifica(f"{s}: nessun salto del prezzo aggiustato nei giorni dei frazionamenti", all(abs(Y[s].AdjClose.pct_change()[d]) < 0.3 for d in atteso))
print("     giorni con volume zero (chiusura ferma) in Yahoo dal 2016:", {s: int((Y[s].loc["2016":].Volume == 0).sum()) for s in P.ATT})

# 2. segnali rifatti a parte
seg = pd.read_csv(P.RIS / "segnali.csv", parse_dates=["decisione", "ordine"])
tutti = Y["SPY"].index
diff = 0
for _, r in seg.iterrows():
    i = tutti.get_loc(r.decisione)
    for coppia, (a, b) in P.COPPIE.items():
        v = (Y[a].AdjClose.iloc[i] / Y[a].AdjClose.iloc[i - 63] - 1) - (Y[b].AdjClose.iloc[i] / Y[b].AdjClose.iloc[i - 63] - 1)
        diff += abs(v - r[f"pendenza_{coppia}"]) > 1e-12
    diff += not (tutti[i + 1] == r.ordine and r.ordine.month != r.decisione.month)
verifica(f"{len(seg)} decisioni: pendenza rifatta a parte, ordine il giorno di borsa dopo l'ultimo del mese", diff == 0 and len(seg) == 108)

# 3. nessuno sguardo avanti: cambiando i prezzi dopo una data, la serie fino a quella data non cambia
taglio = pd.Timestamp("2020-06-15")
rng = np.random.default_rng(1)
Y2, G2 = {}, {}
for s in P.ATT:
    y, g = Y[s].copy(), G[s].copy()
    m = y.index > taglio
    y.loc[m, ["AdjClose", "Close"]] = y.loc[m, ["AdjClose", "Close"]].mul(np.exp(rng.normal(0, 0.05, m.sum())), axis=0)
    g.loc[g.index > taglio, "Close"] *= 1.3
    Y2[s], G2[s] = y, g
D2 = P.Dati(yahoo=Y2, grezzo=G2)
for v in P.VARIANTI:
    a = P.simula(D, v, P.segni(D, v))["x"].loc[:taglio]
    b = P.simula(D2, v, P.segni(D2, v))["x"].loc[:taglio]
    verifica(f"{v}: serie fino al {taglio.date()} uguale con il futuro cambiato", np.allclose(a, b, atol=1e-12) and np.allclose(a, ser[v].loc[:taglio], atol=1e-12))


# 4. seconda ricostruzione a parte (quantità e cassa, non pesi)
def a_parte(var):
    w_spy, coppie = P.VARIANTI[var]
    px = {s: Y[s].AdjClose.reindex(cal).to_numpy() for s in P.ATT}
    q = {s: 0.0 for s in P.ATT}
    cassa = 25000.0
    conto, prec = [], None
    ordini = {d: r for d, r in zip(seg.ordine, seg.to_dict("records"))}
    for t, d in enumerate(cal):
        if t:
            gg = (d - cal[t - 1]).days
            lunghi = sum(max(q[s] * px[s][t - 1], 0) for s in P.ATT)
            corti = sum(max(-q[s] * px[s][t - 1], 0) for s in P.ATT)
            cassa -= max(lunghi - prec, 0) * 0.0675 * gg / 360 + corti * 0.03 * gg / 360
        eq = cassa + sum(q[s] * px[s][t] for s in P.ATT)
        if d in ordini:
            peso = {s: 0.0 for s in P.ATT}
            peso["SPY"] = w_spy
            for k, (w, fisso) in coppie.items():
                lungo12, vicino = P.COPPIE[k]
                sg = fisso if fisso is not None else np.sign(ordini[d][f"pendenza_{k}"])
                peso[lungo12] += sg * w
                peso[vicino] -= sg * w
            base = eq
            for _ in range(2):
                nuovo = {}
                for s in P.ATT:
                    val = peso[s] * base
                    if val < 0:
                        p = G[s].Close.iloc[t]
                        val = -np.floor(-val / p + 1e-9) * p
                    nuovo[s] = val
                costo = sum(abs(nuovo[s] - q[s] * px[s][t]) * P.COSTO[s] + max(q[s] * px[s][t] - nuovo[s], 0) * 20.6e-6 for s in P.ATT)
                base = eq - costo
            for s in P.ATT:
                cassa -= nuovo[s] - q[s] * px[s][t]
                q[s] = nuovo[s] / px[s][t]
            cassa -= costo
            eq -= costo
        conto.append(eq)
        prec = eq
    c = np.array(conto)
    x = pd.Series(c[1:] / np.r_[25000.0, c[1:-1]] - 1, index=cal[1:])
    return x


for v in P.VARIANTI:
    if v == "V5":            # ha le chiusure forzate: la ricostruzione semplice vale fino alla prima
        pos = pd.read_csv(P.RIS / "posizioni_V5.csv.gz", index_col=0, parse_dates=True)
        prima = pos.index[(pos.abs().sum(axis=1) == 0) & (pos.index > "2016-02-01")][0]
        x = a_parte(v).loc[:prima - pd.Timedelta(days=1)]
    else:
        x = a_parte(v)
    s = ser[v].reindex(x.index)
    verifica(f"{v}: ricostruzione a parte su {len(x)} giorni, scarto massimo {np.abs(x - s).max():.1e}", np.abs(x - s).max() < 2e-7)

# 5. tre giorni a mano (V2): rendimento = posizioni della sera prima x rendimenti - debito - prestito - costo degli ordini
pos = pd.read_csv(P.RIS / "posizioni_V2.csv.gz", index_col=0, parse_dates=True)
ordini = pd.read_csv(P.RIS / "ordini_V2.csv", parse_dates=["data"])
cambio = seg.ordine[(np.sign(seg.pendenza_gas).diff().abs() == 2) & (seg.ordine > "2019-01-01")].iloc[0]
for d in (pd.Timestamp("2018-03-14"), cambio, pd.Timestamp("2020-04-29"), pd.Timestamp("2022-07-05")):
    t = cal.get_loc(d)
    ieri = cal[t - 1]
    w = pos.loc[ieri]
    r = {s: Y[s].AdjClose.loc[d] / Y[s].AdjClose.loc[ieri] - 1 for s in P.ATT}
    gg = (d - ieri).days
    lordo = sum(w[s] * r[s] for s in P.ATT)
    debito = max(sum(max(w[s], 0) for s in P.ATT) - 1, 0) * 0.0675 * gg / 360
    prestito = sum(max(-w[s], 0) for s in P.ATT) * 0.03 * gg / 360
    costo = 0.0
    if d in set(seg.ordine):
        eq_prima = 1 + lordo - debito - prestito
        for _, o in ordini[ordini.data == d].iterrows():
            scambio = o.dopo - w[o.fondo] * (1 + r[o.fondo]) / eq_prima
            costo += (abs(scambio) * P.COSTO[o.fondo] + max(-scambio, 0) * 20.6e-6) * eq_prima
    mano = lordo - debito - prestito - costo
    print(f"     {d.date()} (sera prima {ieri.date()}, {gg} g): " + ", ".join(f"{s} {w[s]:+.4f}x{r[s]:+.4%}" for s in P.ATT if abs(w[s]) > 0)
          + f"; lordo {lordo:+.5%}, debito {debito:.5%}, prestito {prestito:.5%}, ordini {costo:.5%} -> a mano {mano:+.5%}, serie {ser.V2.loc[d]:+.5%}")
    verifica(f"quadratura a mano del {d.date()}", abs(mano - ser.V2.loc[d]) < 2e-6)

# 6. registro
reg = pd.read_csv(P.REGISTRO)
verifica(f"registro: {len(reg)} righe (6 varianti, 18 controlli, 4 segni a caso), tutte ok", len(reg) == 28 and (reg.esito == "ok").all())
for v in P.VARIANTI:
    r = reg[(reg.variante == v) & (reg.tipo == "variante")].iloc[0]
    verifica(f"{v}: annuo del registro uguale alla serie salvata", abs(r.annuo_conto - P.annuo(ser[v])) < 1e-5)

print(f"\n{sum(ok)}/{len(ok)} verifiche passate")
