"""Solo orologio, nessun rendimento: per ogni guida con borsa, anno e parte, dove sta il minuto di apertura fra tutti i minuti e che salto fa."""
import pandas as pd
from forex.ricerca.prova_089 import comune as C
from forex.ricerca.prova_089.controllo_orologio import APERTURA, parte

FUTURO = {"HKXHKD": 9 * 60 + 15, "AUXAUD": 9 * 60 + 50}
righe = []
for s, (z, atteso) in APERTURA.items():
    for a in C.ANNI:
        d = pd.read_parquet(C.DOVE / f"{s}_{a}.parquet")
        d = d[d.index < pd.Timestamp("2025-01-01")]
        amp = (d["h"].astype(float) - d["l"].astype(float)) / d["c"].astype(float)
        pp = parte(d.index)
        for p in ("estate", "inverno", "fra"):
            x = amp[pp == p]
            loc = x.index.tz_localize("UTC").tz_convert(z)
            q = x.groupby(loc.hour * 60 + loc.minute).agg(["median", "size"])
            q = q[q["size"] >= 0.5 * len(pd.Index(loc.date).unique())]
            m = q["median"]
            def salto(t):
                prima = m.reindex(range(t - 10, t)).mean()
                return m.get(t, float("nan")) / prima if prima > 0 else float("nan")
            ora = f"{atteso // 60:02d}:{atteso % 60:02d}"
            righe.append({"guida": s, "anno": a, "parte": p, "apertura": ora, "posto_apertura": int((m > m.get(atteso, 0)).sum()) + 1,
                          "salto_apertura": round(salto(atteso), 2), "salto_apertura_futuro": round(salto(FUTURO[s]), 2) if s in FUTURO else None,
                          "salto_un_ora_prima": round(salto(atteso - 60), 2), "salto_un_ora_dopo": round(salto(atteso + 60), 2)})
pd.DataFrame(righe).to_csv(C.QUI / "diagnosi_orologio.csv", index=False)

# Proposta per chi decide (non usata): il minuto più agitato fra 20 minuti prima e 20 dopo l'apertura è quello di apertura (Hong Kong e Sydney: anche
# l'apertura del contratto a termine), con un minuto di tolleranza.
prop = []
for s, (z, atteso) in APERTURA.items():
    for a in C.ANNI:
        d = pd.read_parquet(C.DOVE / f"{s}_{a}.parquet")
        d = d[d.index < pd.Timestamp("2025-01-01")]
        amp = (d["h"].astype(float) - d["l"].astype(float)) / d["c"].astype(float)
        pp = parte(d.index)
        for p in ("estate", "inverno", "fra"):
            x = amp[pp == p]
            loc = x.index.tz_localize("UTC").tz_convert(z)
            m = x.groupby(loc.hour * 60 + loc.minute).median()
            buoni = [atteso] + ([FUTURO[s]] if s in FUTURO else [])
            ok = False
            for t in buoni:
                v = m[(m.index >= t - 20) & (m.index <= t + 20)]
                ok |= bool(len(v)) and abs(int(v.idxmax()) - t) <= 1
            prop.append({"guida": s, "anno": a, "parte": p, "passa_proposta": ok})
pd.DataFrame(prop).to_csv(C.QUI / "diagnosi_proposta.csv", index=False)
