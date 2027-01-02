"""Prova 50: controllo a mano di tre operazioni scelte a caso (seme 50), rifatte con un conto separato dal motore. Stampa solo a schermo.
Uso: PYTHONPATH=. python3 forex/ricerca/prova_050/controllo.py"""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_050 import motore as M

rng = np.random.default_rng(50)
giorni = pd.bdate_range("2016-01-01", "2024-12-31")
scelte = []
for nome, voglio in ((str(rng.choice(TUTTE)), "compra"), (str(rng.choice(TUTTE)), "vendi_protezione"), ("EURHUF", "notte")):
    cp = M.carica(nome)
    df, _ = M.operazioni(cp, "A", giorni)
    df = M.spese_di(cp, df, cambio=dati.in_dollari(nome[3:]))
    if voglio == "compra": f = df[(df.lato > 0) & (df.motivo == "tempo")]
    elif voglio == "vendi_protezione": f = df[(df.lato < 0) & (df.motivo == "protezione")]
    else: f = df[df.giorno != df.giorno_uscita]
    if not len(f): print(nome, voglio, "nessun caso"); continue
    r = f.iloc[int(rng.integers(len(f)))]
    zona = "Europe/London" if r.sessione == 0 else "America/New_York"
    te, tu = M.istanti([r.te])[0], M.istanti([r.tu])[0]
    loc = lambda x: x.tz_localize("UTC").tz_convert(zona)
    d = dati.minuti(nome)
    g = loc(te).normalize().tz_localize(None)
    u = lambda hm: pd.Timestamp(f"{g.date()} {hm}").tz_localize(zona).tz_convert("UTC").tz_localize(None)
    fascia = d[(d.index >= u("08:00")) & (d.index < u("09:00"))]
    H, L = fascia.h.max(), fascia.l.min()
    # ricerca a mano, un minuto alla volta
    lato = None
    for i, b in d[(d.index >= u("09:00")) & (d.index < u("12:00"))].iterrows():
        if b.h > H: lato, ei, E = 1, i, max(H, b.o); break
        if b.l < L: lato, ei, E = -1, i, min(L, b.o); break
    fine = u("16:00" if r.sessione == 0 else "15:00")
    for i, b in d[d.index >= ei].iterrows():
        if i >= fine: xi, X, m = i, b.o, "tempo"; break
        if lato > 0 and b.l <= L: xi, X, m = i, min(L, b.o), "protezione"; break
        if lato < 0 and b.h >= H: xi, X, m = i, max(H, b.o), "protezione"; break
    compra = ei if lato > 0 else xi
    forte = M.forti(M.in_minuti([ei, xi, compra]))
    diff = spese.differenza(nome, [compra], [forte[2]])[0]
    s = spese.scarto(nome); s1, s2 = s * (3 if forte[0] else 1), s * (3 if forte[1] else 1)
    netto = (X * (1 - s2) / (E * (1 + diff) * (1 + s1)) - 1) if lato > 0 else (1 - X * (1 + diff) * (1 + s2) / (E * (1 - s1)))
    inte = 0.0; ge, gu = M.giorno_di_scambio(M.in_minuti([ei, xi]))
    if ge != gu:
        tassi = spese.tassi()
        for giorno in pd.date_range(ge, gu - pd.Timedelta(days=1)):
            if giorno.dayofweek > 4: continue
            t = tassi.loc[:giorno].iloc[-1]; margine = max(spese.MARGINE.get(nome[:3], .0075), spese.MARGINE.get(nome[3:], .0075))
            inte += (lato * (t[nome[:3]] - t[nome[3:]]) - margine) / 360 * (3 if giorno.dayofweek == (3 if nome in spese.GIOVEDI else 2) else 1)
    print(f"--- {nome} {voglio} sessione {r.sessione} giorno {g.date()} fascia {len(fascia)} minuti H {H} L {L}")
    print(f"mano: lato {lato} entrata {loc(ei)} a {E}; uscita {loc(xi)} a {X} ({m}); giorni di scambio {ge.date()} {gu.date()}")
    print(f"mano: diff {diff:.6f} scarti {s1:.6f} {s2:.6f} forti {forte.tolist()} netto prezzo {netto:.6f} interessi {inte:.6f}")
    print(f"motore: lato {r.lato} entrata {loc(te)} a {r.E}; uscita {loc(tu)} a {r.X} ({r.motivo}); diff {r.d:.6f} netto {r.netto:.6f} notte {r.notte:.6f} fx {r.fx:.6f}")
    print(d[(d.index >= ei - pd.Timedelta(minutes=2)) & (d.index <= ei)].to_string())
    print(d[(d.index >= xi - pd.Timedelta(minutes=1)) & (d.index <= xi)].to_string())
