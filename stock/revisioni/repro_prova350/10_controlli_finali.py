"""VIX da una seconda fonte, divieto SEC 201 stimato intero, corti non facili da prestare rimessi, scenari sommati, leva fissa a pari oscillazione, aste mancanti."""
import sys, glob
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
import base as b
t = pd.read_parquet(b.TMP / "titoli_aste.parquet"); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); m, _ = b.somma_v0(notti); Y = notti.year; k = lambda z: pd.Series(float(z), index=notti)
def r(nome, mm, e=0.0, ma=None, tt=t, **kw):
    x = b.rifai(tt, mm, c, e, maschera=None if ma is None else np.asarray(ma), **kw)[0]; a = b.anni(x); o = b.anni(x - c); print(f"{nome:60s} annuo {100*b.annuo(x):6.2f} disc {100*b.discesa(x):6.2f} t {b.t_robusto(x-c):.2f} senza 20-21 {100*b.annuo(x[~Y.isin([2020,2021])]):5.2f} | conto 21-24 {[round(a[y],1) for y in (2021,2022,2023,2024)]} oltre int. {[round(o[y],1) for y in (2021,2022,2023,2024)]}"); return x
# VIX
v = b.vix(); f = pd.read_csv(b.DATI / "p81_fred_VIXCLS.csv"); f.columns = ["d", "v"]; f["d"] = pd.to_datetime(f.d); f = f[f.d <= "2024-12-31"]; f = pd.to_numeric(f.set_index("d").v, errors="coerce").dropna(); j = pd.concat([v, f], axis=1, keys=["y", "f"]).dropna(); j = j[j.index >= "2000-01-01"]; print("VIX Yahoo contro FRED: giorni", len(j), "differenza massima", round((j.y - j.f).abs().max(), 3), "oltre 0,05:", int(((j.y - j.f).abs() > .05).sum()), "| giorni di FRED mancanti in Yahoo dal 2000", len(f[(f.index >= "2000-01-01")].index.difference(v.index)))
r("V0", m); x = r("leva fissa 1,44 (stessa oscillazione della V0)", k(1.44)); r("leva fissa 1,9", k(1.9)); print("  oscillazione annua V0", round(b.rifai(t, m, c)[0].std() * 252 ** .5, 4), "fissa 1,44", round(x.std() * 252 ** .5, 4))
# divieto: soglia tarata dove il minimo c'e'
cor = t.lato < 0; con = cor & t.scende.notna() & t.ieri.notna(); vero = (t.scende <= -.10) | (t.ieri <= -.10)
for s in (-.10, -.09, -.08, -.07): print("soglia", s, "casi dove il minimo c'e'", int((con & ((t.apre <= s) | (t.giu <= s) | (t.cert_ieri <= s))).sum()), "veri", int((con & vero).sum()))
sti = cor & np.where(con, vero, (t.apre <= -.08) | (t.cert_ieri <= -.08)); print("corti sotto divieto, stima intera:", int(sti.sum()), round(100 * sti[cor].mean(), 1), "%; con m=1,9", round(100 * sti[cor & (t.mm >= 1.9)].mean(), 1), "%")
for e in (0, 1e-4, 2e-4): r(f"V0 senza i corti sotto divieto (stima intera) +{1e4*e:g} pb", m, e, ~sti)
r("originale senza i corti sotto divieto (stima intera)", k(1), 0, ~sti); r("fissa senza i corti sotto divieto (stima intera)", k(m.mean()), 0, ~sti)
us = cor & t.sim.str.contains("~"); r("V0 senza i corti di societa' uscite", m, 0, ~us); r("V0 senza divieto ne' uscite, +1 pb", m, 1e-4, ~(sti | us)); r("V0 prestito 10% e +1 pb", m, 1e-4, prestito=.10)
# aste mancanti
a = t[~t.sim.str.contains("~") & t.ch_n.isna()]; print("posizioni fuori dalle tabelle delle aste (non societa' uscite):", len(a)); N = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(b.DATI / "p176d" / "aste_*.parquet")))]); N["g"] = pd.to_datetime(N.g); nn = t[t.sim.str.contains("~")].merge(N.drop_duplicates(["sim", "g"])[["sim", "g", "ch"]].rename(columns={"ch": "c2"}), on=["sim", "g"], how="left").merge(N.drop_duplicates(["sim", "g"])[["sim", "g", "ap"]].rename(columns={"g": "g1", "ap": "a2"}), on=["sim", "g1"], how="left"); print("societa' uscite: posizioni", len(nn), "senza asta di chiusura", int(nn.c2.isna().sum()), "senza asta d'apertura il giorno dopo", int(nn.a2.isna().sum()), "di cui con m>1,5", int((nn.a2.isna() & (nn.mm > 1.5)).sum()))
# corti non facili oggi rimessi: il divieto del 24/12/2026 tolto
z = pd.read_parquet(b.DATI / "p176d" / "tavola.parquet", columns=["g", "sim", "giu", "P1"]); z = z[(z.giu == -1.0)]; print("righe vietate ai corti dall'elenco di oggi", len(z), "titoli", z.sim.nunique())
# marginabili oggi
e = pd.read_csv(b.DATI / "alpaca_titoli_2026-12-24.csv", keep_default_na=False, dtype=str).drop_duplicates("symbol").set_index("symbol"); mg = t.sim.map(e.marginable); print("posizioni su titoli oggi non a margine:", int((mg == "False").sum()), "per cento", round(100 * (mg == "False").mean(), 2))
