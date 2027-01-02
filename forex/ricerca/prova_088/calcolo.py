"""Conti delle tre versioni, delle coppie da sole e delle letture accanto; salva serie, operazioni e tabelle (niente prezzi)."""
import json, datetime
import numpy as np, pandas as pd
from forex.ricerca import spese, dati, esame as E
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_088 import segnali as S, conto as K, decidi as D
from forex.ricerca.prova_088.controlli import pesi

P = "/home/user/agentic_trading_system/forex/ricerca/prova_088/"
GIORNI_ACCANTO = ["2016-10-07", "2016-11-09", "2019-01-03", "2024-08-05"]

def parti_annue(x):
    return {k: float(v.sum(axis=1).mean() * 260) for k, v in x["parti"].items()}

def per_valuta(x):
    out = {}
    for j, c in enumerate(x["coppie"]):
        vv = [v for v in (c[:3], c[3:]) if v != "USD"]
        for v in vv: out[v] = out.get(v, 0) + x["netto_coppia"][:, j] / len(vv)
    return pd.DataFrame(out, K.CAL)

def breve(e):
    return {k: e[k] for k in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "per_anno", "anni_in_perdita", "mesi_in_guadagno", "giorni_efficaci")}

def principale():
    M = K.Mercato(); dec = S.decisioni(); R, X = {}, {}
    for v in "ABC":
        W = pesi(v); X[v] = M.conto(list(W.columns), dec, W.to_numpy(), ordini=True)
    sh = [E.sharpe(X[v]["serie"]) for v in "ABC"]
    dentro = K.dentro_il_giorno(M, [X[v] for v in "ABC"])
    righe = []
    for (v, x), giorno in zip(X.items(), dentro):
        s = x["serie"]; e = E.esame(s, sh); W = pesi(v); co = list(W.columns)
        s.rename("netto").rename_axis("giorno").to_csv(P + f"serie_{v}.csv", float_format="%.10f")
        L = x["ordini"]; succ = {}; ops = []
        for o in reversed(L):
            d, c, lato, quota, costo, te, j = o
            ops.append((pd.Timestamp(te).strftime("%Y-%m-%d %H:%M"), c, lato, round(quota, 6), round(costo, 8), round(float(x["netto_coppia"][d:succ.get(j, K.N), j].sum()), 8))); succ[j] = d
        pd.DataFrame(ops[::-1], columns=["ora_utc", "coppia", "lato", "quota", "spesa", "guadagno_fino_al_prossimo_ordine"]).to_csv(P + f"operazioni_{v}.csv.gz", index=False)
        doppia = M.conto(co, dec, W.to_numpy(), k_diff=2)["serie"]; mezzo = M.conto(co, dec, W.to_numpy(), k_margine=0.5)["serie"]
        pv = per_valuta(x); mxn = np.array(["MXN" in c for c in co]); senza = s - x["netto_coppia"][:, mxn].sum(axis=1)
        r = breve(e)
        r.update(ordini=len(L), parti=parti_annue(x), parti_per_anno={k: {int(a): float(z) for a, z in pd.Series(u.sum(axis=1), K.CAL).groupby(K.CAL.year).sum().items()} for k, u in x["parti"].items()},
                 leva_media=float(x["leva"].mean()), leva_massima=float(x["leva"].max()), leva_apertura_massima=float(max(x["leva_apre"])), leva_per_anno={int(a): float(z) for a, z in x["leva"].groupby(K.CAL.year).mean().items()},
                 volte_scambiate_anno=float(sum(o[3] for o in L) / 9), conto_finale=float(10000 * (1 + s).prod()),
                 per_valuta={k: float(z) for k, z in pv.sum().items()}, somma_netta=float(s.sum()), per_coppia={c: float(z) for c, z in zip(co, x["netto_coppia"].sum(axis=0))},
                 senza_peso=dict(somma=float(senza.sum()), **breve(E.esame(senza, sh))),
                 differenza_doppia=breve(E.esame(doppia, sh)), margine_dimezzato=breve(E.esame(mezzo, sh)),
                 peggiori={str(g.date()): float(z) for g, z in s.nsmallest(5).items()}, peggiori_dentro={str(g.date()): float(z) for g, z in giorno.nsmallest(5).items()},
                 giorni_accanto={g: [float(s.loc[g]), float(giorno.loc[g])] for g in GIORNI_ACCANTO})
        if v == "C":
            lira = M.conto(co, dec, W.to_numpy(), lira=0.20); r["lira_20_punti"] = dict(parte=parti_annue(lira)["lira"], **breve(E.esame(lira["serie"], sh)))
        R[v] = r
        pv.sum().rename("somma_del_guadagno").rename_axis("valuta").to_frame().assign(versione=v, quota=lambda d: d.somma_del_guadagno / d.somma_del_guadagno.sum()).to_csv(P + "per_valuta.csv", mode="w" if v == "A" else "a", header=v == "A")
        righe.append((v, e))
    n = pd.read_csv(K.C + "note_A.csv", index_col=0, parse_dates=True)
    n[["peso_z", "peso_tendenza"]].set_axis(n.index.strftime("%Y-%m")).rename_axis("mese").to_csv(P + "pesi_imparati.csv")
    R["note"] = {}
    for v in "ABC":
        n = pd.read_csv(K.C + f"note_{v}.csv", index_col=0)
        R["note"][v] = dict(rischio=float(n.rischio.mean()), rialzi=int(n.rialzi.sum()), tagli_rischio=int(n.taglio_rischio.sum()), tagli_leva=int(n.taglio_leva.sum()), dollaro_medio=float(n.dollaro.mean()),
                            peso_z=[float(n.peso_z.min()), float(n.peso_z.max())], peso_t=[float(n.peso_tendenza.min()), float(n.peso_tendenza.max())],
                            cambi_segno=[int((np.diff(np.sign(n[k])) != 0).sum()) for k in ("peso_z", "peso_tendenza")])
    json.dump(R, open(K.C + "risultati.json", "w"), indent=1)
    nuovo = not __import__("os").path.exists(P + "varianti.csv"); ora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    with open(P + "varianti.csv", "a") as f:
        if nuovo: f.write("ora_utc,versione,cosa,sharpe,t_robusto,probabilita,rendimento_annuo,discesa,esame\n")
        cosa = dict(A="fissata", B="solo interesse", C="con corona ceca fiorino e lira")
        for v, e in righe:
            f.write(f'{ora},{v},{cosa[v]},{e["sharpe"]:.3f},{e["t_robusto"]:.2f},{e["probabilita"]:.3f},{e["rendimento_annuo"]:.5f},{e["discesa_max"]:.4f},"{e["scritta"]}"\n')
    sole(M, dec, ora)

