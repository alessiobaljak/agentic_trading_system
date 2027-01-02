"""Domanda 2: margine della notte con le regole di Alpaca, conto dopo la notte peggiore, leva vera, debito, fondi a leva, VIX da una seconda fonte."""
import sys, glob
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
import base as b
t = pd.read_parquet(b.TMP / "titoli_aste.parquet"); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); m, d = b.somma_v0(notti); Y = notti.year
q = np.floor(t.mm * 200 / (t.P1 * 1.01)); t["q_"] = q; v = q * t.ch
S = set(t.sim); A = pd.concat([pd.read_parquet(f, columns=["sim", "g", "ch"]).query("sim in @S") for k in ("aste500", "aste1500") for f in glob.glob(str(b.DATI / k / "*.parquet"))]); A["g"] = pd.to_datetime(A.g)
t = t.merge(A.rename(columns={"ch": "ch_vera"}).drop_duplicates(["sim", "g"]), on=["sim", "g"], how="left"); vv = t.q_ * t.ch_vera.fillna(t.ch); print("lordo massimo con le aste non corrette", round(vv.groupby(t.g).sum().max() / 1e4, 3), "; con i corti contati +3% al prezzo delle 15:45 (ordine d'ingresso):", round((t.q_ * t.P1 * np.where(t.lato < 0, 1.03, 1)).groupby(t.g).sum().max() / 1e4, 3))
cor = t.lato < 0; p = t.ch.to_numpy()
def req(pr): return np.where(cor, np.where(pr < 5, np.maximum(2.5, pr), np.maximum(5.0, .30 * pr)), np.where(pr < 2.5, pr, .30 * pr)) * t.q_
r0 = pd.Series(req(p)).groupby(t.g.values).sum() / 1e4; print("margine di mantenimento alla chiusura, massimo e mediana (quota del conto):", round(r0.max(), 3), round(r0.median(), 3), "con m=1,9", round(r0[m >= 1.9].max(), 3), "originale massimo", round((pd.Series(req(p) / t.q_ * np.floor(200 / (t.P1 * 1.01))).groupby(t.g.values).sum() / 1e4).max(), 3))
p1 = p * (1 + t.y.fillna(0).to_numpy()); r1 = pd.Series(req(p1)).groupby(t.g.values).sum() / 1e4; x, s = b.rifai(t, m, c); eq = 1 + x; lib = eq - r1; print("dopo la notte, prima di chiudere: margine libero minimo (quota del conto)", round(lib.min(), 3), lib.idxmin().date(), "| notti sotto zero", int((lib < 0).sum()))
net = (v * t.lato).groupby(t.g).sum() / 1e4; print("comprato meno venduto, quota del conto: media", round(net.mean(), 3), "minimo", round(net.min(), 3), "massimo", round(net.max(), 3))
# quanto dovrebbe perdere in media ogni titolo perche' il conto si azzeri
print("perdita della notte peggiore", round(100 * x.min(), 2), "%; movimento contrario medio per titolo che azzera il conto a lordo 1,83:", round(100 / 1.83, 1), "%")
print("prova di tenuta: tutte le notti con i corti +20% e i comprati -20% a lordo 1,83 perdono", round(100 * .2 * 1.83, 1), "%")
lev = {"TQQQ","SQQQ","SOXL","SOXS","UVXY","VXX","VIXY","SVXY","TVIX","UPRO","SPXU","SPXS","SPXL","TNA","TZA","FAS","FAZ","LABU","LABD","JNUG","JDST","NUGT","DUST","UCO","SCO","USO","UNG","BOIL","KOLD","SPY","QQQ","IWM","GLD","TLT","ERX","ERY","GUSH","DRIP","QLD","SSO","SDS","QID","YINN","YANG"}
print("fondi fra i titoli tenuti:", sorted(S & lev)); el = pd.read_csv(b.DATI / "alpaca_titoli_2026-12-24.csv", keep_default_na=False, dtype=str); print([k for k in el.columns][:14]); e = el.set_index("symbol"); base_ = t.sim.str.split("~").str[0]
# corti per stato di prestito oggi: nell'elenco e facili / non piu' nell'elenco
usd = v * t.lato * t.y.fillna(0); eb = base_.map(e.easy_to_borrow[~e.index.duplicated()]); nuovo = t.sim.str.contains("~"); st = np.where(nuovo, "uscita o cambiata", np.where(eb == "True", "facile oggi", np.where(eb.isna(), "non in elenco", "non facile oggi")))
z = pd.DataFrame({"st": st, "usd": usd, "bp": -1e4 * t.y.fillna(0), "anno": t.g.dt.year})[cor]; print(z.groupby("st").agg(n=("usd", "size"), usd=("usd", "sum"), pb=("bp", "mean")).round(1).to_string())
k1 = pd.Series(1.0, index=notti); fi = pd.Series(m.mean(), index=notti)
for et, ma in (("senza i corti di societa' uscite (prestito allora ignoto)", ~(cor & (st != "facile oggi"))),):
    for n, mm in (("V0", m), ("originale", k1)):
        x = b.rifai(t, mm, c, maschera=np.asarray(ma))[0]; print(et, n, round(100 * b.annuo(x), 2), "discesa", round(100 * b.discesa(x), 2), "t", round(b.t_robusto(x - c), 2), [round(a, 1) for a in b.anni(x - c).values()])
import os
for fn in sorted(glob.glob(str(b.DATI / "*VIX*"))): print(os.path.basename(fn), end=" ")
