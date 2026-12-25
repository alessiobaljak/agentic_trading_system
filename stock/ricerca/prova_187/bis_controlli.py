"""Prova 187 bis, controlli 1-4 (nessun rendimento). Uso: python3 -m stock.ricerca.prova_187.bis_controlli copertura | campione | liste | settori"""
import glob, sys
import numpy as np, pandas as pd
from stock.ricerca import estrai_voci as EV, scarica_bilanci as SB
from stock.ricerca.prova_184 import prova as P184
from stock.ricerca.prova_187 import gemelli as G, bis_gemelli as B, controlli as K1

VENTI = "AAPL MSFT AMZN INTC NKE TSLA NVDA NFLX JPM V UNH PFE XOM WMT HD KO DIS BA CAT DAL".split()


def conta_dato(Z, cik, uni):
    """Per ogni riga (g, sim): quanti dei 20 gemelli (lista di fine mese prima) hanno una riga quel giorno, e se la società ha la lista."""
    E = pd.read_parquet(G.D / f"bis_gemelli_{uni}.parquet", columns=["mese", "cik", "gemello"])
    x = pd.DataFrame({"g": Z.g.to_numpy(), "cik": cik, "i": np.arange(len(Z))}); x["mese"] = (Z.g.dt.to_period("M") - 1).astype(str).to_numpy()
    presenti = x[x.cik >= 0][["g", "cik"]].drop_duplicates().rename(columns={"cik": "gemello"}); presenti["c"] = 1
    n = np.zeros(len(Z), int); lista = np.zeros(len(Z), bool)
    for m, y in x[x.cik >= 0].groupby("mese"):
        e = E[E.mese == m]
        if not len(e): continue
        z = y.merge(e[["cik", "gemello"]], on="cik").merge(presenti[presenti.g.isin(y.g.unique())], on=["g", "gemello"], how="left"); s = z.groupby("i").c.sum()
        n[s.index] = s.to_numpy(); lista[s.index] = True
    return n, lista


def copertura():
    R = []
    for nome, (Z, uni) in K1.tavole().items():
        Z = Z.reset_index(drop=True); cik = P184.legame(Z); n, lista = conta_dato(Z, cik, uni)
        x = pd.DataFrame({"anno": Z.g.dt.year, "legata": cik >= 0, "testo": lista, "segnale": lista & (n >= 5), "gemelli_col_dato": np.where(lista, n, np.nan)})
        t = x.groupby("anno").mean().reset_index(); t.insert(1, "righe", x.groupby("anno").size().to_numpy()); t.insert(0, "tavola", nome); R.append(t)
    R = pd.concat(R, ignore_index=True); R["testo_ok"] = R.testo >= .70; R["segnale_ok"] = R.segnale >= .60
    R.to_csv(B.RIS / "copertura.csv", index=False, float_format="%.4f"); print(R.round(3).to_string(index=False))
    q = R[R.tavola != "mensili"]; print("controllo 1", "passa" if (q.testo_ok & q.segnale_ok).all() else "FALLITO")


def campione():
    d = B.documenti().sort_values("acc").sample(50, random_state=1872); voluti = set(d.acc)
    T = pd.concat([x[x.acc.isin(voluti)] for x in (pd.read_parquet(f) for f in sorted(glob.glob(str(G.DATI / "bilanci_testi" / "*.parquet"))))]).drop_duplicates("acc").set_index("acc").testo
    nomi = pd.read_parquet(G.DATI / "depositi_sec" / "societa.parquet").drop_duplicates("cik").set_index("cik").nome
    R = []
    for i, x in enumerate(d.itertuples(), 1):
        t = T.get(x.acc); v = EV.voce(t, "B") if t is not None else ""; k, _ = SB.conta(v); j = t.find(v) if v else -1
        R.append(dict(n=i, cik=x.cik, societa=nomi.get(x.cik, ""), acc=x.acc, anno=x.t.year, parole=x.n, testo_presente=t is not None, parole_uguali=bool(k.tobytes() == x.parole),
                      prima=" ".join(t[max(j - 120, 0):j].split()) if v else "", prime200=" ".join(v.split())[:200], ultime200=" ".join(v.split())[-200:], dopo=" ".join(t[j + len(v):j + len(v) + 160].split()) if v else ""))
    R = pd.DataFrame(R); R.to_csv(B.RIS / "campione_voce1.csv", index=False)
    print("testi trovati", int(R.testo_presente.sum()), "parole uguali", int(R.parole_uguali.sum()), "senza voce 1", int((R.parole == 0).sum()))
    D = B.documenti(parole=False); M = D.assign(anno=D.t.dt.year, manca=D.n == 0).groupby("anno").manca.agg(["size", "sum", "mean"]); M.columns = ["documenti", "voce1_mancante", "quota"]; M.to_csv(B.RIS / "voci_mancanti.csv", float_format="%.4f"); print(M.round(3).to_string())


def liste():
    cal = G.calendario(); g = cal[cal <= "2019-12-31"].max(); U = pd.read_parquet(G.D / "bis_universo_partenza.parquet").query("m == '2019-12'")
    nomi = pd.read_parquet(G.DATI / "depositi_sec" / "societa.parquet").drop_duplicates("cik").set_index("cik").nome.astype(str)
    sim = U[U.cik >= 0].groupby("cik").simbolo.apply(lambda v: "/".join(sorted(v)))
    E = pd.read_parquet(G.D / "bis_gemelli_partenza.parquet").query("mese == '2019-12'"); sett = G.settori(); R = []
    for s in VENTI:
        r = U[U.simbolo == s]; c = int(r.cik.iloc[0]) if len(r) else -1
        L = E[E.cik == c].sort_values(["coseno", "gemello"], ascending=[False, True]).head(5)
        R.append(dict(societa=s, settore=sett.get(c, ""), gemelli=int((E.cik == c).sum()), primi5=" | ".join(f"{sim.get(x.gemello, '?')} {nomi.get(x.gemello, '')[:40]} [{sett.get(x.gemello, '')}, {x.coseno:.2f}]" for x in L.itertuples())))
    R = pd.DataFrame(R); R.to_csv(B.RIS / "controllo_liste_2019.csv", index=False); print("\n".join(f"{x.societa} ({x.settore}, {x.gemelli}): {x.primi5}" for x in R.itertuples()))


def settori():
    sett = G.settori(); R = {}
    for nome in ("partenza", "completo"):
        E = pd.read_parquet(G.D / f"bis_gemelli_{nome}.parquet", columns=["mese", "cik", "gemello"]); S = pd.read_parquet(G.D / f"bis_societa_{nome}.parquet")
        a, b = E.cik.map(sett), E.gemello.map(sett); ok = a.notna() & b.notna(); q = float((a[ok] == b[ok]).mean())
        uguali = tutte = 0
        for _, x in S.groupby("mese"):
            c = x.cik.map(sett).dropna().value_counts(); n = int(c.sum()); uguali += int((c * (c - 1) // 2).sum()); tutte += n * (n - 1) // 2
        R[nome] = dict(quota_stesso_settore_fra_i_gemelli=q, quota_fra_tutte_le_coppie=uguali / tutte, volte_il_caso=q / (uguali / tutte))
    R = pd.DataFrame(R).T; R.to_csv(B.RIS / "controllo_settori.csv", float_format="%.4f"); print(R.round(3).to_string()); print("controllo 4", "passa" if (R.volte_il_caso >= 3).all() else "FALLITO")


if __name__ == "__main__": {"copertura": copertura, "campione": campione, "liste": liste, "settori": settori}[sys.argv[1]]()
