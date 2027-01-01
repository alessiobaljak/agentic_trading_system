"""python3 -m forex.ricerca.prova_003.esegui : tre versioni, esame, tabelle in esito.txt, righe in varianti.csv."""
import time
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as E
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_003 import calcolo as C

out = []; w = lambda *a: out.append(" ".join(str(x) for x in a))
ops = {v: C.operazioni(v) for v in C.VERSIONI}; ser = {v: C.serie(ops[v]) for v in ops}
for s in ser.values(): controlla_serie(s)
sh = [E.sharpe(s) for s in ser.values()]
pc = lambda x: f"{100*x:+.2f}%"
for v, d in ops.items():
    s = ser[v]; r = E.esame(s, sh)
    s.rename("netto").rename_axis("giorno").to_csv(C.QUI / f"serie_{v}.csv", float_format="%.9f")
    d[["giorno", "coppia", "gamba", "lato", "entrata", "uscita", "quota", "lordo", "differenza", "scarto", "netto"]].to_csv(C.QUI / f"operazioni_{v}.csv", index=False, float_format="%.8f")
    anni = s.index.year; q = d.quota
    w("\n=== versione", v, "===", r["scritta"])
    w(f"operazioni {len(d)} ({len(d)/9:.0f} l'anno) | rendimento/anno {pc(r['rendimento_annuo'])} | discesa {pc(r['discesa_max'])} | Sharpe {r['sharpe']:.2f} | t robusto {r['t_robusto']:.2f} | probabilita {r['probabilita']:.3f} | giorni {r['giorni']} efficaci {r['giorni_efficaci']} | versioni {r['versioni']}")
    w(f"conto finale {10000*np.prod(1+s):.0f} $ | somma giorni {pc(s.sum())}")
    y = lambda c: (d[c] * q).groupby(d.giorno.dt.year).sum()
    tab = pd.DataFrame({"netto_composto": pd.Series(r["per_anno"]), "somma": s.groupby(anni).sum(), "lordo": y("lordo"), "differenza": y("differenza"), "scarto": y("scarto"), "notte_pagata": 0.0, "notte_incassata": 0.0, "operazioni": d.groupby(d.giorno.dt.year).size()})
    w((tab.assign(**{c: tab[c] * 100 for c in tab.columns[:-1]})).round(2).to_string())
    for chiave in ["coppia", "gamba"]:
        g = d.assign(L=d.lordo * q, D=d.differenza * q, S=d.scarto * q, N=d.netto * q).groupby(chiave)
        t = (g[["L", "D", "S", "N"]].sum() * 100).round(2); t["operazioni"] = g.size()
        t["lordo_pb_op"] = (g.lordo.mean() * 1e4).round(2); t["spese_pb_op"] = ((g.differenza.mean() + g.scarto.mean()) * 1e4).round(2); t["netto_pb_op"] = (g.netto.mean() * 1e4).round(2)
        w("per", chiave, "(somme in % del conto, 9 anni)\n" + t.to_string())
    # per valuta: il dollaro sta in tutte le coppie; l'altra valuta e' quella che conta
    val = (d.netto * q).groupby(d.coppia.str.replace("USD", "")).sum()
    w("quota del netto per valuta contro dollaro:", {k: f"{100*x:+.1f}% del conto" for k, x in val.items()})
    nn = (d.netto * q).groupby([d.gamba, d.giorno.dt.year]).sum().unstack(0) * 100
    w("netto per gamba e anno (% conto)\n" + nn.round(2).to_string())
    gr = (d.lordo * q).groupby([d.gamba, d.giorno.dt.year]).sum().unstack(0) * 100
    w("lordo per gamba e anno\n" + gr.round(2).to_string())
    w("giorni peggiori:", {g: pc(s.get(pd.Timestamp(g), 0)) for g in ["2016-10-07", "2019-01-03", "2024-08-05"]}, "| peggior giorno", s.idxmin().date(), pc(s.min()))
    dd = C.serie(d, extra=d.differenza); rd = E.esame(dd, sh)
    w(f"differenza doppia: rendimento/anno {pc(rd['rendimento_annuo'])}, Sharpe {rd['sharpe']:.2f}, anni in perdita {rd['anni_in_perdita']}")
    lr = C.serie(d, "lordo"); rl = E.esame(lr, sh)
    w(f"senza spese (solo informazione): rendimento/anno {pc(rl['rendimento_annuo'])}, Sharpe {rl['sharpe']:.2f}, t {rl['t_robusto']:.2f}, anni in perdita {rl['anni_in_perdita']}")
    z = s[s.index.year != 2023]; rz = E.esame(z, sh, periodo_di_sviluppo=False)
    w(f"senza il 2023: rendimento/anno {pc(rz['rendimento_annuo'])}, Sharpe {rz['sharpe']:.2f}, t {rz['t_robusto']:.2f}")
    attese = len(dati.calendario()) * len(C.VERSIONI[v][0]) * len(C.VERSIONI[v][1])
    sg = d.groupby(["gamba", d.giorno.dt.year]).size().unstack(0); att = pd.Series(dati.calendario().year).value_counts().sort_index() * len(C.VERSIONI[v][0])
    w(f"gambe saltate {attese-len(d)} su {attese}; per anno:", sg.rsub(att, axis=0).sum(axis=1).astype(int).to_dict())
    w(f"uscite oltre 5 minuti: {int(d.ritardata.sum())}; uscite prima (niente prezzi fino alle 16:59): {int(d.anticipata.sum())}; ordini con spesa x3: {int((d.scarto > 2.5*d.coppia.map(C.spese.scarto)).sum())} gambe")
    # leva massima all'apertura: tutte le gambe di un blocco sul conto di quel momento
    prima = d.assign(n=d.netto * q)
    mat = prima[prima.gamba != "pomeriggio"].groupby("giorno").n.sum()
    leva = len(C.VERSIONI[v][0]) * C.VERSIONI[v][2]
    w(f"leva nominale {leva:.2f}; massima stimata all'apertura dopo perdite nel giorno {leva/(1+min(0, mat.min())):.3f}")
    riga = f"{pd.Timestamp.now(tz='UTC').isoformat(timespec='seconds')},{v},versione,{len(d)},{r['rendimento_annuo']:.5f},{r['discesa_max']:.5f},{r['sharpe']:.3f},{r['t_robusto']:.3f},{r['probabilita']:.3f},{len(r['anni_in_perdita'])},\"{r['scritta']}\""
    f = C.QUI / "varianti.csv"
    if not f.exists(): f.write_text("ora_utc,versione,tipo,operazioni,rendimento_annuo,discesa_max,sharpe,t_robusto,probabilita,anni_in_perdita,esito\n")
    with f.open("a") as h: h.write(riga + "\n")
# controllo di spesa, non e' una versione: tripla spesa sull'entrata del mattino di GBPUSD in tutti i giorni dal 2020
d = ops["A"]; sel = (d.coppia == "GBPUSD") & (d.gamba == "mattina") & (d.giorno.dt.year >= 2020)
from forex.ricerca import spese
extra = pd.Series(0.0, index=d.index)
extra[sel] = spese.differenza("GBPUSD", d.entrata[sel]) + 2 * spese.scarto("GBPUSD")   # (3-1) x (meta' differenza + scarto)
s = C.serie(d, extra=extra); r = E.esame(s, sh)
w(f"\ncontrollo di spesa su A (07:00 di Londra x3 dal 2020): rendimento/anno {pc(r['rendimento_annuo'])}, Sharpe {r['sharpe']:.2f}, t {r['t_robusto']:.2f}, anni in perdita {r['anni_in_perdita']}")
(C.QUI / "esito.txt").write_text("\n".join(out) + "\n")
print("\n".join(l for l in out if l.startswith(("\n===", "operazioni", "differenza doppia", "senza", "gambe", "uscite", "controllo", "conto"))))
