"""Tre operazioni a caso (seme 5), rifatte dai file grezzi senza le funzioni di prova005. I prezzi vanno solo in dati/p005/."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_005 import prova005 as p

QUI = Path(__file__).parent
rng = np.random.default_rng(5)
tab = pd.read_csv(QUI.parent / "differenze.csv")
tassi = pd.read_csv(QUI.parent / "tassi.csv", index_col=0, parse_dates=True)
scelte = []
while len(scelte) < 3:
    c = p.COPPIE[rng.integers(28)]; x = p.prepara(c); n = int(rng.integers(len(x["giorni"])))
    conta = dict(senza_P_o_rendimenti=0, senza_minuti_19_15=0, lati_non_messi=0, due_livelli_stesso_minuto=0)
    op = p.candidati(c, x, n, 2.0, True, conta)
    if op:
        p.risultato(op, x); scelte.append(op[0])


def grezzo(c, anni):
    d = pd.concat([pd.read_parquet(QUI.parent / "dati" / "minuti" / f"{c}_{a}.parquet") for a in anni]).sort_index()
    d.index = d.index.tz_localize("UTC").tz_convert("America/New_York")
    return d


def differenza_a_mano(c, t):
    r = tab[(tab.coppia == c) & (tab.giorno == t.dayofweek) & (tab.ora == t.hour)].set_index("anno").media
    return max(r.get(t.year, 0), r.median()) + 0.0001


if "--dopo" in sys.argv:      # controllo aggiunto dopo il calcolo: le prime tre erano tutte vendute, senza stop e senza notte
    t = pd.DataFrame(pd.read_pickle(QUI.parent / "dati" / "p005" / "stato.pkl")["acc"]["A"])
    scelte = [t[t["stop"] & (t.lato == l)].sample(1, random_state=5).iloc[0].to_dict() for l in (1, -1)]
    n = t[(t.gx > t.giorno) & (t.notte_pagata > 0)].sample(1, random_state=5).iloc[0]
    gg = pd.bdate_range(n.giorno, n.gx - pd.Timedelta(days=1))
    tutti = tassi.reindex(pd.date_range(tassi.index[0], "2024-12-31")).ffill().shift(1) / 100
    m = max(spese.MARGINE.get(n.coppia[:3], .0075), spese.MARGINE.get(n.coppia[3:], .0075))
    v = sum((n.lato * (tutti.loc[x, n.coppia[:3]] - tutti.loc[x, n.coppia[3:]]) - m) / 360 * (3 if x.dayofweek == (3 if n.coppia == "USDCAD" else 2) else 1) for x in gg)
    print(f"### Notte: {n.coppia} {n.giorno.date()} -> {n.gx.date()}, lato {int(n.lato)}\n- a mano pagata {max(-v, 0) * n.camb:.6%}, programma {n.notte_pagata:.6%}")
for q in scelte:
    c, g = q["coppia"], q["giorno"]
    d = grezzo(c, [a for a in (g.year - 1, g.year) if a >= 2016])
    ch = {}
    for gg in pd.bdate_range(g - pd.Timedelta(days=100), g - pd.Timedelta(days=1)):
        if (gg.month, gg.day) in [(12, 25), (1, 1)]: continue
        fine = pd.Timestamp(f"{gg.date()} 17:00", tz="America/New_York")
        pezzo = d.loc[fine - pd.Timedelta(days=3 if gg.dayofweek == 0 else 1):fine - pd.Timedelta(minutes=1)]
        pezzo = pezzo[pezzo.index >= pd.Timestamp(f"{(gg - pd.Timedelta(days=1)).date()} 17:00", tz="America/New_York")]
        ch[gg] = pezzo.c.iloc[-1] if len(pezzo) >= 60 else np.nan
    s = pd.Series(ch).iloc[-51:]
    r = (s / s.shift(1) - 1).iloc[1:]
    P = s.iloc[-1]; su, giu = P * (1 + r.mean() + 2 * r.std()), P * (1 + r.mean() - 2 * r.std())
    ieri = (g - pd.Timedelta(days=1)).date()
    w = d.loc[pd.Timestamp(f"{ieri} 19:00", tz="America/New_York"):pd.Timestamp(f"{g.date()} 14:59", tz="America/New_York")]
    lato = q["lato"]; livello = su if lato > 0 else giu
    tocca = (w.h >= su) if lato > 0 else (w.l <= giu)
    te = w.index[tocca][0]; m = w.loc[te]; E0 = max(m.o, livello) if lato > 0 else min(m.o, livello)
    dopo = d.loc[te:pd.Timestamp(f"{g.date()} 15:59", tz="America/New_York")]
    st = dopo.l <= P if lato > 0 else dopo.h >= P
    if st.any():
        tx = dopo.index[st][0]; X0 = P if tx == te else (min(dopo.o[tx], P) if lato > 0 else max(dopo.o[tx], P))
    else:
        tx = d.index[d.index >= pd.Timestamp(f"{g.date()} 16:00", tz="America/New_York")][0]; X0 = d.o[tx]
    sc = spese.scarto(c); dif = differenza_a_mano(c, te if lato > 0 else tx)
    fin = lambda t: (t.hour, t.minute) >= (8, 30) and (t.hour, t.minute) < (8, 35) or (t.hour, t.minute) >= (14, 0) and (t.hour, t.minute) < (14, 5)
    me, mx = 3 if fin(te) else 1, 3 if fin(tx) else 1
    dif *= max(me, mx)
    ent = E0 * (1 + dif) * (1 + sc * me) if lato > 0 else E0 * (1 - sc * me)
    usc = X0 * (1 - sc * mx) if lato > 0 else X0 * (1 + dif) * (1 + sc * mx)
    netto = lato * (usc / ent - 1) * q["camb"]
    print(f"### {c} {g.date()} {'comprata' if lato > 0 else 'venduta'}")
    print(f"- a mano: entrata {te:%d/%m %H:%M} New York, uscita {tx:%d/%m %H:%M} ({'stop' if st.any() else 'ore 16'}); programma: {pd.Timestamp(q['te'])} -> {pd.Timestamp(q['tx'])} (ora di Greenwich), stop {q['stop']}")
    print(f"- soglie su P: +{su / P - 1:.4%} / {giu / P - 1:.4%}; entrata grezza su livello {E0 / livello - 1:+.4%}; uscita grezza su P {X0 / P - 1:+.4%}")
    print(f"- differenza {dif:.4%} (programma {q['differenza']:.4%}), scarto {sc * (me + mx):.4%} (programma {q['scarto']:.4%}), interessi 0 (nessuna notte: programma {q['notte_pagata']:.4%}/{q['notte_incassata']:.4%})")
    print(f"- netto sulla posizione: a mano {netto:+.6%}, programma {q['netto_base']:+.6%}; lordo {q['lordo']:+.4%}")
    with open(QUI.parent / "dati" / "p005" / "controllo_prezzi.txt", "a") as f:
        f.write(f"{c} {g.date()} P={P} su={su} giu={giu} E={E0} X={X0} entrata={ent} uscita={usc}; programma P={q['P']} E={q['E']} X={q['X']} ent={q['entrata_eff']} usc={q['uscita_eff']}\n")
