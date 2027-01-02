"""Prova 054: controllo a mano di tre operazioni a caso, rifatte dai minuti senza usare motore.py per i conti. Non stampa prezzi."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_054 import motore as M

rng = np.random.default_rng(M.SEME)
fra_ore = lambda f: (pd.Timestamp(f).tz_localize(M.NY) + pd.Timedelta(hours=12)).tz_convert("Europe/London").hour - 12 != 5
scelte = []
for coppia, voglio in (("EURUSD", "compra"), ("USDTRY", "vende"), ("GBPJPY", "cambio d'ora")):
    m = M.carica(coppia); s = M.segnali(m); cambio = dati.in_dollari(coppia[3:])
    o = M.operazioni(coppia, m, "A", s, cambio)
    if voglio == "compra": q = o[o.lato == 1]
    elif voglio == "vende": q = o[o.lato == -1]
    else: q = o[[fra_ore(f) for f in o.venerdi]]
    r = q.iloc[int(rng.integers(len(q)))]
    # rifatto da capo
    d = dati.minuti(coppia, range(2015, 2025)); d.index = d.index.tz_localize("UTC").tz_convert(M.NY)
    at = lambda g, h: pd.Timestamp(g).tz_localize(M.NY) + pd.Timedelta(hours=h)
    def prima(g, h):
        x = d.loc[at(g, h) - pd.Timedelta(minutes=30): at(g, h) - pd.Timedelta(minutes=1), "c"]
        return x.iloc[-1] if len(x) else np.nan
    f = r.venerdi
    gg = [g for g in pd.bdate_range(f - pd.Timedelta(days=150), f - pd.Timedelta(days=1)) if (g.month, g.day) not in ((12, 25), (1, 1))]
    ch = [(g, prima(g, 16)) for g in gg]; ch = [(g, p) for g, p in ch if p == p]
    var = [np.log(b[1] / a[1]) for a, b in zip(ch, ch[1:]) if b[0] >= gg[-60]]
    sig = np.std(var, ddof=1) * 5 ** .5
    pp = prima(f - pd.Timedelta(days=7), 16); pp = pp if pp == pp else prima(f - pd.Timedelta(days=8), 16)
    z = np.log(prima(f, 15) / pp) / sig; lato = -1 if z >= 1 else (1 if z <= -1 else 0)
    e = d.loc[at(f, 15) + pd.Timedelta(minutes=1):].iloc[0]; te = d.loc[at(f, 15) + pd.Timedelta(minutes=1):].index[0]
    lun = f + pd.Timedelta(days=3)
    while (lun.month, lun.day) in ((12, 25), (1, 1)): lun += pd.Timedelta(days=1)
    u = d.loc[at(lun, 9):].iloc[0]; tu = d.loc[at(lun, 9):].index[0]
    compra_t = te if lato > 0 else tu
    diff = float(spese.differenza(coppia, [compra_t.tz_convert("UTC")], M.forti([compra_t.tz_convert("UTC").tz_localize(None)]))[0])
    sc = spese.scarto(coppia)
    if lato > 0: ein, out = e.o * (1 + diff) * (1 + sc), u.o * (1 - sc)
    else: ein, out = e.o * (1 - sc), u.o * (1 + diff) * (1 + sc)
    def fx(g):
        if coppia[3:] == "USD": return 1.0
        gio = dati.giorni("USD" + coppia[3:])["c"]; return 1 / gio[gio.index < pd.Timestamp(g.date())].iloc[-1]
    netto = lato * (out / ein - 1) * fx(tu) / fx(te)
    t = spese.tassi(); ng = [g for g in (f, f + pd.Timedelta(days=3)) if at(g, 17) > te and at(g, 17) <= tu]
    marg = {"TRY": .04}.get(coppia[3:], .0075)
    inte = sum((lato * (t.loc[g, coppia[:3]] - t.loc[g, coppia[3:]]) - marg) / 360 for g in ng)
    ok = (lato == r.lato and abs(netto - r.netto_prezzo) < 1e-10 and abs(inte - r.interessi) < 1e-12)
    scelte.append(f"| {voglio} | {coppia} | {f.date()} | {'compra' if lato > 0 else 'vende'} | {z:+.2f} | {te:%a %H:%M} | {tu:%a %d/%m %H:%M} | "
                  f"{diff*1e4:.2f} | {sc*1e4:.2f} | {len(ng)} | {inte*1e4:+.3f} | {netto*1e4:+.2f} | {'sì' if ok else 'NO'} |")
    del d, m
testa = "| Caso | Coppia | Venerdì | Lato | z | Entrata (New York) | Uscita (New York) | Differenza (punti base) | Scarto per ordine | Notti | Interessi (pb) | Netto senza interessi (pb) | Uguale al motore |\n|" + "---|" * 13
(M.QUI / "controllo_mano.md").write_text(testa + "\n" + "\n".join(scelte) + "\n")
print("\n".join(scelte))
