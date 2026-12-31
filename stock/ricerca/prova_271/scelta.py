"""Prova 271: universo e gruppi di ogni mese (nessun rendimento di portafoglio), conteggi e i venti ricambi più alti."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.dati_comuni import elenco_titoli

OUT = Path(__file__).resolve().parents[1] / "dati" / "p271"


def scelta(M=None, n_universo=500, basso=False):
    """Righe dell'universo con la colonna gruppo: True per il quinto ad alto (o basso) ricambio."""
    M = pd.read_parquet(OUT / "mesi.parquet") if M is None else M
    x = M[~M.fondo & M.cik.notna() & M.az.notna() & (M.az > 0) & (M.c >= 5) & (M.n >= 15) & M.ret.notna()]
    x = x.sort_values(["m", "cik", "dol", "sim"], ascending=[True, True, False, True]).drop_duplicates(["m", "cik"])
    x = x.sort_values(["m", "cap"], ascending=[True, False]); x = x[x.groupby("m").cumcount() < n_universo].copy()
    x["pos_ric"] = x.groupby("m").ric.rank(ascending=basso, method="first")
    x["gruppo"] = x.pos_ric <= n_universo // 5
    return x


def main():
    M = pd.read_parquet(OUT / "mesi.parquet"); U = scelta(M)
    U = U[U.m < pd.Period("2024-12", "M")]
    per = U.groupby("m").size()
    # quanti titoli che passano gli altri filtri hanno il numero di azioni
    b = M[~M.fondo & M.cik.notna() & (M.c >= 5) & (M.n >= 15)].copy(); b = b.sort_values("dol", ascending=False).drop_duplicates(["m", "cik"])
    b["r"] = b.groupby("m").dol.rank(ascending=False)
    cont = pd.DataFrame({"candidati": b.groupby("m").size(), "con_numero": b[b.az.notna()].groupby("m").size(), "fra_i_700_piu_scambiati_senza_numero": b[(b.r <= 700) & b.az.isna()].groupby("m").size(),
                         "universo": per, "senza_societa_fra_i_700": M[~M.fondo & M.cik.isna() & (M.c >= 5) & (M.groupby("m").dol.rank(ascending=False) <= 700)].groupby("m").size(),
                         "con_numero_dal_frontespizio": U[U.fonte == "frontespizio"].groupby("m").size()}).fillna(0).astype(int)
    cont[cont.index < pd.Period("2024-12", "M")].to_csv(OUT.parents[1] / "prova_271" / "conteggi.csv")
    nom = pd.read_parquet(OUT / "nomi.parquet").name
    T = U[U.gruppo].sort_values("ric", ascending=False)
    # uscite dalla borsa: serie la cui ultima barra è prima di dicembre 2024
    ult = M.groupby("sim").t.max(); e = elenco_titoli().set_index("simbolo")
    uc = U.drop_duplicates("cik").cik
    ultimo_cik = M[M.cik.notna()].groupby("cik").t.max()
    print("universo per mese min/mediana", int(per.min()), int(per.median()), "| con numero (candidati): mediana", int(cont.con_numero.median()), "su", int(cont.candidati.median()))
    print("società nell'universo", len(uc), "di cui uscite dalla borsa (nessuna barra a dic 2024)", int((ultimo_cik.reindex(uc) < "2024-12-01").sum()))
    print("società nel gruppo alto", T.cik.nunique(), "uscite", int((ultimo_cik.reindex(T.cik.unique()) < "2024-12-01").sum()), "| titoli-mese nel gruppo di uscite", round(float((ultimo_cik.reindex(T.cik) < "2024-12-01").mean()), 3))
    print("fonte del numero nel gruppo alto", T.fonte.value_counts().to_dict(), "| società dai moduli", T[T.da_moduli].cik.nunique())
    for r in T.head(20).itertuples():
        print(f"{r.m} {r.sim} {str(nom.get(r.cik, ''))[:22]} ric {r.ric:.1f} vol {r.vol / 1e6:.0f}M az {r.az / 1e6:.0f}M (x{r.molt:.2f}, {r.fonte[:8]}) c {r.c:.1f} cap {r.cap / 1e9:.0f}mld ret {r.ret:+.2f}")


if __name__ == "__main__":
    main()
