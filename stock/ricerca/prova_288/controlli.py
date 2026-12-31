"""I controlli prima di ogni rendimento. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_288.controlli prime   -> tabelle/prime_spese_da_guardare.csv (80 spese più grandi di ogni anno, da segnare a mano)
     python3 -m stock.ricerca.prova_288.controlli conta   -> legge tabelle/prime_spese.csv (colonna quotata = s/n) e conta le legate fra le prime 50
     python3 -m stock.ricerca.prova_288.controlli venti [seme]  -> 20 legami a caso fra le prime 50 di tutti gli anni, con i moduli sotto
     python3 -m stock.ricerca.prova_288.controlli uscite  -> quante società scelte sono uscite dalla borsa (data dell'ultima barra)"""
import sys
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import barre
from stock.ricerca.prova_288 import legami as L
from stock.ricerca.prova_288.prova import scelte


def prime():
    U = pd.read_parquet(L.P / "universo.parquet")
    t = L.spese(L.lega(L.moduli(), U))
    t = t.sort_values(["anno", "spesa"], ascending=[True, False]).groupby("anno").head(150)
    t = t.assign(nucleo=t.nome.map(L.nucleo))
    t[["anno", "chiave", "nome", "nucleo", "spesa", "cik", "moduli"]].to_csv(L.TAB / "prime_spese_da_guardare.csv", index=False)
    print(t.groupby("anno").apply(lambda g: f"legate fra le prime 50: {int(g.head(50).cik.notna().sum())}").to_string())


def conta():
    """tabelle/quotate.csv (anno, nucleo): le società americane quotate, segnate a mano fra le spese più grandi."""
    t = pd.read_csv(L.TAB / "prime_spese_da_guardare.csv")
    q = pd.read_csv(L.TAB / "quotate.csv")
    for a in sorted(q.anno.unique()):
        g = t[t.anno == a].sort_values("spesa", ascending=False)
        lett = g.head(50)
        x = g[g.nucleo.isin(set(q.nucleo[q.anno == a]))].head(50)
        print(a, "quotate americane legate", int(x.cik.notna().sum()), "su", len(x), "| conto letterale", int(lett.cik.notna().sum()), "su", len(lett))


def venti(seme=288):
    U, S, V = scelte()
    d = L.lega(L.moduli(), U)
    d = d[~d["sub"] & d.cik.notna()]
    x = V.sample(20, random_state=seme)
    for n, r in enumerate(x.itertuples(), 1):
        m = d[(d.cik == r.cik) & (d.anno == r.anno - 1)]
        if r.ha_proprio > 0: m = m[m.expenses.notna()]
        cl = m.groupby(["cnome", "come"]).size().index.tolist()[:6]
        print(n, r.anno, r.simbolo, r.nome, f"spesa {r.spesa:,.0f} {'in proprio' if r.ha_proprio > 0 else 'consulenti'} attivo {r.attivo:,.0f} int {r.intensita:.5f}")
        print("   clienti", cl, "| depositanti", sorted(set(m.rnome))[:5], "| moduli", len(m), "trimestri", m.periodo.nunique())


def uscite():
    U, S, V = scelte()
    ultimo = barre(["col", "data"]).groupby("col").data.max()
    V = V.assign(fine=V.col.map(ultimo))
    fuori = V[V.fine < pd.Timestamp("2024-12-20")]
    print("scelte", len(V), "di", V.cik.nunique(), "società | serie finite prima del 20/12/2024:", fuori.cik.nunique(), "società,", len(fuori), "scelte")
    print("finite entro un anno dall'acquisto:", int((fuori.fine < pd.to_datetime((fuori.anno + 1).astype(str) + "-04-01")).sum()))


if __name__ == "__main__":
    a = sys.argv[1]
    venti(*(int(x) for x in sys.argv[2:])) if a == "venti" else {"prime": prime, "conta": conta, "uscite": uscite}[a]()
