"""F5 con la tendenza e il tetto al 50% mese per mese dal 2021 a oggi (il proprietario, 23 dicembre 2026: «fammi vedere questa f5 tetto demo 50 come era andata dal
2021 ad oggi mese per mese»). Solo da mostrare, nessuna scelta. Tre pezzi messi in fila, tutti al 300%, spese e funding compresi:
1. dal 4 gennaio 2021 al 13 dicembre 2026: le serie della prova 282 B (stop a -35% controllato al minuto), sviluppo e periodo chiuso già aperto dal proprietario;
2. dal 14 al 20 dicembre 2026: la settimana rifatta qui con le funzioni del bot (tendenza e tetto) sui pesi di F5 di quel lunedì, prezzi e funding di Binance;
3. dal 21 dicembre 2026: il paper del bot (docs/state.md).
Uso: python3 -m research.miglioramenti.misure_f5.f5tb_mese_per_mese"""
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
P7 = QUI.parents[1] / "programma7"
COSTO_SETTIMANA = 0.00145      # spese medie di un lunedì di F5 a limite, frazione del conto (30,0% su 311 lunedì sarebbe 0,00096; per la tendenza, più giro: x1,5)


def settimana_14_20() -> pd.Series:
    from bot.portafoglio import f5
    from research.programma6 import seconda as sc
    from research.programma6.paper import aggiorna as ag
    from research.programma7.revisione_g1n import nucleo as n
    pj = json.loads(subprocess.run(["git", "show", "f2c2511:research/programma6/paper/paper.json"], capture_output=True, text=True).stdout)["adesso"]["F5"]
    assert pj["lunedi"] == "2026-12-14"
    pan = sc.pannello()
    ag.applica_stima(pan)
    t0, sim, C = pan["t0"], pan["simboli"], np.asarray(pan["close"], float)
    m = int(sc.giorno(2026, 12, 14))
    pesi = {s: float(v) for lato in ("long", "short") for s, v in pj[lato].items()}
    for segno in (1, -1):                                   # ogni lato somma 1, come nel bot prima del 300%
        tot = sum(abs(v) for v in pesi.values() if v * segno > 0)
        pesi = {s: (v / tot if v * segno > 0 else v) for s, v in pesi.items()}
    ch = {s: {t0 + k: float(C[k, sim.index(s)]) for k in range(m - t0 - 60, m - t0) if np.isfinite(C[k, sim.index(s)])} for s in pesi}
    con, info = f5.filtro_tendenza(pesi, {s: f5.sigma_30(ch[s], m) for s in pesi}, {s: f5.tendenza_20(ch[s], m) for s in pesi}, "s")
    con, _ = f5.tetto_per_moneta(con, f5.PaperF5TB.TETTO, f5.PaperF5TB.ESPOSIZIONE)
    x = np.zeros(len(sim))
    for s, v in con.items():
        x[sim.index(s)] = 1.5 * v
    print("14-20 dicembre:", info, "monete", int((x != 0).sum()), "peso massimo", round(float(np.abs(x).max()), 3), "somma", round(float(np.abs(x).sum()), 2))
    R, F = n.ritorni_tenuta(pan["open"], pan["close"]), pan["funding"]
    out = {}
    for g in range(m - t0, m - t0 + 7):
        r = float(x @ np.nan_to_num(R[g]) - x @ np.nan_to_num(F[g])) - (COSTO_SETTIMANA if g == m - t0 else 0.0)
        out[t0 + g] = r
        x = x * (1 + np.nan_to_num(R[g])) / (1 + r)
    return pd.Series(out)


def main():
    a = pd.read_csv(P7 / "risultati_duecentottantaduesima" / "giorni_F5T_B.csv.gz", index_col=0)["rendimento"]
    b = pd.read_csv(P7 / "risultati_duecentottantaduesima_chiuso" / "giorni_F5T_B_chiuso.csv.gz", index_col=0)["rendimento"]
    s = settimana_14_20()
    testo = (QUI.parents[2] / "docs" / "state.md").read_text()
    ora = re.search(r"_Generato: ([\d-]+ [\d:]+) UTC_", testo).group(1)
    eq = float(re.search(r"tetto al 50%: acceso, equity \$([\d,.]+)", testo).group(1).replace(",", ""))
    oggi = pd.Series({20808: eq / 10000 - 1})              # dal 21 dicembre a questo stato, in un colpo solo
    assert pd.to_datetime(20808 * 86400, unit="s").strftime("%Y-%m-%d") == "2026-12-21"
    r = pd.concat([a, b, s, oggi])
    assert r.index.is_unique and list(np.diff(r.index)) == [1] * (len(r) - 1), "giorni mancanti o doppi"
    d = pd.to_datetime(r.index.to_numpy() * 86400, unit="s")
    mesi = (1 + r).groupby([d.year, d.month]).prod() - 1
    tab = mesi.unstack()
    anni = (1 + r).groupby(d.year).prod() - 1
    curva = 1000 * (1 + r).cumprod()
    out = {"stato_del": ora, "mesi": {f"{y}-{m:02d}": round(float(v), 4) for (y, m), v in mesi.items()}, "anni": {int(y): round(float(v), 4) for y, v in anni.items()},
           "mesi_in_guadagno": int((mesi > 0).sum()), "mesi_totali": int(len(mesi)), "saldo_da_1000": round(float(curva.iloc[-1]), 0),
           "saldo_fine_anno_da_1000": {int(y): round(float(v), 0) for y, v in curva.groupby(d.year).last().items()},
           "discesa_massima": round(float((curva / curva.cummax() - 1).min()), 4), "settimana_14_20_dicembre": round(float((1 + s).prod() - 1), 4),
           "dal_21_dicembre": round(eq / 10000 - 1, 4), "mese_mediano": round(float(mesi.median()), 4)}
    (QUI / "f5tb_mese_per_mese.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print((100 * tab).round(1).to_string())
    print({k: v for k, v in out.items() if k != "mesi"})
    return tab, anni


if __name__ == "__main__":
    main()
