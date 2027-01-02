"""Controllo a mano di tre operazioni scelte a caso (seme 45) della versione A, rifatte dai minuti senza il motore, poi confrontate con il motore.
I prezzi vanno solo nel file di passaggio in dati/p045 (mai nel repository)."""
from calcolo import *
import random

D = QUI.parent / "dati" / "p045"
r = rendimenti()
pc = pesi_coppie(pesi_valute(r, "A"))
random.seed(45)
attive = [(k, c) for c in sorted(pc) for k in range(len(MESI) - 1) if pc[c][k] != 0]
davanti = [x for x in attive if x[1].startswith("USD") and pc[x[1]][x[0]] < 0]
dietro = [x for x in attive if x[1].endswith("USD") and pc[x[1]][x[0]] > 0]
scelte = [random.choice(davanti), random.choice(dietro)]
scelte.append(random.choice([x for x in attive if x not in scelte]))
tassi = pd.read_csv(QUI.parent / "tassi.csv", index_col=0, parse_dates=True).sort_index()
ev = eventi_forti()
fuori = []
for k, c in scelte:
    m = dati.minuti(c)
    info = prepara(c, ev)
    ist, pre, gio = [], [], []
    for mese in (MESI[k], MESI[k + 1]):
        for g in CAL[(CAL.year == mese.year) & (CAL.month == mese.month)]:
            t = pd.Timestamp(f"{g.date()} 11:00", tz=NY).tz_convert("UTC").tz_localize(None)
            f = m[(m.index >= t) & (m.index < t + pd.Timedelta(minutes=30))]
            if len(f): ist.append(f.index[0]); pre.append(f.o.iloc[0]); gio.append(g); break
    lato = int(np.sign(pc[c][k]))
    giorni_tenuti = CAL[(CAL >= gio[0]) & (CAL < gio[1])]
    interessi, notti_tot = 0.0, 0
    for g in giorni_tenuti:
        riga = tassi[tassi.index <= g - pd.Timedelta(days=1)].iloc[-1] / 100
        n = 3 if g.dayofweek == (3 if c in ("USDCAD", "USDTRY") else 2) else 1
        notti_tot += n
        interessi += (lato * (riga[c[:3]] - riga[c[3:]]) - 0.0075) / 360 * n
    motore = sum(info["notte_su" if lato > 0 else "notte_giu"][CAL.get_loc(g)] for g in giorni_tenuti)
    d = spese.differenza(c, [ist[0] if lato > 0 else ist[1]], [False])[0]
    fuori.append(f"{c} {MESI[k]} lato {lato:+d}\n  entrata {ist[0]} GMT = {ist[0].tz_localize('UTC').tz_convert(NY):%H:%M} NY; uscita {ist[1]} GMT = {ist[1].tz_localize('UTC').tz_convert(NY):%H:%M} NY\n"
                 f"  prezzi entrata {pre[0]} uscita {pre[1]}; motore {info['prezzo'][k]} {info['prezzo'][k+1]}\n"
                 f"  variazione nel verso {lato*(pre[1]/pre[0]-1):+.5f}; differenza {d:.6f} (motore {info['diff'][k if lato>0 else k+1]:.6f}); scarto per ordine {spese.scarto(c)}\n"
                 f"  notti {notti_tot}; interessi a mano {interessi:+.6f}, motore {motore:+.6f}")
(D / "controllo_mano.txt").write_text("\n".join(fuori) + "\n")
print("\n".join(fuori))
