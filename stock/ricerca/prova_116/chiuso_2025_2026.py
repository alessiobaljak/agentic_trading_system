"""Prova 116, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026; versione fissata il 20 dicembre in ricerca/CHIUSO_TUTTE.md).
Versione fissata: V5 «quota dosata», tipo C0 (sul conto, contanti tolti ogni giorno). Una sola versione.
Importa prova.py SENZA modificarlo (segnali, bersagli, sul_calendario, simula): cambia solo la fine dei dati (prezzi SPY Alpaca fino all'11/12/2026 in dati_chiuso/;
DIX_raw.csv gia' scaricato il 20/12, non riscaricato) e i contanti (chiuso_g1.contanti, DTB3 del periodo chiuso).
Lancio: python3 -m stock.ricerca.prova_116.chiuso_2025_2026
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import vault
from stock.ricerca import chiuso_gruppo_b as gb
from stock.ricerca.prova_116 import prova as P

QUI = P.QUI
DC = QUI / "dati_chiuso"
VERSIONE = "V5 (quota dosata: SPY 125% se non G20 e D50, 50% se G20, 100% altrimenti; prestito 3% oltre il 100%)"


def main() -> None:
    assert vault.aperta(116), "apertura non segnata"
    g.sposta_fine()
    b = pd.read_csv(DC / "alpaca_SPY_1Day_2015-01-01_2026-12-12_all.csv.gz", index_col=0)
    b.index = pd.to_datetime(b.index, utc=True).tz_convert("America/New_York")
    b.index = pd.DatetimeIndex(b.index.tz_localize(None)).normalize()
    spy_b = vault.taglia(b)
    dix = vault.taglia(pd.read_csv(P.DATI / "DIX_raw.csv", index_col=0, parse_dates=True))
    cal_all = spy_b.index
    o, cl = spy_b["Open"].to_numpy(float), spy_b["Close"].to_numpy(float)
    rn_all = np.r_[0.0, o[1:] / cl[:-1] - 1]
    ri_all = cl / o - 1
    j0 = int(np.flatnonzero(cal_all >= P.INIZIO)[0])
    cal = cal_all[j0:]
    rn, ri = rn_all[j0:], ri_all[j0:]
    c = g.contanti(cal)
    s = P.segnali(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float))
    s.index = dix.index
    tg = P.bersagli(s)
    w = P.sul_calendario(tg["V5"], cal).fillna(0.0).to_numpy(float)
    r = P.simula(w, rn, ri, c.to_numpy(float))
    x = pd.Series(r["x"], index=cal)
    costo = pd.Series(r["costo"], index=cal)
    spy_r = pd.Series((1 + rn) * (1 + ri) - 1, index=cal)
    wq = pd.Series(w, index=cal)
    # 1) confronto con la serie salvata sul 2016-2024
    vec = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    com = vec.index.intersection(x.index)
    com = com[com <= "2024-12-31"]
    dif = (vec.loc[com, "V5"] - x[com]).abs()
    sopra = dif[dif > 1e-6]
    difq = (pd.read_csv(P.RIS / "posizioni.csv", index_col=0, parse_dates=True).loc[com, "V5_quota"] - wq[com]).abs()
    difc = (vec.loc[com, "contanti"] - c[com]).abs()
    difs = (vec.loc[com, "SPY"] - spy_r[com]).abs()
    # 2) minimo, massimo, quota massima
    ch = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    wc = wq[(wq.index >= g.INI) & (wq.index <= g.FIN)]
    assert wq.max() <= 1.25 + 1e-12
    nota = (f"prezzi SPY Alpaca fino all'11/12/2026, DIX del 20/12/2026; confronto con la serie salvata sul 2016-2024: {len(com)} giorni, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {len(sopra)} "
            f"(quote diverse: {int((difq > 1e-12).sum())}, scarto contanti {difc.max():.1e}, scarto SPY {difs.max():.1e}); "
            f"quota massima {wq.max():.3f} (2025-2026 {wc.max():.3f}, minima {wc.min():.3f}); rendimento giornaliero 2025-2026 minimo {ch.min():.4%} massimo {ch.max():.4%}; "
            f"chiusure forzate {len(r['forzate'])}, conto morto {r['morto']}, leva massima {r['leva_max']:.3f}")
    riga = gb.misura(x, 116, VERSIONE, QUI, "C0", spy=spy_r, nota=nota, pos=pd.Series(w != 0, index=cal))
    R = QUI / "risultati"
    pd.DataFrame({"conto": x, "quota": wq, "SPY": spy_r, "contanti": c, "costo": costo}).loc[g.INI:g.FIN].to_csv(R / "chiuso_2025_2026_serie_completa.csv", index_label="Date")
    if len(sopra):
        sopra.rename("scarto").to_csv(R / "chiuso_2025_2026_confronto_scarti.csv", index_label="Date")
    json.dump({"scarto_max": float(dif.max()), "giorni_sopra_1e-6": int(len(sopra)), "quote_diverse": int((difq > 1e-12).sum()), "quota_max": float(wq.max()),
               "min_giorno": float(ch.min()), "max_giorno": float(ch.max()), "forzate": len(r["forzate"]), "leva_max": r["leva_max"]}, (R / "chiuso_2025_2026_controlli.json").open("w"), indent=1)
    g.scrivi_md(riga, QUI, "Codice della prova importato (`segnali`, `bersagli`, `sul_calendario`, `simula`): segnale del giorno t dopo la chiusura, ordine all'apertura di t+2; "
                "soglie sui 504 valori precedenti; scarto 0,02% per lato e tassa 20,60e-6 sulle vendite; prestito 3% sulla parte oltre il 100%; contanti DTB3 sulla parte non investita. "
                "Serie rifatta dal 4/1/2016 all'11/12/2026 e misurata dal 2/1/2025.")
    t = QUI / "CHIUSO_2025_2026.md"
    txt = t.read_text(encoding="utf-8").replace("SPY: Adj Close Yahoo, stessi giorni.", "SPY tenuto: barre Alpaca (apertura-chiusura con il salto notturno, come nella prova), stessi giorni.")
    extra = ["\n## Controlli\n",
             f"1. Serie rifatta contro quella salvata della V5 sul 2016-2024 ({len(com)} giorni): scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {len(sopra)}. "
             f"Quote diverse: {int((difq > 1e-12).sum())}; scarto massimo dei contanti {difc.max():.1e}; scarto massimo dello SPY {difs.max():.1e}.",
             f"2. Quota di SPY massima {wq.max():.3f} (limite 1,25); 2025-2026 minima {wc.min():.3f}, massima {wc.max():.3f}; rendimento giornaliero del conto 2025-2026 minimo {ch.min():.4%}, massimo {ch.max():.4%}; "
             f"chiusure forzate {len(r['forzate'])}; leva massima {r['leva_max']:.3f}."]
    t.write_text(txt + "\n".join(extra) + "\n", encoding="utf-8")
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in riga.items() if k != "nota"})
    print(nota)


if __name__ == "__main__":
    main()
