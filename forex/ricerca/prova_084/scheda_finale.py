"""I numeri del rapporto per le ricette congelate, dai loro file e dal motore: pezzi di sei mesi, valute, giorni estremi, spese doppie e triple, probabilità."""
import json, math
import numpy as np, pandas as pd
from scipy import stats
from forex.ricerca import esame
from forex.ricerca.prova_084.ricette import *


def misure(x):
    v = x.to_numpy(); sh = esame.sharpe(v); n = esame.giorni_efficaci(v); k = (1 + x).cumprod(); return {"punti_anno": round(100 * (k.iloc[-1] ** (260 / len(x)) - 1), 1), "t": round(sh * math.sqrt(n / 260), 2), "sharpe": round(sh, 2), "discesa": round(100 * float((k / k.cummax().clip(lower=1) - 1).min()), 1), "mesi": round(esame.mesi_in_guadagno(x)), "anni": {int(a): round(100 * float(q), 1) for a, q in ((1 + x).groupby(x.index.year).prod() - 1).items()}}


def prob(x, versioni):
    v = x.to_numpy(); n = esame.giorni_efficaci(v); r, r0 = esame.sharpe(v) / math.sqrt(260), esame.soglia_versioni(versioni, len(v)) / math.sqrt(260); den = math.sqrt(1 - float(stats.skew(v)) * r + (float(stats.kurtosis(v)) + 2) / 4 * r * r); return float(stats.norm.cdf((r - r0) * math.sqrt(n - 1) / den))


if __name__ == "__main__":
    R = {n: ricetta(n) for n in (1, 2, 3)}; sh = [esame.sharpe(r["serie"]) for r in R.values()]; out = {}
    for n, r in R.items():
        x, g, o = r["serie"], r["giorni"], r["ordini"]; giri = o.quota.sum() / 2; c = o[o.quota_chiusa > 0]; m = misure(x); sem = (1 + x).groupby([x.index.year, (x.index.month > 6) + 1]).prod() - 1; print("ricetta", n, "lordo", round(float(g.lordo.sum()), 4), "somma delle gambe per valuta", round(float(r["per_valuta"].sum().sum()), 4))
        per_v = {v: round(100 * float(q_), 1) for v, q_ in (r["per_valuta"].sum() / 5).items()}; y = x.copy(); y[y.nlargest(5).index] = 0
        m |= {"prima_delle_spese": {int(a): round(100 * v, 1) for a, v in g.lordo.groupby(g.index.year).sum().items() if a < 2021 or len(g) > 1400}, "lordo_pb": round(1e4 * g.lordo.sum() / giri, 1), "spese_pb": round(1e4 * (g.differenza + g.scarto - g.interessi).sum() / giri, 1), "differenza_anno": round(100 * g.differenza.sum() / 5, 1), "scarto_anno": round(100 * g.scarto.sum() / 5, 1), "interessi_pagati": round(100 * (g.interessi - g.interessi_incassati).sum() / 5, 1), "interessi_incassati": round(100 * g.interessi_incassati.sum() / 5, 1), "ordini": len(o), "chiusure": len(c), "chiusure_in_guadagno": round(100 * float((c.guadagno_lordo > 0).mean())), "giorni_con_ordini": int(o.istante.dt.normalize().nunique()), "leva_media": round(float(g.leva.mean()), 2), "leva_max": round(float(g.leva.max()), 2), "mesi6": [round(100 * float(v), 1) for v in sem], "per_valuta_per_anno": per_v, "migliori": {str(d.date()): round(100 * v, 1) for d, v in x.nlargest(4).items()}, "peggiori": {str(d.date()): round(100 * v, 1) for d, v in x.nsmallest(4).items()}, "senza_5_migliori": misure(y)["t"], "peggio_dentro_il_giorno": round(100 * float(r["minimi"].min()), 1), "giorno_peggiore_dentro": str(r["minimi"].idxmin().date()), "estremi": {d: round(100 * float(x[d]), 2) for d in ("2016-06-24", "2016-10-07", "2019-01-03", "2020-03-19")}, "probabilita_con_3": round(prob(x, sh), 4), "per_coppia": {c_: round(100 * v / 5, 1) for c_, v in r["per_coppia"].sum().sort_values(ascending=False).items()}}
        m["doppie"] = misure(ricetta(n, 2.0)["serie"]); m["triple"] = misure(ricetta(n, 3.0)["serie"]); out[n] = m
    (QUI / "numeri.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8"); print(pd.DataFrame({n: pd.Series(R[n]["serie"]) for n in R}).corr().round(2).to_string()); print("scritto numeri.json")
