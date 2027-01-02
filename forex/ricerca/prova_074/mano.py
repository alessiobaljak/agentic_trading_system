"""Controllo 3: tre operazioni della versione A scelte a caso (seme 74, la prima di lunedì), rifatte da capo senza le funzioni di comune.py.
Non stampa livelli di prezzo."""
from comune import DAT, GRUPPO, QUI, dati, spese
import json
import numpy as np
import pandas as pd

p = json.load(open(DAT / "passo1.json"))
tutti = sorted((d, c) for c in GRUPPO for d in p[c]["s2_giorni"])
lun = [x for x in tutti if pd.Timestamp(x[0]).dayofweek == 0]
rng = np.random.default_rng(74)
scelti = [lun[rng.integers(len(lun))]]
while len(scelti) < 3:
    x = tutti[rng.integers(len(tutti))]
    if x not in scelti:
        scelti.append(x)

for T, c in scelti:
    d = dati.minuti(c)
    tk = d.index.tz_localize("UTC").tz_convert("Asia/Tokyo")
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York")
    alle = lambda h: pd.Timestamp(f"{T} {h}", tz="Asia/Tokyo")
    # giorni di scambio: per ogni data, la finestra dalle 17:00 di New York del giorno prima
    chiuse, data = [], pd.Timestamp(T) - pd.Timedelta(days=1)
    while len(chiuse) < 22:
        if data.dayofweek < 5:
            a = pd.Timestamp(data - pd.Timedelta(days=1)).replace(hour=17).tz_localize("America/New_York")
            b = pd.Timestamp(data).replace(hour=17).tz_localize("America/New_York")
            w = d[(ny >= a) & (ny < b)]
            if len(w) >= 60:
                v = w[w.index < (b - pd.Timedelta(minutes=5)).tz_convert("UTC").tz_localize(None)]
                t = v.index[-1]
                chiuse.append((data, t, float(v["c"].iloc[-1]) * (1 + spese.differenza(c, [t])[0] / 2)))
        data -= pd.Timedelta(days=1)
    rif = chiuse[1]
    serie = np.array([x[2] for x in chiuse[1:22]])[::-1]
    sigma = np.std(serie[1:] / serie[:-1] - 1, ddof=1)
    prima = d[(tk < alle("08:00")) & (tk >= alle("07:54"))]
    t_ora = prima.index[-1]
    d_ora = spese.differenza(c, [t_ora])[0]
    mosso = prima["c"].iloc[-1] * (1 + d_ora / 2) / rif[2] - 1
    en = d[(tk >= alle("08:00")) & (tk <= alle("08:05"))].iloc[[0]]
    us = d[tk >= alle("10:00")].iloc[[0]]
    de, s = spese.differenza(c, en.index)[0], spese.scarto(c)
    uj = dati.minuti("USDJPY")
    fx = lambda t: 1 / (uj.loc[t, "o"] if t in uj.index else uj.loc[:t, "c"].iloc[-1])
    conv = fx(us.index[0]) / fx(en.index[0])
    lordo = (us["o"].iloc[0] / en["o"].iloc[0] - 1) * conv
    netto = (us["o"].iloc[0] * (1 - s) / (en["o"].iloc[0] * (1 + de) * (1 + s)) - 1) * conv
    ora = lambda t: f"{t.tz_localize('UTC').tz_convert('Asia/Tokyo'):%a %d/%m/%Y %H:%M} Tokyo = {t.tz_localize('UTC').tz_convert('America/New_York'):%d/%m %H:%M} New York"
    print(f"{c} mattina {T}")
    print(f"  riferimento: chiusura del giorno {rif[0]:%a %d/%m/%Y} (ultimo minuto {ora(rif[1])}); sigma {sigma * 100:.4f}%")
    print(f"  adesso: minuto {ora(t_ora)}; mosso {mosso * 100:.4f}% = {mosso / sigma:.2f} sigma; differenza {d_ora * 100:.4f}%")
    print(f"  entrata: {ora(en.index[0])}; differenza {de * 100:.4f}%; scarto {s * 100:.3f}%")
    print(f"  uscita: {ora(us.index[0])}; scarto {s * 100:.3f}%; notti 0; cambio uscita/entrata {conv:.5f}")
    print(f"  guadagno in frazione della posizione: prima delle spese {lordo * 100:.4f}%, netto {netto * 100:.4f}% (sul conto {netto * 50:.4f}%)")
    m = pd.read_parquet(DAT / "mattine" / f"{c}.parquet")
    r = m[m["T"] == pd.Timestamp(T)].iloc[0]
    ok = (np.isclose(r["sigma"], sigma) and np.isclose(r["mosso"], mosso) and r["rif_giorno"] == rif[0]
          and dati.pd.Timestamp(np.datetime64(int(r["t_entrata"]), "m")) == en.index[0])
    print("  coincide con il programma:", bool(ok))
