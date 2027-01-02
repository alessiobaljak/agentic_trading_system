"""Prova 066: conto a parte sul 15 gennaio 2015 (EURCHF e USDCHF, versione fissata, stati avviati sul 2013, pezzi dal 2014, senza interessi)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import controlli as K
import dati066 as D
import motore as M

coppie = ["EURCHF", "USDCHF"]
cambi, blocchi = {}, []
for anno in (2013, 2014, 2015):
    blocchi.append(D.carica(coppie, anno, cambi, fine="2015-01-30"))
d = {k: np.concatenate([b[k] for b in blocchi]) for k in ("o", "h", "l", "c", "s", "uq", "comprabile", "tm")}
d["giorno"] = blocchi[0]["giorno"].append(blocchi[1]["giorno"]).append(blocchi[2]["giorno"])
cal = pd.bdate_range("2014-01-02", "2015-01-30")
cal = cal[~(((cal.month == 12) & (cal.day == 25)) | ((cal.month == 1) & (cal.day == 1)))]
fine, rL, mg, notti = D.giorni_e_tassi(d["giorno"], cal, coppie, interessi=False)
operare = np.asarray(d["giorno"] >= pd.Timestamp("2014-01-01"))
st, usc, log = K.un_conto(d, [("A", coppie, (1, 1, 1, 1), True, True, 1.0, False, False)], coppie, operare, cal, fine, rL, mg, notti)
e = pd.Series(usc["conto"][0, :, 0], cal).ffill()
x = e / e.shift(1).fillna(M.CONTO) - 1
peg = pd.Series(usc["peggio"][0, :, 0], cal)
r = dict(conto_al_14_gennaio=e.loc["2015-01-14"] / M.CONTO - 1, giorno_15=x.loc["2015-01-15"], peggio_dentro_il_15=peg.loc["2015-01-15"],
         giorno_16=x.loc["2015-01-16"], dal_14_al_30_gennaio=e.iloc[-1] / e.loc["2015-01-14"] - 1, leva_max=st["levamax"][0, 0],
         pezzi_aperti_max=st["npzmax"][0, 0])
g = cal.get_loc(pd.Timestamp("2015-01-15"))
for p, c in enumerate(coppie):
    r[f"{c}_il_15"] = (usc["coppia"][0, g, p] - usc["coppia"][0, g - 1, p]) / e.iloc[g - 1]
    grezzi = pd.read_parquet(D.QUI.parent / "dati" / "minuti" / f"{c}_2015.parquet")
    puliti = D.dati.minuti(c, [2015])
    giorno = lambda t: (t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    r[f"{c}_minuti_del_15_tolti_dalla_pulizia"] = int((giorno(grezzi.index) == pd.Timestamp("2015-01-15")).sum() - (giorno(puliti.index) == pd.Timestamp("2015-01-15")).sum())
(D.TMP / "franco.txt").write_text("\n".join(f"{k}: {v}" for k, v in r.items()), encoding="utf-8")
print("\n".join(f"{k}: {v:.5f}" for k, v in r.items()))
