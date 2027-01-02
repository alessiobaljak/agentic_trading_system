"""Prova 081, ventiduesimo giro: il misto fra valute per famiglie (fondi, ritorno, dati di fiducia), pesi uguali, lentezza, con i giorni di fine mese e senza."""
import numpy as np, pandas as pd, contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from forex.ricerca.prova_081.esplora_19 import Z, bloccoA, bloccoC
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, CAL, prezzi, riga, tabella, quote, z, sh, prova
P = prezzi(11); r = P.diff(); dol = -r[G10].mean(axis=1); V = lab.vol()
bd = r[G10].mul(dol, axis=0).ewm(halflife=120, min_periods=40).mean().div((dol ** 2).ewm(halflife=120, min_periods=40).mean(), axis=0); f = lambda x: z(x[[c for c in G10 if c in x]]).clip(-2.5, 2.5).reindex(columns=G10).fillna(0.0)
Z["residuo63"] = f(-(r[G10] - bd.mul(dol, axis=0)).rolling(63).sum() / V[G10]); SOFT = r"PMI|ISM|Confidence|Sentiment|ZEW|Ifo"
g8 = ["EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"]
for k in (21, 42, 63, 126): Z[f"fiducia{k}"] = f(sg.indice_sorprese(k, 1, "sorpresa", SOFT)[g8]); Z[f"dati{k}"] = f(sg.indice_sorprese(k)[g8]); Z[f"duri{k}"] = f(sg.indice_sorprese(k, 1, "sorpresa", r"^(?!.*(PMI|ISM|Confidence|Sentiment|ZEW|Ifo))")[g8]); Z[f"fiducia forti{k}"] = f(sg.indice_sorprese(k, 2, "sorpresa", SOFT)[g8])
FAM = {"fondi": ["gestori", "veloci"], "ritorno": ["media60", "media130", "valore3", "residuo63"], "fiducia": ["fiducia63"]}
def fam(n): s = sum(Z[k] for k in FAM[n]); return s / s.stack().std()
if __name__ == "__main__":
    R = []
    for k in (21, 42, 63, 126):
        for n in ("fiducia", "dati", "duri", "fiducia forti"): R.append(riga(f"{n}{k}", quote(Z[f"{n}{k}"], lisciato=5)))
    for n in FAM: R.append(riga(f"famiglia {n}", quote(fam(n), lisciato=8)))
    X = pd.DataFrame({n: prova(quote(fam(n), lisciato=8)) for n in FAM}); print(X.corr().round(2).to_string())
    for p in ((1, 1, 0), (1, 1, 1), (1, 1, .5), (1, 2, 1), (2, 1, 1), (0, 1, 1), (1, 0, 1)):
        for L in (3, 8, 15): R.append(riga(f"fondi{p[0]} ritorno{p[1]} fiducia{p[2]} liscio{L}", quote(fam("fondi") * p[0] + fam("ritorno") * p[1] + fam("fiducia") * p[2], lisciato=L)))
    print(tabella(R))
    from forex.ricerca.prova_081.mese import posto
    k, n = posto(); B = quote(fam("fondi") + fam("ritorno") + fam("fiducia"), lisciato=8); x, d = prova(B, 11, True); lor = d.prezzo + d.interesse; att = (k >= -2) | (n <= 5); print("misto nei giorni di fine mese", round(sh(lor[att]), 2), "negli altri", round(sh(lor[~att]), 2))
