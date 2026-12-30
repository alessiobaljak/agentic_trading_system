"""Prova 314, descrittivo sul periodo chiuso già aperto (non decide niente): il 10 ottobre 2025 minuto per minuto dai file `vault_` e dai minuti
della prova, le 5 entrate migliori e peggiori, il conto mese per mese. Uso: python3 -m research.programma7.trecentoquattordicesima_dieci_ottobre"""
import json
import numpy as np, pandas as pd
from research.programma7 import trecentoquattordicesima_chiuso as C
from research.programma6 import seconda as sc
t, R = C.t, C.RIS
t.DATI = C.DATI_CHIUSO
T = pd.read_csv(R / "vault_operazioni_B.csv.gz", float_precision="round_trip")
g = pd.read_csv(R / "vault_giorni_B.csv.gz", index_col="giorno", float_precision="round_trip").netto
d = sc.giorno(2025, 10, 10); a, b = d * 1440, (d + 1) * 1440
v9 = float(np.prod(1 + g[g.index < d]))
X = T[(T.uscita_utc_minuto >= a) & (T.entrata_utc_minuto < b)]
assert (X.entrata_utc_minuto >= a).all() and (X.uscita_utc_minuto < b).all(), "posizioni a cavallo"
def serie(s, col):
    r = t._carica(s, sc.data(d)[:7]); k = np.flatnonzero(r[0] == d)[0]
    return r[1][k, :, col].astype(float)
cassa, um, uc = np.zeros(1440), np.zeros(1440), np.zeros(1440)
for z in X.itertuples():
    i, j = int(z.entrata_utc_minuto - a), int(z.uscita_utc_minuto - a)
    ch = t._ffill(serie(z.moneta, 3)[i:j + 1]); lo = serie(z.moneta, 2)[i:j + 1]; lo = np.where(np.isfinite(lo), lo, ch)
    cassa[i] -= z.valore * t.LIMITE
    cassa[j] += z.valore * (z.lordo - (z.spese - t.LIMITE))
    ar = sc._regolamenti(z.moneta, True)[0]
    for ts, r in zip(ar.ts, ar.tasso):
        m = (int(ts) + 30000) // 60000 - a
        if i + 1 <= m <= j:
            cassa[m] -= z.valore * r * serie(z.moneta, 0)[m] / z.prezzo_entrata
    um[i:j] += z.valore * (lo[:-1] / z.prezzo_entrata - 1); uc[i:j] += z.valore * (ch[:-1] / z.prezzo_entrata - 1)
c = v9 + np.cumsum(cassa); vm, vc = c + um, c + uc
ora = lambda m: f"{m // 60:02d}:{m % 60:02d}"
aperte = np.zeros(1442, int)
np.add.at(aperte, (X.entrata_utc_minuto - a).to_numpy(), 1); np.add.at(aperte, (X.uscita_utc_minuto - a + 1).to_numpy(), -1)
k = np.cumsum(aperte)[:1440]
per = X.entrata_utc_minuto.value_counts()
L = pd.read_csv(R / "vault_giorni_B.csv.gz", index_col="giorno").netto
out = {"entrate": len(X), "monete": X.moneta.nunique(), "prima": ora(int(X.entrata_utc_minuto.min() - a)), "ultima": ora(int(X.entrata_utc_minuto.max() - a)),
       "ultima_uscita": ora(int(X.uscita_utc_minuto.max() - a)), "massimo_nello_stesso_minuto": int(per.max()), "minuto": ora(int(per.idxmax() - a)),
       "posizioni_insieme": int(k.max()), "minuti_con_piu_di_25": int((k > 25).sum()), "esposizione_massima": float(k.max() * 0.02),
       "perdita_ai_minimi_dalle_00": float(vm.min() / v9 - 1), "quando": ora(int(np.argmin(vm))), "fine_giorno_ricalcolata": float(vc[-1] / v9 - 1),
       "fine_giorno_file": float(g[d]), "uscite": X.uscita.value_counts().to_dict(), "netto_medio": float(X.netto.mean()),
       "netto_senza_quel_giorno_composto": float(np.prod(1 + g[g.index != d]) - 1),
       "entrate_bitcoin": int((X.moneta == "BTCUSDT").sum())}
for n in ("B_al_livello", "B_coda", "B_ritardo", "B_libero"):
    Y = pd.read_csv(R / f"vault_operazioni_{n}.csv.gz"); Y = Y[Y.giorno == d]
    out[n + "_quel_giorno"] = {"entrate": len(Y), "somma_conto": float((Y.valore * Y.netto).sum())}
json.dump(out, open(R / "vault_10_ottobre.json", "w"), indent=1)
print(json.dumps(out))
for nome, asc in (("migliori", False), ("peggiori", True)):
    Z = T.assign(usd=T.valore * T.netto).sort_values(["netto", "usd"], ascending=asc).head(5)
    print(nome, [(r.moneta, str(pd.Timestamp(r.entrata_utc_minuto * 60, unit="s"))[:16], round(r.netto, 4), round(r.usd, 5), r.uscita) for r in Z.itertuples()])
    Z = T.assign(usd=T.valore * T.netto).sort_values("usd", ascending=asc).head(5)
    print(nome, "in denaro del conto", [(r.moneta, str(pd.Timestamp(r.entrata_utc_minuto * 60, unit="s"))[:16], round(r.netto, 4), round(r.usd, 5), r.uscita) for r in Z.itertuples()])
m = T.assign(usd=T.valore * T.netto, mese=pd.to_datetime(T.entrata_utc_minuto * 60, unit="s").dt.strftime("%Y-%m"))
mm = (1 + g).groupby(pd.to_datetime(g.index * 86400, unit="s").strftime("%Y-%m")).prod() - 1
print("mesi", {k: round(float(v), 4) for k, v in mm.items()})
