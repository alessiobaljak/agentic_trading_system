"""Prova 015: ricalcolo indipendente, dai minuti e dalle tabelle, di tre operazioni candidate scelte a caso (seme 15). Non stampa prezzi."""
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import PRINCIPALI, INCROCI, TUTTE

NY = "America/New_York"
rng = np.random.default_rng(15)
T = pd.read_csv("forex/ricerca/differenze.csv")
R = pd.read_csv("forex/ricerca/tassi.csv", index_col=0, parse_dates=True)


def diff(cp, u):
    t = u.tz_localize("UTC").tz_convert(NY)
    g = T[(T.coppia == cp) & (T.giorno == t.dayofweek) & (T.ora == t.hour)].set_index("anno")["media"]
    v = max(g.get(t.year, g.median()), g.median()) + 0.0001
    for z, ore in [(NY, [(8, 30), (10, 0), (14, 0)]), ("Europe/London", [(7, 0), (12, 0)]), ("Europe/Berlin", [(14, 15)])]:
        x = u.tz_localize("UTC").tz_convert(z)
        if any(abs(x.hour * 60 + x.minute - h * 60 - m) <= 5 for h, m in ore):
            return v * 3, 3
    return v, 1


def tasso(v, giorno):
    return R[v][:giorno - pd.Timedelta(days=1)].dropna().iloc[-1] / 100


scelte = rng.choice(PRINCIPALI + INCROCI, 3, replace=False)
for cp in scelte:
    r = pd.read_pickle(f"forex/ricerca/dati/p015/cand_{cp}_C_1.pkl")
    op = r.iloc[int(rng.integers(len(r)))]
    d = dati.minuti(cp)
    ny = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
    da = op.sig - pd.Timedelta(days=60)
    w = d[(d.index >= da) & (d.index <= op.t_out + pd.Timedelta(days=1))]
    barre = {}
    for ts, k, riga in zip(w.index, ny[d.index.get_indexer(w.index)], w.to_numpy()):
        chiave = (k.date(), k.hour // 4)
        b = barre.setdefault(chiave, [riga[0], riga[1], riga[2], riga[3], 0])
        b[1], b[2], b[3], b[4] = max(b[1], riga[1]), min(b[2], riga[2]), riga[3], b[4] + 1
    val = []
    for (g, s), b in sorted(barre.items()):
        fine = (pd.Timestamp(g) + pd.Timedelta(hours=4 * (s + 1) - 7)).tz_localize(NY).tz_convert("UTC").tz_localize(None)
        if b[4] >= 60:
            val.append((fine, b))
    j = [f for f, _ in val].index(op.sig)
    prima = [b for _, b in val[j - 55:j]]
    chiusa = val[j][1][3]
    margine = chiusa / max(b[1] for b in prima) - 1 if op.lato > 0 else 1 - chiusa / min(b[2] for b in prima)
    atr = None
    tr = [max(val[i][1][1] - val[i][1][2], abs(val[i][1][1] - val[i - 1][1][3]), abs(val[i][1][2] - val[i - 1][1][3])) for i in range(j - 150, j + 1)]
    atr = np.mean(tr[:20])
    for x in tr[20:]:
        atr += (x - atr) / 20
    t_prev = op.sig + pd.Timedelta(hours=1) if op.sig.tz_localize("UTC").tz_convert(NY).hour == 17 else op.sig
    dopo = d[d.index >= t_prev]
    t_in = dopo.index[0]
    d_in, n_in = diff(cp, t_in)
    o_in = dopo["o"].iloc[0]
    entrata = o_in * (1 + d_in) if op.lato > 0 else o_in
    livello = entrata - op.lato * 2 * atr
    quando = None
    for i in range(j + 1, len(val)):
        f, b = val[i]
        if f <= t_in:
            continue
        p20 = [x for _, x in val[i - 20:i]]
        if (b[3] < min(x[2] for x in p20)) if op.lato > 0 else (b[3] > max(x[1] for x in p20)):
            quando = f
            break
    uscita = None
    for ts, o, h, l, c in dopo.itertuples():
        if quando is not None and ts >= quando:
            uscita, x, motivo = ts, o, 0
            break
        dm, _ = diff(cp, ts) if op.lato < 0 else (0, 0)
        if (l <= livello) if op.lato > 0 else (h * (1 + dm) >= livello):
            uscita, motivo = ts, 1
            x = min(o, livello) if op.lato > 0 else max(o, livello / (1 + dm))
            break
    d_out, n_out = diff(cp, uscita)
    sc = 0.00002 if {cp[:3], cp[3:]} <= set("USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()) else 0.0001
    notti, interessi = 0, 0.0
    for g in pd.bdate_range(t_in.normalize() - pd.Timedelta(days=1), uscita.normalize() + pd.Timedelta(days=1)):
        c17 = (g + pd.Timedelta(hours=17)).tz_localize(NY).tz_convert("UTC").tz_localize(None)
        if t_in < c17 <= uscita:
            n = 3 if g.dayofweek == (3 if cp in ("USDCAD", "USDTRY") else 2) else 1
            m = 0.0075
            notti += n
            interessi += (op.lato * (tasso(cp[:3], g) - tasso(cp[3:], g)) - m) / 360 * n
    lordo = op.lato * (x / o_in - 1)
    print(f"{cp} lato {int(op.lato)}; candela del segnale chiude {op.sig}; chiusura oltre il canale delle 55 di {margine:.4%}; protezione a {abs(entrata - livello) / entrata:.4%}")
    print(f"  entrata {t_in} (programma {op.t_in}); uscita {uscita} per {'canale' if motivo == 0 else 'protezione'} (programma {op.t_out}, motivo {int(op.motivo)})")
    print(f"  differenza entrata {d_in:.5%}/{op.d_in:.5%} (x{n_in}), uscita {d_out:.5%}/{op.d_out:.5%} (x{n_out}); scarto {sc * n_in:.4%}+{sc * n_out:.4%}; notti {notti}, interessi {interessi:.5%}")
    print(f"  scostamenti: distanza {abs(abs(entrata - livello) / entrata - op.dist):.2e}, prezzo entrata {abs(o_in / op.pe - 1):.2e}, prezzo uscita {abs(x / op.px - 1):.2e}; lordo {lordo:+.4%}")
