import os, pickle
os.environ["FOREX_GIUDIZIO"] = "80"
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar, esame, spese
from forex.ricerca.prova_080 import ricette as R

S = "forex/ricerca/dati/p080/"; z = pickle.load(open(S + "stato.pkl", "rb"))
serie, det, ops, es, gi, F = z["serie"], z["det"], z["ops"], z["es"], z["gi"], z["fuori"]
comp = lambda x: float((1 + x).prod() - 1); dd = lambda x: float(((c := (1 + x).cumprod()) / np.maximum(1, c.cummax()) - 1).min())
istante = {}
for n in (1, 2, 3):
    o = ops[n]; lon = o.giorno + pd.to_timedelta(o.ora_londra + ":00"); o["t"] = pd.DatetimeIndex(lon).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    sc = np.array([spese.scarto(c) for c in o.coppia]); o["scarto_pb"] = o.variazione.abs() * sc * np.where(R.forti(pd.DatetimeIndex(o.t)), 3.0, 1.0) * 1e4
    conto = 10000 * (1 + serie[n]).cumprod().shift(1).fillna(1 / 10000 * 10000)
    conto.iloc[0] = 10000; o["dollari"] = o.variazione.abs() * conto.reindex(o.giorno).to_numpy()

# ---- dentro il giorno, uscite slittate: un giro sui minuti, coppia per coppia
griglia = None; pezzi = {n: [] for n in (1, 2, 3)}; minuti_tot = None; slit = {n: [] for n in (1, 2, 3)}
for c in R.COPPIE:
    d = ar.minuti(c, ar.ANNI); idx = d.index.as_unit("ns"); t = idx.asi8; o_, cl = d["o"].to_numpy(), d["c"].to_numpy()
    for n in (1, 2, 3):
        q = ops[n][ops[n].coppia == c]
        if not len(q): continue
        qt = pd.DatetimeIndex(q.t).as_unit("ns").asi8; i = t.searchsorted(qt); ok = i < len(t)
        dpos = np.zeros(len(t)); np.add.at(dpos, i[ok], q.variazione.to_numpy()[ok]); pos = np.cumsum(dpos); prima = np.r_[0.0, pos[:-1]]; ieri = np.r_[cl[0], cl[:-1]]
        r = prima * (o_ / ieri - 1) + pos * (cl / o_ - 1); k = np.flatnonzero(np.abs(r) > 0); pezzi[n].append(pd.Series(r[k], index=idx[k]))
        for (_, x), j, qq in zip(q.iterrows(), i, qt):
            if x.slittata and j < len(t) and j > 0:
                vecchia = x.posizione - x.variazione; slit[n].append((x.giorno, x.ora_londra, c, float(vecchia * (o_[j] / cl[j - 1] - 1)), (t[j] - qq) / 3.6e12))
intra = {}
for n in (1, 2, 3):
    tot = pd.concat(pezzi[n]).groupby(level=0).sum().sort_index()
    gio = (tot.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    m = tot.groupby(gio).cumsum().groupby(gio).min(); intra[n] = m

righe = []; anni = range(2016, 2025)
pezzo = {**{str(a): (f"{a}-01-01", f"{a}-12-31") for a in anni}, "2016-2020": ("2016-01-01", "2020-12-31"), "2021-2022": ("2021-01-01", "2022-12-31"), "2023-2024": ("2023-01-01", "2024-12-31"), "2021-2024": ("2021-01-01", "2024-12-31"), "2016-2024": ("2016-01-01", "2024-12-31")}
for n in (1, 2, 3):
    s, D, o, f = serie[n], det[n], ops[n], F[n]
    for nome, (a, b) in pezzo.items():
        x = s[a:b]; d = D[a:b]; q = o[(o.giorno >= a) & (o.giorno <= b)]; anni_ = len(x) / 260; mosso = d.mosso.sum() / 2; gm = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
        righe.append(dict(ricetta=n, periodo=nome, rendimento_pct=comp(x) * 100, annuo_pct=((1 + comp(x)) ** (1 / anni_) - 1) * 100, prima_spese_pct=comp(d.lordo) * 100, somma_prima_pct=d.lordo.sum() * 100, somma_netto_pct=x.sum() * 100,
            differenza_commissione_pct=(d.costi.sum() - q.scarto_pb.sum() / 1e4) * 100, scarto_pct=q.scarto_pb.sum() / 100, interessi_pagati_pct=f["pag"][a:b].sum() * 100, interessi_incassati_pct=f["inc"][a:b].sum() * 100,
            notti_da_uscite_tardive_pct=(d.notti.sum() - f["pag"][a:b].sum() - f["inc"][a:b].sum()) * 100, sharpe=esame.sharpe(x), discesa_pct=dd(x) * 100, mesi_in_guadagno_su_100=float((gm > 0).mean() * 100),
            ordini=len(q), giri_volte_il_conto=mosso, per_giro_prima_pb=d.lordo.sum() / mosso * 1e4, per_giro_dopo_pb=x.sum() / mosso * 1e4, spese_doppie_ricalcolo_pct=comp(f["s2"][a:b]) * 100,
            spese_doppie_stesse_posizioni_pct=comp(x - d.costi) * 100, notte_peggiore_pct=x.min() * 100, notte_peggiore_giorno=str(x.idxmin().date()), dentro_giorno_peggiore_pct=intra[n][a:b].min() * 100,
            dentro_giorno_giorno=str(intra[n][a:b].idxmin().date()), leva_media=d.leva[d.leva > 0].mean(), leva_massima=d.leva.max(), uscite_slittate=int(q.slittata.sum()), guadagno_da_slittate_pct=sum(r[3] for r in slit[n] if pd.Timestamp(a) <= r[0] <= pd.Timestamp(b)) * 100,
            pendenza=f["pend"].get(int(nome)) if nome.isdigit() else np.nan, ordini_sotto_1000_dollari_su_100=float((q.dollari < 1000).mean() * 100), volume_sotto_1000_su_100=float(q.dollari[q.dollari < 1000].sum() / q.dollari.sum() * 100)))
T = pd.DataFrame(righe); T.round(4).to_csv(R.QUI / "giudizio.csv", index=False)
pd.set_option("display.width", 250)
print(T[["ricetta", "periodo", "rendimento_pct", "prima_spese_pct", "discesa_pct", "mesi_in_guadagno_su_100", "ordini", "per_giro_prima_pb", "per_giro_dopo_pb", "spese_doppie_ricalcolo_pct"]].round(1).to_string(index=False))
print(T[["ricetta", "periodo", "spese_doppie_stesse_posizioni_pct", "notte_peggiore_pct", "notte_peggiore_giorno", "dentro_giorno_peggiore_pct", "dentro_giorno_giorno", "leva_media", "leva_massima", "sharpe"]].round(2).to_string(index=False))
print(T[["ricetta", "periodo", "differenza_commissione_pct", "scarto_pct", "interessi_pagati_pct", "interessi_incassati_pct", "uscite_slittate", "guadagno_da_slittate_pct", "ordini_sotto_1000_dollari_su_100", "volume_sotto_1000_su_100"]].round(2).to_string(index=False))
pickle.dump(dict(T=T, slit=slit, intra=intra, ops=ops), open(S + "acc.pkl", "wb"))
