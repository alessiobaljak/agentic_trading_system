"""Le tabelle di accompagnamento (non decidono): legge lo stato salvato da prova005.py e scrive tabelle.md."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import esame as E
from forex.ricerca.prova_005 import prova005 as p

QUI = Path(__file__).parent
S = pd.read_pickle(QUI.parent / "dati" / "p005" / "stato.pkl")
out = []
def scrivi(*a): out.append(" ".join(str(x) for x in a))
def pc(x, n=2): return f"{100 * x:.{n}f}%"
def tab(d): scrivi("```\n" + d.to_string() + "\n```")

for v in "ABC":
    e, i = S["info"][v]["esame"], S["info"][v]
    t = pd.DataFrame(S["acc"][v]); s = S["serie"][v]
    t["anno"] = p.CAL[np.minimum(p.CAL.searchsorted(t.giorno), len(p.CAL) - 1)].year
    scrivi(f"\n## Versione {v}\n")
    scrivi(e["scritta"])
    scrivi(f"operazioni {len(t)} (candidate {i['candidate']}, rifiutate per tetto totale {i['rifiutate_totale']}, per valuta {i['rifiutate_valuta']}); l'anno {len(t) / 9:.0f}; giorni con operazioni {t.giorno.nunique()}")
    scrivi(f"rendimento l'anno {pc(e['rendimento_annuo'])}, discesa massima {pc(e['discesa_max'], 1)}, Sharpe {e['sharpe']:.2f}, t robusto {e['t_robusto']:.2f}, probabilità {e['probabilita']:.4f}, giorni efficaci {e['giorni_efficaci']} su {e['giorni']}; conto finale {10000 * float((1 + s).prod()):.0f} $")
    g = t.groupby("giorno").lordo.agg(["sum", "size"]); med = t.lordo.mean(); res = g["sum"] - med * g["size"]
    se = np.sqrt((res ** 2).sum() * len(g) / (len(g) - 1)) / len(t)
    scrivi(f"per operazione, sul valore della posizione: lordo {pc(med, 4)} (errore raggruppato per giorno {pc(se, 4)}, t {med / se:.2f}); netto {pc(t.netto_base.mean(), 4)}; differenza {pc(t.differenza.mean(), 4)} (mediana {pc(t.differenza.median(), 4)}); scarto {pc(t.scarto.mean(), 4)}; spese totali medie {pc(t.lordo.mean() - t.netto_base.mean(), 4)}")
    scrivi(f"sul conto, sommati 9 anni: lordo {pc(0.5 * t.lordo.sum(), 1)}, differenza {pc(-0.5 * (t.differenza * t.camb).sum(), 1)}, scarto {pc(-0.5 * (t.scarto * t.camb).sum(), 1)}, interessi pagati {pc(-0.5 * t.notte_pagata.sum(), 3)}, incassati {pc(0.5 * t.notte_incassata.sum(), 3)}, netto {pc(0.5 * t.netto_base.sum(), 1)}")
    scrivi(f"finite allo stop {int(t['stop'].sum())} ({pc(t['stop'].mean(), 1)}), netto medio stop {pc(t[t['stop']].netto_base.mean(), 3) if t['stop'].any() else '-'}, altre {pc(t[~t['stop']].netto_base.mean(), 3)}; in guadagno {pc((t.netto_base > 0).mean(), 1)}")
    scrivi(f"entrate con salto (apertura oltre il livello) {int(t.salto.sum())}; entrate in finestra per 3: {sum(p.in_finestra(q) for q in t.se)}; uscite in finestra {sum(p.in_finestra(q) for q in t.sx)}; passate oltre le 17:00 {int((t.gx > t.giorno).sum())}; uscite dopo le 16:00 esatte {int(((~t['stop']) & (t.sx != p.I16)).sum())}; con P presa prima delle 16:00 {int(t.P_vecchio.sum())} (netto sul conto {pc(0.5 * t[t.P_vecchio].netto_base.sum())})")
    scrivi(f"massimo posizioni insieme {i['max_aperte']} (leva {i['max_aperte'] * 0.5:.1f} sul conto di inizio giornata); giorni-coppia senza P o rendimenti {i['senza_P_o_rendimenti']}, senza minuti 19-15 {i['senza_minuti_19_15']}; lati non messi {i['lati_non_messi']}; due livelli nello stesso minuto {i['due_livelli_stesso_minuto']}")
    anni = t.groupby("anno").agg(operazioni=("lordo", "size"), lordo_medio=("lordo", "mean"), netto_medio=("netto_base", "mean"), stop=("stop", "mean"))
    anni["conto"] = pd.Series(e["per_anno"]); anni["sharpe"] = s.groupby(s.index.year).apply(E.sharpe)
    anni["discesa"] = s.groupby(s.index.year).apply(lambda x: ((1 + x).cumprod() / np.maximum(1, (1 + x).cumprod().cummax()) - 1).min())
    for c in ("lordo_medio", "netto_medio"): anni[c] = anni[c].map(lambda z: pc(z, 3))
    for c in ("stop", "conto", "discesa"): anni[c] = anni[c].map(lambda z: pc(z, 1))
    scrivi(""); tab(anni.round(2))
    scrivi("\n### Conti accanto (spese diverse; non decidono)\n")
    righe = {}
    for m in p.MODI:
        x = p.serie(S["acc"][v], m); ee = E.esame(x, S["sharpe"])
        righe[{"base": "come deciso", "meta": "differenza metà e metà", "cara": "differenza più cara delle due", "doppia": "differenza doppia", "tutte3": "tutte le entrate per 3"}[m]] = dict(
            netto_medio=pc(t["netto_" + m].mean(), 4), l_anno=pc(ee["rendimento_annuo"]), sharpe=round(ee["sharpe"], 2), anni_in_perdita=len(ee["anni_in_perdita"]))
    righe["senza spese (solo lordo)"] = dict(netto_medio=pc(med, 4), l_anno=pc(float((1 + p.serie([dict(q, netto_base=q["lordo"], in_mezzo=[]) for q in S["acc"][v]])).prod()) ** (260 / len(p.CAL)) - 1), sharpe=round(E.sharpe(p.serie([dict(q, netto_base=q["lordo"], in_mezzo=[]) for q in S["acc"][v]])), 2), anni_in_perdita=int((p.serie([dict(q, netto_base=q["lordo"], in_mezzo=[]) for q in S["acc"][v]]).groupby(p.CAL.year).sum() <= 0).sum()))
    tab(pd.DataFrame(righe).T)
    gio = ["2016-10-07", "2019-01-03", "2024-08-05"]
    scrivi("\nGiorni peggiori (15/01/2015 è fuori dai dati): " + "; ".join(f"{d}: conto {pc(s[d])}, {int((t.giorno == d).sum())} operazioni" for d in gio))
    salti = s.index.isin([pd.Timestamp("2016-10-07")]) | ((s.index.year == 2020) & (s.index.month == 3))
    scrivi(f"somma dei giorni: tutto {pc(s.sum(), 1)}; solo 7/10/2016 e marzo 2020 {pc(s[salti].sum(), 1)}; senza quelli {pc(s[~salti].sum(), 1)}; i 10 giorni migliori {pc(s.nlargest(10).sum(), 1)}")
    val = {}
    for _, q in t.iterrows():
        for k in (q.coppia[:3], q.coppia[3:]):
            d = val.setdefault(k, [0, 0.0, 0.0]); d[0] += 1; d[1] += 0.5 * q.netto_base; d[2] += 0.5 * q.lordo
    tot = 0.5 * t.netto_base.sum()
    dv = pd.DataFrame({k: dict(operazioni=d[0], netto_con_la_valuta=pc(d[1], 1), metà_per_valuta=pc(d[1] / 2, 1), quota_del_netto=pc(d[1] / 2 / tot, 1), lordo_metà=pc(d[2] / 2, 1)) for k, d in sorted(val.items())}).T
    scrivi("\n### Per valuta\n"); tab(dv)
    c = t.groupby("coppia").agg(operazioni=("lordo", "size"), lordo=("lordo", "sum"), netto=("netto_base", "sum"), differenza=("differenza", "mean"), lordo_medio=("lordo", "mean"))
    c[["lordo", "netto"]] *= 0.5
    for k in ("lordo", "netto"): c[k] = c[k].map(lambda z: pc(z, 1))
    for k in ("differenza", "lordo_medio"): c[k] = c[k].map(lambda z: pc(z, 3))
    scrivi("\n### Per coppia\n"); tab(c)
    lati = t.groupby("lato").agg(operazioni=("lordo", "size"), lordo_medio=("lordo", "mean"), netto_medio=("netto_base", "mean"))
    scrivi("\nPer verso: " + "; ".join(f"{'comprate' if l > 0 else 'vendute'} {int(r.operazioni)}, lordo {pc(r.lordo_medio, 4)}, netto {pc(r.netto_medio, 4)}" for l, r in lati.iterrows()))
(QUI / "tabelle.md").write_text("# Prova 005: tabelle\n" + "\n".join(out) + "\n")
