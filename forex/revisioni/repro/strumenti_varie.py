"""Punti 2, 3, 4, 5, 6: notizie, interessi a mano, guadagno in dollari, buchi del 2023, periodo chiuso con tassi fermi. python3 -m forex.revisioni.repro.strumenti_varie"""
import json, tempfile
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import spese, dati, vault
T = Path("forex/ricerca/dati/revisione")
print("== differenza nel minuto dei dati americani (primo venerdì del mese e giorni con il colpo più grande alle 8:30), vera / tabella x3, con ricarico")
for f in sorted(T.glob("tick_*.parquet")):
    _, c, am = f.stem.split("_")
    if "TRY" in c: continue
    t = pd.read_parquet(f); t = t[t.utc.notna()]; ny = t.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); g = ny.dt.date.to_numpy(); s = (t.ask / t.bid - 1).to_numpy()
    k = pd.DataFrame({"g": g, "m": m, "s": s, "b": t.bid.to_numpy(), "sec": ny.dt.second.to_numpy()}); w = k[k.m == 510].groupby("g").b.agg(lambda v: v.max() / v.min() - 1).nlargest(2).index
    r = []
    for d in w:
        u = pd.DatetimeIndex([pd.Timestamp(f"{d} 08:30", tz="America/New_York")]); q = spese.differenza(c, u)[0]; p = k[(k.g == d)]; r.append(f"{(p[p.m == 510].s.median() + 1e-4) * 1e4:.1f} primi10s {(p[(p.m == 510) & (p.sec < 10)].s.mean() + 1e-4) * 1e4:.1f} / {q * 3e4:.1f}")
    print("  ", c, am, r)
print("== interessi a mano (tassi ufficiali scritti da me)")
# mercoledì 12 giugno 2024: dollaro 5,375, yen 0,05 (0-0,1); martedì: una notte
for c, g, lato, b, q, mg, nn in (("USDJPY", "2024-06-11", 1, 5.375, .05, .75, 1), ("USDJPY", "2024-06-12", -1, 5.375, .05, .75, 3), ("EURUSD", "2023-10-11", 1, 4.0, 5.375, .75, 3), ("EURUSD", "2023-10-10", -1, 4.0, 5.375, .75, 1), ("USDCAD", "2023-10-12", 1, 5.375, 5.0, .75, 3), ("USDCAD", "2023-10-11", 1, 5.375, 5.0, .75, 1),
                              ("USDZAR", "2023-10-11", -1, 5.375, 8.25, 2, 3), ("USDTRY", "2024-06-13", -1, 5.375, 50., 4, 3), ("GBPJPY", "2023-10-11", 1, 5.25, -.1, .75, 3), ("ZARJPY", "2023-10-10", 1, 8.25, -.1, 2, 1), ("AUDUSD", "2016-03-02", 1, 2.0, .375, .75, 3)):
    a = (lato * (b - q) - mg) / 100 / 360 * nn; v = spese.notte(c, [g], lato)[0]; print(f"   {c} {g} lato {lato:+d}: codice {v * 1e4:+.3f} punti base, a mano {a * 1e4:+.3f}", "uguali" if abs(a - v) < 1e-9 else "DIVERSI")
n = sum(spese.notte("EURUSD", pd.bdate_range("2023-01-01", "2023-12-31"), 1) != 0); cal = dati.calendario(); w = lambda g: np.where(g.dayofweek == 2, 3, 1).sum(); tutti = pd.bdate_range("2016-01-01", "2024-12-31"); print("   notti in nove anni: tutti i giorni", w(tutti), "calendario", w(cal), "giorni veri", (pd.Timestamp("2024-12-31") - pd.Timestamp("2016-01-01")).days, "| incasso contro anno vero base 365:", round(w(cal) / 360 / 9, 4))
t = spese.tassi(); y = t.loc["2016-02-17":"2016-09-20", "JPY"]; print("   yen dal 17 febbraio al 20 settembre 2016: nel file", y.unique(), "vero -0,001")
print("== guadagno in dollari, contro un conto fatto con 1.000 $ di posizione")
for c, x0, x1, lato, q0, q1 in (("EURUSD", 1.10, 1.12, 1, 1, 1), ("USDJPY", 150., 147., -1, 1 / 150, 1 / 147), ("GBPJPY", 190., 193., 1, 1 / 150, 1 / 147), ("EURGBP", .85, .86, -1, 1.25, 1.27), ("USDZAR", 18., 18.5, 1, 1 / 18, 1 / 18.5)):
    base = 1000 / (x0 * q0); veri = base * (x1 - x0) * lato * q1 / 1000; print(f"   {c} lato {lato:+d}: codice {float(dati.guadagno(c, x0, x1, lato, q0, q1)):+.6f} a mano {veri:+.6f}")
for v, c in (("JPY", "USDJPY"), ("GBP", "GBPUSD"), ("ZAR", "USDZAR")): print("   in_dollari", v, float(dati.in_dollari(v).loc["2023-06-14"]), "prezzo", c, float(dati.giorni(c).c.loc["2023-06-14"]))
print("== periodo chiuso con una prova aperta (aperture finte): cosa succede a interessi, differenze, calendario")
with tempfile.TemporaryDirectory() as d:
    vp = vault.APERTURE; vault.APERTURE = Path(d) / "a.json"; vault.APERTURE.write_text(json.dumps({"999": {}}))
    try:
        for g in ("2024-12-30", "2025-06-10", "2026-09-08"): print("   ", g, "tassi usati USD/JPY", *(round(float(spese.tassi().reindex([pd.Timestamp(g)], method="ffill")[x].iloc[0]) * 100, 3) for x in ("USD", "JPY")), "notte comprata", round(float(spese.notte("USDJPY", [g], 1)[0]) * 1e4, 4), "nessun avviso")
        x = dati.in_dollari("USD", prova=999); print("    in_dollari('USD') di una prova aperta finisce il", x.index[-1].date(), "; calendario() finisce il", dati.calendario()[-1].date())
    finally: vault.APERTURE = vp
print("== buchi del 2023: minuti mancanti su 100 per ora di New York, febbraio-luglio, e quanto sono uguali fra le coppie")
M = {}
for c in ("EURUSD", "GBPJPY", "USDZAR", "AUDNZD"):
    m = dati.minuti(c, [2023]).loc["2023-02-20":"2023-07-28"]; ny = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); h = pd.Series(1, index=ny.floor("h")).groupby(level=0).sum(); tt = pd.date_range("2023-02-20", "2023-07-28", freq="h"); tt = tt[((tt.dayofweek < 4) | ((tt.dayofweek == 4) & (tt.hour < 17)) | ((tt.dayofweek == 6) & (tt.hour >= 17)))]; h = h.reindex(tt).fillna(0); M[c] = h < 30; print("   ", c, {k: int(round(v)) for k, v in (100 - h.groupby(tt.hour).mean() / .6).items()})
M = pd.DataFrame(M); print("    ore mancanti:", M.sum().to_dict(), "ore mancanti in tutte e quattro:", int(M.all(axis=1).sum()), "in almeno una", int(M.any(axis=1).sum()))
