"""Prova 187, controlli 1, 3 e 4 (nessun rendimento). Uso: python3 -m stock.ricerca.prova_187.controlli copertura | liste | settori"""
import sys
import numpy as np, pandas as pd
from stock.ricerca.prova_184 import prova as P184
from stock.ricerca.prova_187 import gemelli as G

VENTI = "AAPL MSFT AMZN GOOGL FB TSLA NVDA NFLX JPM V UNH PFE XOM WMT HD KO DIS BA CAT DAL".split()          # AMBIGUITA.md, punto 24


def tavole():
    """(g, sim) delle righe dell'universo: le due tavole di partenza, la tavola completa, l'universo mensile."""
    p = pd.concat([pd.read_parquet(G.DATI / f"{f}.parquet", columns=["g", "sim"]) for f in ("p176_500_sviluppo", "p176_sviluppo")], ignore_index=True)
    c = pd.read_parquet(G.DATI / "p184" / "tav_completo.parquet", columns=["g", "sim"])
    cal = G.calendario(); fine = pd.Series(cal, index=cal.to_period("M")).groupby(level=0).max(); u = G.universi()["partenza"]; u = u[u.m.isin(fine.index)]
    u = pd.DataFrame({"g": fine.reindex(u.m).to_numpy(), "sim": u.simbolo.to_numpy()})
    return {"partenza": (p, "partenza"), "completo": (c, "completo"), "mensili": (u, "partenza")}


def copertura():
    R = []
    for nome, (Z, uni) in tavole().items():
        cik = P184.legame(Z); m = (Z.g.dt.to_period("M") - 1).astype(str)                                   # la lista in vigore è quella di fine mese prima
        s = pd.read_parquet(G.D / f"societa_{uni}.parquet").set_index(["mese", "cik"]).n_gemelli
        n = s.reindex(pd.MultiIndex.from_arrays([m, cik])).to_numpy(); n = np.where(cik >= 0, n, np.nan)
        x = pd.DataFrame({"anno": Z.g.dt.year, "legata": cik >= 0, "testo": ~np.isnan(n), "senza_gemelli": n == 0, "segnale": np.nan_to_num(n) >= G.MIN_G})
        t = x.groupby("anno").agg(righe=("legata", "size"), legata=("legata", "mean"), testo=("testo", "mean"), senza_gemelli=("senza_gemelli", "mean"), segnale=("segnale", "mean")).reset_index(); t.insert(0, "tavola", nome)
        if nome == "mensili": t = t[t.anno >= 2016]
        R.append(t)
    R = pd.concat(R, ignore_index=True); R["testo_ok"] = R.testo >= .70; R["segnale_ok"] = R.segnale >= .60
    R.to_csv(G.RIS / "copertura.csv", index=False, float_format="%.4f"); print(R.round(3).to_string(index=False))


def settori():
    R = {}
    for nome in ("partenza", "completo"):
        x = pd.read_csv(G.RIS / f"mesi_{nome}.csv"); a = x.sopra_stesso_settore.sum() / x.coppie_sopra.sum(); b = x.tutte_stesso_settore.sum() / x.coppie_tutte.sum()
        R[nome] = dict(mesi=len(x), quota_stesso_settore_fra_i_gemelli=a, quota_fra_tutte_le_coppie=b, volte_il_caso=a / b)
    pd.DataFrame(R).T.to_csv(G.RIS / "controllo_settori.csv", float_format="%.4f"); print(pd.DataFrame(R).T.round(3).to_string())


def liste():
    cal = G.calendario(); g = cal[cal <= "2019-12-31"].max(); u = G.universi()["partenza"]; u = u[u.m == pd.Period("2019-12")].assign(g=g).rename(columns={"simbolo": "sim"}).reset_index(drop=True)
    u["cik"] = P184.legame(u); nomi = pd.read_parquet(G.DATI / "depositi_sec" / "societa.parquet").drop_duplicates("cik").set_index("cik").nome.astype(str)
    sim = u[u.cik >= 0].groupby("cik").sim.apply(lambda v: "/".join(sorted(v))); et = lambda c: f"{sim.get(c, '?')} {nomi.get(c, '')[:45]}"                           # nome della SEC per numero di società: quello di oggi per simbolo può essere di un'altra
    E = pd.read_parquet(G.D / "gemelli_partenza.parquet").query("mese == '2019-12'"); S = pd.read_parquet(G.D / "societa_partenza.parquet").query("mese == '2019-12'").set_index("cik").n_gemelli; sett = G.settori()
    R = []
    for s in VENTI:
        r = u[u.sim == s]; c = int(r.cik.iloc[0]) if len(r) else -1
        if c < 0: R.append(dict(societa=s, stato="non in universo o senza legame", gemelli=0, primi5="")); continue
        L = E[E.cik == c].sort_values(["coseno", "gemello"], ascending=[False, True]).head(5)
        R.append(dict(societa=s, stato="senza testo" if c not in S.index else "", settore=sett.get(c, ""), gemelli=int(S.get(c, 0)), primi5=" | ".join(f"{et(x.gemello)} [{sett.get(x.gemello, '')}, {x.coseno:.2f}]" for x in L.itertuples())))
    R = pd.DataFrame(R); R.to_csv(G.RIS / "controllo_liste_2019.csv", index=False); print("\n".join(f"{x.societa} ({x.stato or x.settore}, {x.gemelli}): {x.primi5}" for x in R.fillna('').itertuples()))


if __name__ == "__main__": {"copertura": copertura, "settori": settori, "liste": liste}[sys.argv[1]]()
