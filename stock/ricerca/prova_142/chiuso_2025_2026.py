"""Prova 142: periodo chiuso 2/1/2025 - 11/12/2026, solo V3 (SPY 50% + base 50%), una volta sola.
Aperto per decisione del proprietario del 22/12/2026, come eccezione (V3 non passa il criterio sulla discesa nel 2016-2024).
Stesso codice dello sviluppo (prova.py): cambiano solo la cartella dei dati (dati_chiuso/) e i contanti (chiuso_g1.py).
Come leggere l'esito: CHIUSO_TUTTE.md, riga 142, scritta PRIMA dell'apertura.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_142.chiuso_2025_2026 [dati|calcola]"""
import json
import sys

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as G, vault
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_142 import prova as P, scarica as S

MOTIVO = ("decisione del proprietario del 22 dicembre 2026 («Apri periodo chiuso 142»), come eccezione: V3 passa esame e revisione (PASS tecnico) ma non "
          "il criterio sulla discesa; versione V3 fissata in prova_142/REGOLE.md; lettura fissata in CHIUSO_TUTTE.md prima dell'apertura")
INI, FIN = G.INI, G.FIN
USATI = ["SPY", "TQQQ", "SPXL", "TECL", "SQQQ", "UVXY", "TLT"]     # i fondi che V3 può tenere


def alpaca_chiuso(s):
    f = S.CHIUSO / f"alpaca_{s}_all.csv"
    if not f.exists():
        par = {"symbols": s, "timeframe": "1Day", "start": "2024-12-01", "end": str(FIN.date()), "limit": 10000, "adjustment": "all", "feed": "sip"}
        righe = [(b["t"][:10], b["o"], b["c"]) for j in S.pagine("https://data.alpaca.markets/v2/stocks/bars", par, "bars") for b in j.get(s, [])]
        pd.DataFrame(righe, columns=["data", "Open", "Close"]).to_csv(f, index=False)
    return pd.read_csv(f, index_col=0, parse_dates=True)


def dati():
    """Scarico e controllo dei prezzi, senza nessun rendimento della strategia."""
    if not vault.aperta(142):
        vault.segna_apertura(142, MOTIVO)
    S.CHIUSO.mkdir(exist_ok=True)
    for s in S.FONDI:
        S.yahoo(s, S.CHIUSO, "2026-12-12")
    C, O, _ = P.carica(S.CHIUSO)
    C0, O0, _ = P.carica(S.DATI)
    com = C0.index
    vecchio = max(float((C[s].pct_change().reindex(com) - C0[s].pct_change()).abs().max()) for s in P.FONDI)
    v = C.index[(C.index >= INI) & (C.index <= FIN)]
    print(f"giorni nel chiuso {len(v)} ({v[0].date()} - {v[-1].date()}); buchi {int(C.loc[v].isna().sum().sum() + O.loc[v].isna().sum().sum())}; "
          f"sviluppo: scarto massimo dei rendimenti {vecchio:.1e}")
    righe = []
    for s in USATI:
        a = alpaca_chiuso(s)
        for che, y, z in (("notte", O[s] / C[s].shift(1) - 1, a["Open"] / a["Close"].shift(1) - 1), ("giorno", C[s] / O[s] - 1, a["Close"] / a["Open"] - 1)):
            d = (y.reindex(v) - z.reindex(v))
            righe.append({"fondo": s, "pezzo": che, "manca_alpaca": int(z.reindex(v).isna().sum()), "scarto_mediano_pb": float(d.abs().median() * 1e4),
                          "scarto_max": float(d.abs().max()), "giorno_max": str(d.abs().idxmax().date()), "giorni_oltre_1pc": int((d.abs() > 0.01).sum()),
                          "somma_scarti": float(d.sum()), "salto_max_yahoo": float(y.reindex(v).abs().max())})
    r = pd.DataFrame(righe)
    r.to_csv(P.RIS / "chiuso_2025_2026_controllo_dati.csv", index=False)
    print(r.round(4).to_string(index=False))


def calcola():
    assert vault.aperta(142)
    C, O, sc = P.prepara(S.CHIUSO, al_1545=False)
    cal = C.index
    notte, giorno = P.rendimenti(C, O)
    c = G.contanti(cal)
    spy = C["SPY"].pct_change()
    i2012, ini = int(cal.searchsorted(pd.Timestamp("2012-01-01"))), int(cal.searchsorted(INI))
    w, regole, _ = P.VARIANTI["V3"]
    x, costo, scambi, tenuto, ordini = P.simula(cal, notte, giorno, c.to_numpy(), sc[regole], i2012, w)
    # controllo: sui dati riscaricati lo sviluppo deve tornare
    j = (x.index.year >= 2016) & (x.index.year <= 2024)
    print(f"sviluppo rifatto: {P.annuo(x[j]):.4f} (scritto 0.6673), discesa {P.discesa(x[j]):.4f} (scritto -0.4847)")
    j = (x.index >= INI) & (x.index <= FIN)
    y = x[j]
    vault.controlla_serie(y, prova=142)
    m = P.misure(y, spy.reindex(y.index), c.reindex(y.index))
    n = len(y) / P.GIORNI
    m.update({"operazioni_anno": round(float(ordini[j].sum()) / n, 1), "costi_anno": float(costo[j].sum() / n)})
    P.registra("V3", {"v": "V3", "quota_spy": w, "regole": regole, "ora": "apertura dopo"}, m, "2025-2026", "periodo chiuso, aperto una volta (eccezione del proprietario)")
    anni, anni_spy = P.per_anno(y), P.per_anno(spy.reindex(y.index))
    t = tenuto[j]
    fondi = [{"fondo": f, "giorni": int((t == f).sum()), "somma_rendimenti_conto": float(y[t == f].sum()), "somma_spy": float(spy.reindex(y.index)[t == f].sum())}
             for f in t.unique()]
    # controllo dichiarato nelle regole: stessi giorni per fondo, blocchi di 10 giorni rimescolati, 500 volte
    base = sc[regole]
    veri = base[ini - 1:-1].copy()

    def uno(seq):
        s = base.copy()
        s[ini - 1:-1] = seq
        q = P.simula(cal, notte, giorno, c.to_numpy(), s, ini, w)[0]
        return P.annuo(q), P.discesa(q), E.sharpe(q - c.reindex(q.index))
    rng = np.random.default_rng(P.SEME)
    vero = uno(veri)
    caso = np.array([uno(P.mescola(veri, rng)) for _ in range(P.CASI)])
    perc = {k: {"vero": vero[i], "mediana_caso": float(np.median(caso[:, i])), "percentile": float((caso[:, i] < vero[i]).mean())} for i, k in enumerate(("annuo", "discesa", "sharpe"))}
    esito = {"misure": m, "anni": anni, "anni_spy": anni_spy, "fondi": fondi, "a_caso": perc,
             "conto_da_10000": float(10000 * (1 + y).prod()), "spy_da_10000": float(10000 * (1 + spy.reindex(y.index)).prod())}
    (P.RIS / "chiuso_2025_2026.json").write_text(json.dumps(esito, indent=1, default=str))
    pd.DataFrame({"V3": y, "SPY": spy.reindex(y.index), "contanti": c.reindex(y.index), "fondo": t}).to_csv(P.RIS / "chiuso_2025_2026_giornaliero.csv", index_label="Date", float_format="%.8f")
    print(json.dumps(esito, indent=1, default=str))


if __name__ == "__main__":
    {"dati": dati, "calcola": calcola}[sys.argv[1]]()
