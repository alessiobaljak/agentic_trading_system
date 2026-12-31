"""Prova 283: 20 rapporti a caso e i 20 più alti, con quello che serve per guardarli uno a uno. Nessun rendimento.
  python3 -m stock.ricerca.prova_283.ispeziona [seme]   ->  dati/p283/ispezione_<seme>.txt (una scheda per caso)"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

R = Path("/home/user/agentic_trading_system/stock/ricerca")
P = R / "dati/p283"
seme = int(sys.argv[1]) if len(sys.argv) > 1 else 283
u = pd.read_parquet(P / "universo.parquet")
a = pd.read_parquet(R / "dati/azioni_frontespizio.parquet")
a = a[a.depositato.notna()]
b = u[u.motivo == ""]
caso = b.sample(20, random_state=seme)
alti = b.sort_values("rapporto", ascending=False).drop_duplicates("cik").head(20)


def scheda(k, r):
    h = a[a.cik == r.cik].sort_values("depositato")
    prima = h[h.depositato < r.data].tail(3)
    dopo = h[h.depositato >= r.data].head(2)
    s = u[u.cik == r.cik].sort_values("data"); i = int((s.data < r.data).sum())
    v = s.iloc[max(0, i - 3): i + 4]
    num = lambda t: " ".join(f"{str(x.data)[:10]}={x.azioni / 1e6:.1f}" for x in t.itertuples())
    return (f"#{k} {r.data.date()} {r.simbolo}/{r.symbolCode} cik {r.cik} | SEC: {r['name']} | FINRA: {r.issueName}\n"
            f"   scoperto {r.currentShortPositionQuantity / 1e6:.2f} M (prima {r.previousShortPositionQuantity / 1e6:.2f}), azioni {r.azioni / 1e6:.2f} M "
            f"[{r.fonte}, riferite al {str(r.rif)[:10]}], rapporto {r.rapporto:.3f}, prezzo {r.prezzo:.2f}, dollari 20 sedute {r.dollari / 1e6:.0f} M, "
            f"valore di borsa {r.prezzo * r.azioni / 1e9:.2f} mld\n"
            f"   frontespizi: prima {num(prima)} | dopo {num(dopo)}\n"
            "   date vicine (scoperto M / azioni M / prezzo / simbolo): "
            + "; ".join(f"{x.data:%y-%m-%d} {x.currentShortPositionQuantity / 1e6:.1f}/{x.azioni / 1e6:.1f}/{x.prezzo:.1f}/{x.simbolo}" for x in v.itertuples()))


with open(P / f"ispezione_{seme}.txt", "w") as f:
    f.write("A CASO\n" + "\n".join(scheda(k + 1, r) for k, (_, r) in enumerate(caso.iterrows())))
    f.write("\n\nI PIU' ALTI (una per societa', fra quelli che entrano nella media)\n" + "\n".join(scheda(k + 1, r) for k, (_, r) in enumerate(alti.iterrows())))
print("rapporti buoni:", len(b), "media", round(float(b.rapporto.mean()), 4), "mediana", round(float(b.rapporto.median()), 4))
