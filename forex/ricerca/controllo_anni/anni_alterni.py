"""Cercare nel 2016-2020 e giudicare nel 2021-2024, oppure cercare in anni alterni: quanto di quello che si trova resta? Controllo sul metodo, non una prova: niente regole nuove.
Usa le regole gia' calcolate della prova 44 (indicatori su candele, 28 coppie insieme, netto anno per anno). Per ogni modo di dividere i nove anni in cinque da cercare e quattro da giudicare si
scelgono le 100 regole col rapporto medio/variabilita' annua piu' alto negli anni cercati e si guarda quanto rendono, negli anni giudicati, meglio della media delle regole con la stessa candela.
    PYTHONPATH=. python3 -m forex.ricerca.controllo_anni.anni_alterni      scrive anni_alterni.csv"""
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).parent; ANNI = [str(a) for a in range(2016, 2025)]
d = pd.read_csv(QUI.parent / "prova_044" / "varianti.csv.gz"); d = d[d.codice.str.match(r"^(1g|4h|1h|2h):") & (d.aperture >= 300)].dropna(subset=ANNI); righe = []
for candela, g in d.groupby(d.codice.str.split(":").str[0]):
    Y = g[ANNI].to_numpy(float); M = Y - Y.mean(0)
    for te in combinations(range(9), 4):
        tr = [i for i in range(9) if i not in te]; voto = Y[:, tr].mean(1) / (Y[:, tr].std(1) + 0.01); top = np.argsort(-voto)[:100]; t = list(te)
        r = pd.Series(voto).corr(pd.Series(Y[:, t].mean(1)), method="spearman"); tutti = (Y[top][:, tr] > 0).all(1)
        righe.append((candela, len(g), "".join("G" if i in te else "C" for i in range(9)), r, Y[top][:, tr].mean(), Y[top][:, t].mean(), M[top][:, t].mean(), (Y[top][:, t] > 0).all(1).mean(), tutti.mean()))
q = pd.DataFrame(righe, columns="candela regole divisione legame cercati giudicati giudicati_meno_media quattro_su_quattro cinque_su_cinque".split()); q.to_csv(QUI / "anni_alterni.csv", index=False, float_format="%.5f")
for c, g in q.groupby("candela"):
    for nome, s in (("2016-2020 -> 2021-2024", "CCCCCGGGG"), ("2020-2024 -> 2016-2019", "GGGGCCCCC"), ("anni alterni", "CGCGCGCGC")):
        x = g[g.divisione == s].iloc[0]; print(c, x.regole, f"{nome:24s} legame {x.legame:+.2f}  cercati {x.cercati*100:+.1f}  giudicati {x.giudicati*100:+.1f}  sopra la media {x.giudicati_meno_media*100:+.1f}  4 su 4 {x.quattro_su_quattro*100:.0f}%  (posto per legame {int((g.legame > x.legame).sum()) + 1} su 126)")
    print(c, "media di tutte le 126 divisioni: legame", round(g.legame.mean(), 2), "giudicati", round(g.giudicati.mean() * 100, 1), "sopra la media", round(g.giudicati_meno_media.mean() * 100, 1), "4 su 4", round(g.quattro_su_quattro.mean() * 100))
