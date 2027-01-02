"""Il conto rifatto in un altro modo, partendo solo dagli ordini salvati: un registro di cassa per valuta (chi compra EURJPY riceve euro e dà yen), prezzi presi dai minuti uno per uno, niente del motore.
Il conto di ogni sera è la somma delle casse in dollari all'ultimo prezzo prima delle 17:00 di New York; a parte si tolgono scarto e interessi."""
import bisect, sys
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.prova_084.ricette import QUI

DIRETTE = {"EUR", "GBP", "AUD", "NZD"}
_m = {}


def minuti(c):
    if c not in _m: d = ar.minuti(c); _m[c] = (list(d.index.as_unit("s").asi8), d["o"].to_numpy(), d["c"].to_numpy())
    return _m[c]


def apre(c, s): i, o, _ = minuti(c); k = bisect.bisect_left(i, s); return o[k] if k < len(i) and i[k] < s + 300 else None
def ultimo(c, s): i, _, c_ = minuti(c); k = bisect.bisect_left(i, s) - 1; return c_[k]


def in_dollari(v, s, f):
    if v == "USD": return 1.0
    p = f(v + "USD" if v in DIRETTE else "USD" + v, s); p = ultimo(v + "USD" if v in DIRETTE else "USD" + v, s) if p is None else p; return p if v in DIRETTE else 1 / p


def rifai(n):
    o = pd.read_csv(QUI / f"operazioni_ricetta_{n}.csv.gz", parse_dates=["istante"]); o["s"] = o.istante.astype("datetime64[s]").astype("int64"); cassa, pos, conti = {"USD": 1.0}, {}, {}; per_s = {k: g for k, g in o.groupby("s")}; tempi = sorted(per_s); j = 0
    for g in pd.bdate_range("2016-01-04", ar.FINE + pd.Timedelta(days=1)):
        fine = int((g + pd.Timedelta(hours=17)).tz_localize("America/New_York").timestamp()); inizio = int((g - pd.Timedelta(hours=7)).tz_localize("America/New_York").timestamp())
        while j < len(tempi) and tempi[j] < fine:
            s = tempi[j]; j += 1; conto = sum(q * in_dollari(v, s, apre) for v, q in cassa.items())
            for r in per_s[s].itertuples():
                a, b = r.coppia[:3], r.coppia[3:]; p = apre(r.coppia, s); u = r.quota * conto / in_dollari(a, s, apre); t = pd.Timestamp(s, unit="s"); d = spese.differenza(r.coppia, [t])[0]; cassa[a] = cassa.get(a, 0) + r.lato * u; cassa[b] = cassa.get(b, 0) - r.lato * u * p * (1 + d if r.lato > 0 else 1); cassa["USD"] -= r.quota * conto * spese.scarto(r.coppia); pos[r.coppia] = pos.get(r.coppia, 0) + r.lato * u
        if minuti("EURUSD")[0][0] > fine: continue
        for c, u in pos.items():
            if abs(u) > 1e-6: cassa["USD"] += spese.notte(c, [g], 1 if u > 0 else -1)[0] * abs(u) * in_dollari(c[:3], fine, ultimo)
        for v in [x for x in cassa if x != "USD"]:                                        # il guadagno nato in un'altra valuta si porta in dollari ogni sera, come fa l'intermediario alla chiusura
            serve = sum(u if c[:3] == v else -u * ultimo(c, fine) for c, u in pos.items() if v in (c[:3], c[3:])); cassa["USD"] += (cassa[v] - serve) * in_dollari(v, fine, ultimo); cassa[v] = serve
        conti[g] = sum(q * in_dollari(v, fine, ultimo) for v, q in cassa.items())
    return pd.Series(conti)


if __name__ == "__main__":
    for n in [int(x) for x in sys.argv[1:]]:
        k = rifai(n); cal = ar.calendario(); k = k[k.index <= cal[-1]]; r = k.pct_change().fillna(k.iloc[0] - 1); x = pd.read_csv(QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"]; mio = (1 + x).cumprod().reindex(k.index).ffill(); q = (k / mio - 1).abs(); a = k.groupby(k.index.year).last(); a = (a / a.shift(1).fillna(1) - 1)
        print(f"ricetta {n}: conto finale rifatto {k.iloc[-1]:.3f}, del motore {mio.iloc[-1]:.3f}; anni rifatti", {int(y): round(100 * v, 1) for y, v in a.items()}, "legame dei giorni", round(float(np.corrcoef(r.reindex(x.index).fillna(0), x)[0, 1]), 5), "distanza massima del conto", round(float(q.max()), 4))
