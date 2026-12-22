"""Verifiche della prova 131. Lancio: python3 -W ignore /home/user/agentic_trading_system/stock/ricerca/prova_131/verifiche_prova131.py
I 3 casi veri si ricalcolano dai file grezzi (barre, operazioni, DTB3), senza usare le funzioni della simulazione."""
import csv, json, sys
from pathlib import Path
import numpy as np, pandas as pd
QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
import prova as P

esiti = []
def ok(nome, cond, extra=""):
    esiti.append(bool(cond)); print(("ok " if cond else "NO ") + nome, extra)

DATI, RIS = QUI / "dati", QUI / "risultati"
grezze = pd.read_csv(DATI / "barre_raw.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
grezze = grezze[grezze.data != ""]
ok("periodo: barre, SPY e operazioni fino al 31/12/2024", grezze.data.max() <= "2024-12-31"
   and pd.read_csv(DATI / "yahoo_SPY.csv")["Date"].max() <= "2024-12-31"
   and all(str(e.get("ex_date") or e.get("effective_date") or e.get("process_date"))[:4] <= "2024"
           for k, v in json.loads((DATI / "operazioni.json").read_text()).items() if k == "name_changes" for e in v))

D = P.Dati(); s = P.simula(D, "V2"); o = pd.DataFrame(s["op"])
salvati = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
ok("riproducibile: V2 ricalcolata = salvata", np.allclose(s["r"][D.t0:], salvati["V2"], atol=1e-12))

# contabilita': rendimento del giorno = contributi dei titoli + interessi sui contanti del giorno prima
somma = np.zeros(D.T)
for t, _, g, _ in s["contributi"]:
    somma[t] += g
t = np.arange(D.t0 + 1, D.T)
scarto = s["r"][t] - somma[t] - (1 - s["quota"][t - 1]) * D.c[t]
ok("quadratura di tutti i giorni (V2)", np.abs(scarto).max() < 1e-6, f"scarto massimo {np.abs(scarto).max():.1e}")
ok("al massimo 25 titoli, ognuno al massimo 1/25", s["n"].max() <= 25 and o["dim"].max() <= 1 / 25 + 1e-6)

# nessuno sguardo avanti sui prezzi: cambiando i prezzi dopo il 30/06/2022 i rendimenti di prima non cambiano
k = int(np.searchsorted(D.cal, pd.Timestamp("2022-06-30")))
D2 = P.Dati()
for nome in ("px", "ultimo", "fresco", "adv"):
    getattr(D2, nome)[k + 1:] *= 1.7
ok("nessuno sguardo avanti sui prezzi", np.allclose(P.simula(D2, "V2")["r"][:k + 1], s["r"][:k + 1], atol=1e-12))

# 3 casi veri a mano
tassi = pd.read_csv(QUI.parent / "dati" / "fred_DTB3.csv") if (QUI.parent / "dati" / "fred_DTB3.csv").exists() else pd.read_csv(QUI.parent / "dati" / "p61_fred_DTB3.csv")
tassi.columns = ["d", "v"]; tassi = pd.Series(pd.to_numeric(tassi.v, errors="coerce").to_numpy(), index=pd.to_datetime(tassi.d)).dropna()
cal = pd.to_datetime(pd.read_csv(DATI / "yahoo_SPY.csv")["Date"]); cal = pd.DatetimeIndex(cal[cal >= "2016-01-04"])
op = json.loads((DATI / "operazioni.json").read_text())


def barre(sim, dal):
    x = grezze[(grezze.simbolo == sim)].copy(); x["data"] = pd.to_datetime(x.data)
    x = x[x.data >= dal].set_index("data")
    return x.close.astype(float), x.volume.astype(float)


prima_voto = o[(o.motivo == "prima del voto")].sort_values("entrata").iloc[len(o[o.motivo == "prima del voto"]) // 2].simbolo
for sim, motivo in (("SHLL", "soglia"), (prima_voto, "prima del voto"), ("HUNT", "ultimo prezzo")):
    r = o[(o.simbolo == sim) & (o.motivo == motivo)].iloc[0]
    ini = D.cal[D.ini[r.seg]]
    close, vol = barre(sim, ini)
    i = cal.get_loc(r.entrata); ieri = cal[i - 1]
    segnale = close[(vol > 0) & (close.index <= ieri)].iloc[-1]
    val = 10.0
    for d in cal[(cal > ini) & (cal <= ieri)]:
        val *= 1 + tassi[tassi.index < d].iloc[-1] / 100 / 252
    n_barre = int((close.index <= ieri).sum())
    venerdi = cal[i + 1].isocalendar()[1] != r.entrata.isocalendar()[1]
    if motivo == "prima del voto":
        eventi = [pd.Timestamp(e["process_date"]) for e in op["name_changes"] if e["old_symbol"] == sim and e["new_symbol"] != sim]
        eventi += [pd.Timestamp(e["effective_date"]) for k_ in ("stock_mergers", "stock_and_cash_mergers") for e in op.get(k_, [])
                   if e.get("acquiree_symbol") == sim and e.get("acquirer_symbol") not in (None, "", sim)]
        fine = close[vol > 0].index
        cambio = min(d for d in eventi if d > r.entrata)
        atteso = cal[cal.searchsorted(cambio) - 10]
        uscita_ok = r.uscita == atteso or (r.uscita > atteso and not ((vol > 0) & (vol.index >= atteso) & (vol.index < r.uscita)).any())
        come = f"cambio {cambio.date()}, 10 giorni di borsa prima {atteso.date()}"
    elif motivo == "soglia":
        j = cal.get_loc(r.uscita)
        venerdi_prima = [d for d in cal[i + 1:j] if cal[cal.get_loc(d) + 1].isocalendar()[1] != d.isocalendar()[1] and close[:cal[cal.get_loc(d) - 1]].iloc[-1] >= 12]
        uscita_ok = close[:cal[j - 1]].iloc[-1] >= 12 and not venerdi_prima
        come = f"chiusura del giorno prima {close[:cal[j - 1]].iloc[-1]:.2f} >= 12, nessun venerdi' prima"
    else:
        uscita_ok = r.uscita == close[vol > 0].index[-1]
        come = f"ultima barra con scambi {close[vol > 0].index[-1].date()}"
    netto = close[r.uscita] * (1 - 0.0015 - 0.0000206) / (close[r.entrata] * 1.0015) - 1
    ok(f"caso {sim} ({motivo})", venerdi and segnale <= 10.20 and n_barre >= 60 and uscita_ok
       and abs(r.prezzo_entrata - close[r.entrata]) < 1e-9 and abs(r.prezzo_uscita - close[r.uscita]) < 1e-9 and abs(val - r.valore) < 0.01,
       f"\n    entrata venerdi' {r.entrata.date()} a {close[r.entrata]:.2f}, segnale {segnale:.2f} del {ieri.date()}, valore stimato {val:.3f}, "
       f"barre {n_barre}; uscita {r.uscita.date()} a {close[r.uscita]:.2f} ({come}); netto {netto:+.1%}, contributo sul conto {netto * r['dim']:+.2%}")

righe = list(csv.DictReader((QUI / "varianti.csv").open()))
ok("registro: 6 varianti x 4 casi, contanti, 4 senza i 10, a caso, copertura", len(righe) == 31, f"righe {len(righe)}")
ok("periodo chiuso non aperto", not P.vault.aperta(131) and not (QUI / "dati_chiuso").exists())
print(f"{sum(esiti)} su {len(esiti)}")
# di quale uscita vengono i guadagni di V2 (descrizione delle operazioni gia' fatte)
g = {}
for t, i_, v, _ in s["contributi"]:
    g[o.motivo[i_]] = g.get(o.motivo[i_], 0) + v
print("somma dei contributi V2 per tipo di uscita", {k_: round(v, 3) for k_, v in g.items()})