def sole(M, dec, ora):
    W = pd.read_csv(K.C + "pesi_sole.csv", index_col=0, parse_dates=True)
    X = {c: M.conto([c], dec, W[[c]].to_numpy()) for c in TUTTE}; sh = [E.sharpe(x["serie"]) for x in X.values()]; righe = []; superate = 0
    for c, x in X.items():
        s = x["serie"]
        if not (s != 0).any():
            righe.append(dict(coppia=c, rendimento_annuo=0.0, somma=0.0, sharpe=0.0, esame="senza operazioni")); continue
        e = E.esame(s, sh); superate += not e["motivi"]; r = dict(coppia=c, rendimento_annuo=e["rendimento_annuo"], somma=float(s.sum()), sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"],
                                     discesa=e["discesa_max"], anni_in_perdita=len(e["anni_in_perdita"]), mesi_in_guadagno=e["mesi_in_guadagno"], mesi_fermi=int((W[c] == 0).sum()), esame=e["scritta"])
        if c in ("USDTRY", "EURTRY"):
            l = E.esame(M.conto([c], dec, W[[c]].to_numpy(), lira=0.20)["serie"], sh); r.update(rendimento_con_lira_20=l["rendimento_annuo"], esame_con_lira_20=l["scritta"])
        righe.append(r)
    t = pd.DataFrame(righe); t.to_csv(P + "coppie_da_sole.csv", index=False, float_format="%.5f")
    with open(P + "varianti.csv", "a") as f:
        f.write(f'{ora},sole,{len(TUTTE)} coppie da sole (lettura accanto),{t.sharpe.max():.3f} il massimo,,,{t.rendimento_annuo.median():.5f} il centrale,,"somma sopra zero {int((t.somma > 0).sum())} su {len(t)}; senza motivi di esame {superate}"\n')

