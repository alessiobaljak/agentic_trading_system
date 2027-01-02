"""Prova 053: controllo a mano di tre ordini scelti a caso (seme 53), rifatti dai minuti grezzi senza usare prepara.py. Nessun rendimento."""
import numpy as np
import pandas as pd
from motore import RADICE, PREP, TUTTE, pesi, spese, CAL
from forex.ricerca import dati
from forex.ricerca.scarica import CAMPIONI

NY = "America/New_York"
voluto = pesi(TUTTE, "A")
rng = np.random.default_rng(53)
# un acquisto, una vendita e un cambio di quota senza cambio di verso
prec = voluto[:-1]; dopo = voluto[1:]
casi = [np.argwhere((prec < 0) & (dopo > 0)), np.argwhere((prec > 0) & (dopo < 0)), np.argwhere((prec > 0) & (dopo > 0) & (dopo > prec))]
for nome, elenco in zip(("acquisto", "vendita", "cambio di quota"), casi):
    m, j = elenco[rng.integers(len(elenco))]; m = int(m) + 1; c = TUTTE[j]
    riga = PREP[c]["mesi"].iloc[m]
    x = dati.minuti(c, range(2014, 2025))
    x.index = x.index.tz_localize("UTC").tz_convert(NY)
    v = x.between_time("15:30", "15:59")
    P = v.groupby(v.index.date)["c"].last(); P.index = pd.to_datetime(P.index)
    P = P[(P.index.dayofweek < 5) & ~(((P.index.month == 12) & (P.index.day == 25)) | ((P.index.month == 1) & (P.index.day == 1)))]
    fine_m = (riga["mese"] - 1)
    ultimo = lambda p: P[P.index.to_period("M") == p].iloc[-1]
    s = [np.sign(ultimo(fine_m) / ultimo(fine_m - h) - 1) for h in (1, 3, 6, 9, 12)]
    r = np.log(P[:P[P.index.to_period("M") == fine_m].index[-1]]).diff().dropna().to_numpy()[::-1]
    p = (60 / 61) ** np.arange(len(r)); p /= p.sum()
    sig = max(0.05, float(np.sqrt(261 * np.sum(p * (r - np.sum(p * r)) ** 2))))
    peso = np.mean(s) * min(0.40 / sig, 8) / 48
    giorno = CAL[CAL.to_period("M") == riga["mese"]][0]
    da = pd.Timestamp(giorno).tz_localize(NY) + pd.Timedelta(hours=9)
    primo = x[da:da + pd.Timedelta(hours=8)].iloc[0]
    t_ny = x[da:].index[0]
    d = pd.read_csv(RADICE / "forex/ricerca/differenze.csv")
    d = d[(d.coppia == c) & (d.giorno == t_ny.dayofweek) & (d.ora == t_ny.hour) & (d.anno <= 2024)]
    anno_c, mese_c = next(k for k, mesi in CAMPIONI.items() if (k[0] - 2016) * 12 + mesi[0] <= (t_ny.year - 2016) * 12 + t_ny.month <= (k[0] - 2016) * 12 + mesi[-1])
    cella = d[(d.anno == anno_c) & (d.mese == mese_c)]["media"]
    a_mano = (max(float(cella.iloc[0]), float(d["media"].median())) if len(cella) else float("nan")) + 0.00007
    dello_strumento = spese.differenza(c, [riga["istante"]], [riga["forti"]])[0]
    tassi = pd.read_csv(RADICE / "forex/ricerca/tassi.csv", index_col=0, parse_dates=True)
    ieri = tassi.loc[:giorno - pd.Timedelta(days=1)].ffill().iloc[-1] / 100
    mg = max({"CZK": .02, "HUF": .02, "ZAR": .02, "MXN": .02, "PLN": .02, "TRY": .04}.get(k, .0075) for k in (c[:3], c[3:]))
    notti = 3 if giorno.dayofweek == (3 if c in ("USDCAD", "USDTRY") else 2) else (1 if giorno.dayofweek < 5 else 0)
    n_mano = (np.sign(peso) * (ieri[c[:3]] - ieri[c[3:]]) - mg) / 360 * notti
    n_str = spese.notte(c, [giorno], int(np.sign(peso)))[0]
    print(f"{nome}: {c} ordine del {giorno.date()} {t_ny.strftime('%H:%M')} NY = {riga['istante']} Greenwich; peso prima {voluto[m-1, j]:+.5f} dopo {voluto[m, j]:+.5f}")
    print(f"  segnali a mano {[int(k) for k in s]} programma {[int(riga[f's{h}']) for h in (1,3,6,9,12)]}; sigma {sig:.6f}/{riga['sigma']:.6f}; peso {peso:+.6f}/{voluto[m, j]:+.6f}")
    print(f"  prezzo delle 9:00 uguale: {bool(primo['o'] == riga['prezzo'])}; differenza a mano {a_mano:.6f} strumento {dello_strumento:.6f}; scarto {spese.scarto(c):.6f}; forte {bool(riga['forti'])}")
    print(f"  notte ({giorno.day_name()}, {notti} notti, margine {mg:.4f}): a mano {n_mano:+.8f} strumento {n_str:+.8f}; tassi {ieri[c[:3]]:.4f} e {ieri[c[3:]]:.4f}")
