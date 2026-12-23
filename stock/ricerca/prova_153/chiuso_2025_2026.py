"""Prova 153: periodo chiuso 2/1/2025 - 11/12/2026, solo V1, una volta sola, dopo il PASS del revisore (stock/revisioni/2026-12-23-prova-153.md).
Stesso codice (prova.simula, prova.misura); accanto la versione pratica P, quella che andra' nel paper: IEF 95% e interessi contati dal regolamento.
Come si legge l'esito: ricerca/CHIUSO_TUTTE.md, riga 153, scritta PRIMA dell'apertura.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_153.chiuso_2025_2026"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as G, vault
from stock.ricerca.prova_153 import prova as P

PESO_PRATICO = 0.95


def conto_pratico(cal, rs, rb, fin, peso=PESO_PRATICO, tasso=P.DEBITO) -> pd.DataFrame:
    """Come prova.simula per V1, con IEF al `peso` del conto e gli interessi del giorno i sul debito della sera di DUE sedute prima (regolamento
    il giorno di borsa dopo lo scambio). rs, rb = rendimenti giornalieri di SPY e IEF sulle righe di `cal`; fin = [(riga d'entrata, riga d'uscita)]."""
    apri, chiudi = {a for a, _ in fin}, {b for _, b in fin}
    S, B, K, prec, sere, righe = 1.0, 0.0, 0.0, 1.0, [0.0, 0.0], []
    for i in range(1, len(cal)):
        giorni = (cal[i] - cal[i - 1]).days
        interesse = max(-sere[-2], 0.0) * tasso / 360 * giorni
        S, B, K, costo = S * (1 + rs[i]), B * (1 + (rb[i] if B else 0.0)), K - interesse, 0.0
        if i in apri or i in chiudi:
            E0 = S + B + K
            ob, costo = P.pesi_dopo_costi({"SPY": S, "IEF": B}, E0, {"SPY": 1.0, "IEF": peso if i in apri else 0.0}, P.COSTO)
            S, B = ob["SPY"], ob["IEF"]
            K = E0 - costo - S - B
        e = S + B + K
        righe.append((cal[i], e / prec - 1, rs[i], (S + B) / e, interesse / prec, costo / prec))
        prec = e
        sere.append(K)
    return pd.DataFrame(righe, columns=["data", "x", "spy", "leva", "interessi", "costi"]).set_index("data")


def dati():
    y = {s: G.yahoo(s) for s in ("SPY", "IEF")}
    cal = y["IEF"].index[y["IEF"].index <= G.FIN]
    r = {s: d["AdjClose"].reindex(cal).pct_change(fill_method=None) for s, d in y.items()}
    fin = [(a, b) for a, b in P.finestre("V1", cal) if b < len(cal) - 1]          # dicembre 2026: mese non finito
    return cal, r, fin


def main():
    if not vault.aperta(153):
        vault.segna_apertura(153, "PASS del revisore del 23 dicembre 2026; V1 fissata in prova_153/REGOLE.md passa il criterio del proprietario e la lettura; "
                                  "lettura del periodo chiuso scritta prima in CHIUSO_TUTTE.md")
    cal, r, fin = dati()
    c = G.contanti(cal)
    d = P.simula("V1", cal, r, fin=fin)
    p = conto_pratico(cal, r["SPY"].fillna(0).to_numpy(float), r["IEF"].fillna(0).to_numpy(float), fin)
    s = P.taglia_periodo(d, P.INIZIO, P.FINE); sp = P.taglia_periodo(p, P.INIZIO, P.FINE)
    print(f"sviluppo rifatto: V1 {P.annuo(s.x):.4f} (scritto 0.1612) discesa {P.discesa(s.x):.4f} (-0.3270) | P {P.annuo(sp.x):.4f} discesa {P.discesa(sp.x):.4f} leva massima {sp.leva.max():.3f}")
    esito = {}
    for nome, q in (("V1", d), ("P", p)):
        g = P.taglia_periodo(q, G.INI, G.FIN)
        vault.controlla_serie(g, prova=153)
        agg = g.x - g.spy
        esito[nome] = {"giorni": len(g), "annuo": P.annuo(g.x), "annuo_spy": P.annuo(g.spy), "discesa": P.discesa(g.x), "discesa_spy": P.discesa(g.spy),
                       "parte_aggiunta_annua": float(agg.mean() * 252), "sharpe": P.E.sharpe(g.x - c.reindex(g.index)), "sharpe_spy": P.E.sharpe(g.spy - c.reindex(g.index)),
                       "leva_max": float(g.leva.max()), "interessi_annui": float(g.interessi.mean() * 252), "costi_annui": float(g.costi.mean() * 252),
                       "anni": {int(a): {"conto": float((1 + h.x).prod() - 1), "spy": float((1 + h.spy).prod() - 1)} for a, h in g.groupby(g.index.year)}}
        esito[nome]["regge"] = bool(esito[nome]["annuo"] > esito[nome]["annuo_spy"] and esito[nome]["discesa"] >= esito[nome]["discesa_spy"] and agg.sum() > 0)
        g.to_csv(P.RIS / f"chiuso_2025_2026_{nome}.csv", float_format="%.8f")
    esito["finestre"] = len([1 for a, b in fin if cal[b] >= G.INI])
    (P.RIS / "chiuso_2025_2026.json").write_text(json.dumps(esito, indent=1))
    print(json.dumps(esito, indent=1))


if __name__ == "__main__":
    main()