def duemilaquindici():
    """Posizioni della versione A a fine 2014 partendo da zero; solo movimento dei prezzi del 15 gennaio 2015."""
    T = pd.read_parquet("/home/user/agentic_trading_system/forex/ricerca/dati/p088/tmp/tassi.parquet")
    a = (T / 100).reindex(pd.date_range("2015-12-01", "2024-12-31")).ffill(); b = spese.tassi(); com = [c for c in a if c in b and c not in ("JPY", "SGD")]
    dif = (a[com].shift(1) - b.reindex(a.index)[com]).abs().loc["2016-02-01":]
    r = T.loc[:"2014-12-30"].ffill().iloc[-1] / 100; r["JPY"] = 0.0005; r["EUR"] = -0.002      # tasso sui depositi, come in spese.py (la Banca dei regolamenti da' il tasso principale)
    r["SGD"] = r["USD"] - 0.0075
    for v in S.EXTRA + S.SOLE: r[v] = np.nan                  # non servono alla versione A
    giorni, f, p, _ = S.carica(); dec = giorni.loc[:"2014-12-31"].index[-1]; giorni, f, p, _ = S.carica(fino=dec)
    z, mom, y = S.mensile(giorni, f, p); mu, peso = S.attesi(dec, S.BASE, giorni, z, mom, y, pd.DataFrame([r], index=[dec]))
    s, Km, _ = S.rischio(dec, S.BASE, giorni); co = S.coppie_di(S.BASE); m, k = S.margini_costi(co)
    x, _ = S.posizioni(mu[S.BASE].to_numpy(), s, Km, S.matrice(S.BASE, co), m, k, np.zeros(len(co)), S.tetti_di(S.BASE))
    b = pd.read_parquet(K.C + "bce.parquet"); g = pd.DataFrame({v: (b["USD"] if v == "EUR" else b["USD"] / b[v]) for v in S.BASE}); g["USD"] = 1.0
    mov = g.loc["2015-01-15"] / g.loc["2015-01-14"]
    bce = sum(q * (mov[c[:3]] / mov[c[3:]] - 1) * mov[c[3:]] for q, c in zip(x, co))
    percorso = 0; chiuso = 0
    for q, c in zip(x, co):
        if abs(q) < 1e-9: continue
        d = dati.minuti(c, [2015]); prima = d.loc[:"2015-01-14 22:00", "c"].iloc[-1]; g15 = d.loc["2015-01-14 22:00":"2015-01-15 22:00", "c"]
        u = q * (g15 / prima - 1) * mov[c[3:]]; percorso = u if isinstance(percorso, int) else pd.concat([percorso, u], axis=1, sort=True).ffill().fillna(0).sum(axis=1); chiuso += u.iloc[-1]
    chf = sum(q * ((c[:3] == "CHF") - (c[3:] == "CHF")) for q, c in zip(x, co))
    out = dict(tassi_scarto_massimo=float(dif.max().max()), bce=float(bce), chiusura_17_new_york=float(chiuso), peggiore_dentro=float(percorso.min()), franco=float(chf), lordo=float(np.abs(x).sum()))
    json.dump(out, open(K.C + "duemilaquindici.json", "w")); print("2015", out)

if __name__ == "__main__":
    import sys
    for n in sys.argv[1:]: globals()[n]()
