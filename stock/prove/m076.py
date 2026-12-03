"""Misura 76 — l'alfa contro lo SPY, lo Sharpe come differenza vera e senza il mese migliore, per tutte le serie già salvate (idee I76, I77
e I78, `METODO.md`, sezione 1).

Per ogni serie di `prove/serie/` (i rendimenti giornalieri con i costi di ogni prova): sui suoi giorni, oltre i contanti (il DTB3 del giorno
prima /360, `riesame_contanti.oltre_i_contanti`), l'alfa e il beta contro lo SPY con il t di Newey-West, e lo Sharpe contro quello dello
SPY con lo z di Jobson e Korkie corretto da Memmel (`stock/simulatore/confronti.py`). Lo SPY rettificato da Yahoo e il DTB3 da FRED, come
la prova 54; nessun prezzo nel repository, solo i risultati in `M076_risultati.md`. È una misura: non cambia l'esito di nessuna prova.

    python -m stock.prove.m076
"""
from __future__ import annotations

from datetime import UTC, date, datetime

import pandas as pd

from stock.prove.p001 import QUI, carica_serie
from stock.prove.p054 import dtb3, spy
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore.confronti import alfa_beta, differenza_sharpe, senza_il_mese_migliore

RISULTATI = QUI / "M076_risultati.md"
CONTANTI_AL_TASSO_DAL = 54          # dalla prova 54 i contanti delle prove rendono il DTB3; prima rendevano zero


def numero(nome: str) -> int | None:
    """Il numero della prova dal nome della serie (P025_miscela → 25), o None."""
    try:
        return int(nome[1:4]) if nome.startswith("P") else None
    except ValueError:
        return None


def riga(nome: str, g: pd.Series, spy_r: pd.Series, tassi: pd.Series) -> dict | None:
    g = g.dropna()
    s = spy_r.reindex(g.index).dropna()
    g = g.reindex(s.index)
    if len(g) < 60:
        return None
    go, so = oltre_i_contanti(g, tassi), oltre_i_contanti(s, tassi)
    ab, ds, mm = alfa_beta(go, so), differenza_sharpe(go, so), senza_il_mese_migliore(go, so)
    n = numero(nome)
    return {"serie": nome, "dal": g.index.min(), "al": g.index.max(), "giorni": len(g), "sr": ds["sr_a"], "sr_spy": ds["sr_b"],
            "diff": ds["differenza_anno"], "z": ds["z"], "p": ds["p"], "alfa": ab["alfa_anno"], "t_alfa": ab["t_alfa"], "beta": ab["beta"],
            "mese": mm["mese"], "guadagno_mese": mm["guadagno_mese"], "sr_senza": mm["sr_senza"], "sr_spy_senza": mm["sr_spy_senza"],
            "contanti_a_zero": n is not None and n < CONTANTI_AL_TASSO_DAL}


def main() -> None:
    tutte = carica_serie()
    tassi = dtb3()
    dal = min(x.index.min() for x in tutte.values())
    al = max(x.index.max() for x in tutte.values())
    ch = spy(str(dal - pd.Timedelta(days=10)), str(al))
    spy_r = ch.pct_change().dropna()
    righe = [r for nome, g in sorted(tutte.items()) if (r := riga(nome, g, spy_r, tassi)) is not None]
    t = pd.DataFrame(righe).sort_values("t_alfa", ascending=False)
    testo = ["# Misura 76 — l'alfa contro lo SPY, lo Sharpe come differenza vera e senza il mese migliore, per tutte le serie salvate", "",
             (f"Calcolato da `python -m stock.prove.m076` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC (idee I76, I77 e I78, `METODO.md`, "
              "sezione 1). Ogni serie sui suoi giorni, oltre i contanti (DTB3 del giorno prima /360); lo SPY di Yahoo rettificato sugli "
              "stessi giorni. Alfa e beta: regressione della serie sullo SPY, t di Newey-West (ritardi 4·(n/100)^(2/9)). Differenza: Sharpe "
              "annuo della serie meno quello dello SPY, z di Jobson e Korkie con la correzione di Memmel, p a una coda. Senza il mese migliore: lo Sharpe senza i giorni del mese con il guadagno più "
              "alto della serie, e lo SPY senza lo stesso mese. È una misura: "
              "nessun esito cambia."), "",
             ("**Attenzione:** le prove prima della 54 tenevano i contanti a zero; oltre i contanti, il tempo passato fuori dal mercato "
              "conta come una perdita pari al tasso (segnate con «sì» nell'ultima colonna): per loro alfa e Sharpe qui sono un po' più bassi "
              "del giusto (al tasso medio del 2016-2024, circa l'1,6% l'anno per tutto il tempo in contanti)."), "",
             f"Serie: {len(t)} (escluse quelle con meno di 60 giorni). Ordinate per il t dell'alfa.", "",
             "| Serie | Dal | Al | Giorni | Sharpe | Sharpe SPY | Differenza | z | p | Alfa l'anno | t alfa | Beta | Mese migliore | Sharpe senza | SPY senza | Contanti a zero |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in t.itertuples():
        testo.append(f"| {r.serie} | {r.dal} | {r.al} | {r.giorni} | {r.sr:.2f} | {r.sr_spy:.2f} | {r.diff:+.2f} | {r.z:.2f} | {r.p:.3f} | "
                     f"{r.alfa:+.2%} | {r.t_alfa:.2f} | {r.beta:.2f} | {r.mese} ({r.guadagno_mese:+.1%}) | {r.sr_senza:.2f} | {r.sr_spy_senza:.2f} | "
                     f"{'sì' if r.contanti_a_zero else ''} |")
    forti = t[(t["t_alfa"] >= 2) | (t["z"] >= 1.645)]
    testo += ["", "**In breve:** serie con il t dell'alfa almeno 2: "
              + (", ".join(f"{r.serie} ({r.t_alfa:.2f})" for r in t[t["t_alfa"] >= 2].itertuples()) or "nessuna")
              + "; serie con lo Sharpe più alto dello SPY con p sotto 0,05: "
              + (", ".join(f"{r.serie} (z {r.z:.2f})" for r in t[t["z"] >= 1.645].itertuples()) or "nessuna") + ".",
              f"Serie in tutte e due le liste o in una: {len(forti)}.",
              "Serie con lo Sharpe sopra quello dello SPY che scendono sotto lo SPY quando a tutte e due si toglie il mese migliore della serie: "
              + (", ".join(f"{r.serie} ({r.sr:.2f} → {r.sr_senza:.2f} contro lo SPY {r.sr_spy:.2f} → {r.sr_spy_senza:.2f}, {r.mese})"
                           for r in t[(t["sr"] > t["sr_spy"]) & (t["sr_senza"] <= t["sr_spy_senza"])].itertuples()) or "nessuna") + "."]
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join(testo[-2:]))


if __name__ == "__main__":
    main()
