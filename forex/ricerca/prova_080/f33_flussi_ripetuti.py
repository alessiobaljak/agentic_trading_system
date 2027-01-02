"""Famiglia 33: gli ordini ai cambi di riferimento si ripetono da un giorno all'altro? Movimento della stessa finestra nei giorni prima contro quello di oggi; e quale movimento di oggi annuncia la finestra del cambio."""
from forex.ricerca.prova_080.f22_scansione import *
from forex.ricerca.prova_080.f16_forma import pend, BU
B = np.zeros(48, bool); B[BU] = True; Q = IN[:, None] & B
def m3(x, y): return [round(float(v), 3) for v in pend(np.clip(x / VG, -3, 3), y / VG, Q)], [round(float(pend(np.clip(x / VG, -3, 3), y / VG, Q & (GA == a)[:, None])[0]), 2) for a in range(2016, 2021)]
def sp(x, n): return np.vstack([np.full((n, 48), np.nan), x[:-n]])
if __name__ == "__main__":
    fin = {"15:30-15:57": (930, 957), "15:45-16:00": (945, 960), "13:00-13:15": (780, 795), "12:45-13:14": (765, 794), "9:55-10:00": (595, 600), "14:30-15:00": (870, 900), "8:00-8:30": (480, 510), "15:00-15:30": (900, 930)}
    for n, (a, b) in fin.items():
        f = lg(b) - lg(a); print(n, "ieri", *m3(sp(f, 1), f), "| media 5 giorni", *m3(sum(sp(f, k) for k in range(1, 6)) / 5 ** .5, f), "| 20", *m3(sum(sp(f, k) for k in range(1, 21)) / 20 ** .5, f))
    f = lg(957) - lg(930)
    for nome, x in (("notte 16:02-8:00", lg(480) - sp(lg(962), 1)), ("mattina 8-13", lg(780) - lg(480)), ("13:30-15", lg(900) - lg(810)), ("15:00-15:30", lg(929) - lg(900)), ("24 ore", lg(929) - sp(lg(929), 1)), ("5 giorni", lg(929) - sp(lg(929), 5)), ("dal primo del mese", None)):
        if x is None: p0 = pd.DataFrame(lg(929)); ini = p0.groupby([GG.year, GG.month]).transform("first").to_numpy(); x = (p0.to_numpy() - ini) / 3
        print("annuncia 15:30-15:57:", nome, *m3(x, f)); print("     annuncia 15:52-15:57:", nome, *m3(x, lg(957) - lg(952)))
    for a in (930, 940, 945, 950, 953): print("da 15:30 a", a % 60, "-> 15:57", *m3(lg(a - 1) - lg(a - 11), lg(957) - lg(a)))
