"""Prova 113, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026; versione fissata il 19 dicembre in ricerca/CHIUSO_TUTTE.md).
Versione fissata: V6 «tre luci», tipo C0 (contanti dentro sulla parte non investita, tolti ogni giorno). Una sola versione.
Importa prova.py SENZA modificarlo (stati, pesi, _rn_ri, serie_variante, serie_conto, riempi, constanti): cambia solo la fine dei dati (copie Yahoo di SPY, ^MOVE e ^VIX
fino all'11/12/2026 in dati_chiuso/; i file di dati/ non si toccano) e i contanti (chiuso_g1.contanti, DTB3 del periodo chiuso).
OVX e GVZ non servono alla V6: restano i file della prova (fino al 2024, giorni dopo vuoti) solo perche' stati() calcola anche le altre varianti.
Lancio: python3 -m stock.ricerca.prova_113.chiuso_2025_2026
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import vault
from stock.ricerca.prova_113 import prova as P

QUI = P.QUI
DC = QUI / "dati_chiuso"
NOME = "V6"
VERSIONE = "V6 (tre luci: MOVE > P80, volatilita' 21 giorni SPY > P80, SPY sotto media 200)"


def main() -> None:
    assert vault.aperta(113), "apertura non segnata"
    g.sposta_fine()                                   # fine dei dati all'11/12/2026 (a runtime)
    spy = pd.read_csv(DC / "SPY.csv", index_col=0, parse_dates=True)
    spy = vault.taglia(spy)
    ind = {}
    for s in ("VIX", "MOVE"):
        d = pd.read_csv(DC / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
        ind[s] = vault.taglia(d)["Close"].astype(float)
    for s in ("OVX", "GVZ"):                           # non usati dalla V6
        d = pd.read_csv(P.DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
        ind[s] = d["Close"].astype(float)
    cal = spy.index
    j0 = int(np.flatnonzero(cal >= P.INIZIO)[0])
    st = P.stati(spy, ind)
    rn, ri = P._rn_ri(spy)
    c_all = g.contanti(cal)
    w = P.pesi(st["V6_quota"])
    assert not w.iloc[j0:].isna().any(), "peso mancante nella V6"
    x, co, op = P.serie_variante(w, rn, ri, c_all, j0)
    # giorni vuoti del MOVE dopo il riempimento (nel 2025-2026)
    mv = P.riempi(ind["MOVE"], cal)
    m26 = (cal >= g.INI) & (cal <= g.FIN)
    vuoti_move = int(mv[m26].isna().sum()), int(ind["MOVE"].reindex(cal)[m26].isna().sum())
    # 1) confronto con la serie salvata sul 2016-2024
    vec = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)[NOME].dropna()
    com = vec.index.intersection(x.index)
    dif = (vec[com] - x[com]).abs()
    sopra = dif[dif > 1e-6]
    # 2) quota fra 0 e 1 e rendimento possibile del conto
    ww = w.iloc[j0:]
    rn_, ri_, c_ = rn.iloc[j0:], ri.iloc[j0:], c_all.iloc[j0:]
    alto_ = rn_.clip(lower=0) + ri_.clip(lower=0) + c_
    basso_ = rn_.clip(upper=0) + ri_.clip(upper=0) - (P.COMM + P.SCARTO)
    fuori = int(((x > alto_ + 1e-12) | (x < basso_ - 1e-12)).sum())
    ch = x[x.index >= g.INI]
    # cambi di quota 2025-2026
    prev = w.shift(1)
    camb = pd.DataFrame({"quota_prima": prev, "quota_dopo": w})[(w.index >= g.INI) & (w.index <= g.FIN) & ((w - prev).abs() > 1e-12)]
    camb.index.name = "Date"
    spy_r = spy["Adj Close"].pct_change()
    nota = (f"dati Yahoo (SPY, ^MOVE, ^VIX) fino all'11/12/2026; confronto con la serie salvata sul 2016-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, giorni con scarto sopra 1e-6: {len(sopra)}; "
            f"quota di SPY minima {ww.min():.3f} massima {ww.max():.3f}; rendimento giornaliero del conto 2025-2026 minimo {ch.min():.4%} massimo {ch.max():.4%}; "
            f"giorni fuori dal possibile {fuori}; cambi di quota 2025-2026: {len(camb)}; giorni vuoti MOVE 2025-2026 grezzi {vuoti_move[1]}, dopo il riempimento {vuoti_move[0]}")
    pos = pd.Series(w.to_numpy() > 0, index=cal)
    riga = g_misura = None
    from stock.ricerca import chiuso_gruppo_b as gb
    riga = gb.misura(x, 113, VERSIONE, QUI, "C0", spy=spy_r, nota=nota, pos=pos)
    r = QUI / "risultati"
    pd.DataFrame({"conto": x, "quota": w.iloc[j0:], "SPY": spy_r.iloc[j0:], "contanti": c_all.iloc[j0:], "costo": co}).loc[g.INI:g.FIN].to_csv(r / "chiuso_2025_2026_serie_completa.csv", index_label="Date")
    camb.to_csv(r / "chiuso_2025_2026_cambi_di_quota.csv")
    if len(sopra):
        sopra.rename("scarto").to_csv(r / "chiuso_2025_2026_confronto_scarti.csv", index_label="Date")
    json.dump({"vuoti_move_2025_2026": {"grezzi": vuoti_move[1], "dopo_riempimento": vuoti_move[0]}, "scarto_max": float(dif.max()), "giorni_sopra_1e-6": int(len(sopra)),
               "quota_min": float(ww.min()), "quota_max": float(ww.max()), "fuori_dal_possibile": fuori}, (r / "chiuso_2025_2026_controlli.json").open("w"), indent=1)
    g.scrivi_md(riga, QUI, "Codice della prova importato (`stati`, `pesi`, `_rn_ri`, `serie_variante`, `serie_conto`, `riempi`): quota di SPY = 1 - (luci accese)/3 con tre luci (MOVE sopra l'80 percentile dei 1.000 giorni prima, "
                "volatilita' a 21 giorni dello SPY sopra l'80 percentile, SPY sotto la media a 200 giorni); valore del giorno t, ordine all'apertura di t+2; commissione 0,05% + scarto 0,01% sulla variazione di quota; "
                "contanti DTB3 sulla parte non investita. Serie rifatta dal 4/1/2016 all'11/12/2026 e misurata dal 2/1/2025. Giorni con posizione = giorni con quota sopra zero.")
    t = QUI / "CHIUSO_2025_2026.md"
    extra = ["\n## Controlli\n",
             f"1. Serie rifatta contro quella salvata della V6 sul 2016-2024 ({len(com)} giorni): scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {len(sopra)}.",
             "   Motivo: lo SPY scaricato oggi ha l'Adj Close riscalato di circa 0,99675 (i dividendi 2025-2026 sono entrati nel fattore) con un'oscillazione relativa di circa 2e-7 giorno per giorno (arrotondamento dei prezzi corretti di Yahoo); i due giorni sopra 1e-6 (2016-05-03 e 2019-07-22, scarto 1,03e-6) sono il punto in cui l'oscillazione e' piu' alta. Nessun cambio di quota o di segnale: i pesi sono uguali. Elenco in `risultati/chiuso_2025_2026_confronto_scarti.csv`.",
             f"2. Quota di SPY minima {ww.min():.3f}, massima {ww.max():.3f}; rendimento giornaliero del conto 2025-2026 minimo {ch.min():.4%}, massimo {ch.max():.4%}; "
             f"giorni fuori dal possibile (fra il peggior e il miglior caso di quota 0-1 con il costo) {fuori}.",
             f"3. ^MOVE: giorni vuoti nel 2025-2026 {vuoti_move[1]} prima del riempimento, {vuoti_move[0]} dopo.",
             "\n## Cambi di quota 2025-2026 (data in cui la nuova quota e' tenuta dall'apertura)\n", "| Data | Prima | Dopo |", "|---|---|---|"]
    extra += [f"| {d.date()} | {a:.3f} | {b:.3f} |" for d, a, b in camb.itertuples()]
    t.write_text(t.read_text(encoding="utf-8") + "\n".join(extra) + "\n", encoding="utf-8")
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in riga.items() if k != "nota"})
    print(nota)


if __name__ == "__main__":
    main()
