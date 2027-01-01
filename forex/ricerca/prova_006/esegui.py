"""Calcolo intero: serie, operazioni, registro delle varianti, tabelle in TABELLE.txt."""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca import dati, esame
from forex.ricerca.prova_006 import motore as m

QUI = Path(__file__).parent
cal = dati.calendario()
out = []
def scrivi(*a): out.append(" ".join(str(x) for x in a))

def serie(op):
    return (0.5 * op.netto).groupby(op.giorno).sum().reindex(cal, fill_value=0.0).rename_axis("giorno").rename("netto")

def registra(riga):
    f = QUI / "varianti.csv"
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)

ris = {}
for v in m.VERSIONI:
    for nome, kw in (("", {}), ("differenza doppia", dict(doppia=2.0)), ("senza per 3", dict(notizie=False))):
        try:
            ops, conta = m.operazioni(v, **kw); op = m.valuta_ops(ops); ris[v, nome] = (op, serie(op), conta)
        except Exception as e:
            registra(dict(quando=pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds"), versione=v, conto=nome or "giudicato", esito=f"errore: {e!r}"))
            raise
sh = [esame.sharpe(ris[v, ""][1]) for v in m.VERSIONI]
E = {}
for (v, nome), (op, x, conta) in ris.items():
    r = E[v, nome] = esame.esame(x, sh)
    if not nome:
        x.to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
        op[["giorno", "coppia", "lato", "entrata_utc", "uscita_utc", "uscita", "lordo", "differenza", "scarto", "interessi", "netto"]].to_csv(QUI / f"operazioni_{v}.csv", index=False, float_format="%.8f")
    registra(dict(quando=pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds"), versione=v, conto=nome or "giudicato", k=m.VERSIONI[v]["k"], obiettivo=m.VERSIONI[v]["obiettivo"],
                  operazioni=len(op), rendimento_annuo=round(r["rendimento_annuo"], 5), discesa_max=round(r["discesa_max"], 5), sharpe=round(r["sharpe"], 3),
                  t_robusto=round(r["t_robusto"], 3), probabilita=round(r["probabilita"], 4), anni_in_perdita=" ".join(map(str, r["anni_in_perdita"])), esito=r["scritta"]))

for (v, nome), r in E.items():
    op, x, conta = ris[v, nome]
    scrivi(f"\n== {v} {nome or 'giudicato'} | {r['scritta']}")
    scrivi(f"operazioni {len(op)} ({len(op)/9:.0f}/anno) rend {r['rendimento_annuo']*100:.2f}% discesa {r['discesa_max']*100:.2f}% Sharpe {r['sharpe']:.3f} t {r['t_robusto']:.2f} p {r['probabilita']:.4f} giorni eff {r['giorni_efficaci']}/{r['giorni']} finale {10000*np.prod(1+x):.0f}$")
    scrivi("anni", {a: round(c * 100, 2) for a, c in r["per_anno"].items()})
    if nome: continue
    P = lambda s: round(float(s) * 1e4, 3)
    scrivi("medie punti base per operazione: lordo", P(op.lordo.mean()), "differenza", P(op.differenza.mean()), "scarto", P(op.scarto.mean()), "interessi", P(op.interessi.mean()), "netto", P(op.netto.mean()), "| vinte %", round(100 * (op.netto > 0).mean(), 1))
    scrivi("sul conto, somma % (9 anni): lordo", round(50 * op.lordo.sum(), 2), "differenza", round(50 * op.differenza.sum(), 2), "scarto", round(50 * op.scarto.sum(), 2), "interessi incassati", round(50 * op.interessi.clip(lower=0).sum(), 4), "pagati", round(50 * op.interessi.clip(upper=0).sum(), 4), "netto", round(50 * op.netto.sum(), 2))
    for col, chiave in (("coppia", op.coppia), ("uscita", op.uscita), ("ora NY di entrata", op.entrata_utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.hour), ("lato", op.lato)):
        g = op.groupby(chiave).netto.agg(["size", "sum", "mean"])
        scrivi(f"per {col}: " + "; ".join(f"{i}: n {int(a.iloc[0])}, conto {a.iloc[1]*50:+.2f}%, media {a.iloc[2]*1e4:+.2f}pb" for i, a in ((i, g.loc[i]) for i in g.index)))
    scrivi("per valuta (somma % sul conto, ogni operazione conta per le due): " + "; ".join(f"{q} {50*op[op.coppia.str.contains(q)].netto.sum():+.2f} (senza: {50*op[~op.coppia.str.contains(q)].netto.sum():+.2f})" for q in "USD EUR GBP CHF CAD".split()))
    scrivi("giorni %: " + "; ".join(f"{d}: {x[d]*100:+.2f} ({(op.giorno==d).sum()} op)" for d in ("2016-06-24", "2016-10-07", "2019-01-03", "2024-08-05")))
    scrivi("peggiori %:", {str(k.date()): round(a * 100, 2) for k, a in x.nsmallest(5).items()}, "migliori %:", {str(k.date()): round(a * 100, 2) for k, a in x.nlargest(3).items()})
    quando = np.concatenate([op.entrata_utc.values, op.uscita_utc.values]); passo = np.concatenate([np.ones(len(op)), -np.ones(len(op))])
    o = np.lexsort((-passo, quando)); scrivi("massimo posizioni insieme", int(np.cumsum(passo[o]).max()), "| conteggi", conta, "| uscite in ritardo oltre 5 min sulle uscite a ora:", int(((op.uscita == "ora") & ~((op.uscita_utc.dt.hour.isin([6, 7])) & (op.uscita_utc.dt.minute <= 5))).sum()), "| con interessi", int((op.interessi != 0).sum()))
(QUI / "TABELLE.txt").write_text("\n".join(out) + "\n")
print("sharpe versioni", [round(s, 3) for s in sh])
