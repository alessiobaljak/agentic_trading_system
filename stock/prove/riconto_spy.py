"""Il riconto di tutte le prove già fatte con la regola dell'11 dicembre 2026 (`METODO.md`, sezione 1, decisione del proprietario:
«l'asticella deve sempre rimanere stabile [...] ogni nuova idea deve vedere solo i propri dati»): la condizione (2) dell'esame da sola è
la probabilità che lo Sharpe della serie sia davvero più alto di quello dello SPY sugli stessi giorni (Φ(z) di Jobson e Korkie con
Memmel, `simulatore/confronti.differenza_sharpe`), almeno 0,80, solo con i dati della serie.

Per ogni serie salvata in `prove/serie/` (le «_chiuso» escono: periodo chiuso), tagliata al 31 dicembre 2024 appena letta e portata oltre
i contanti (DTB3 di FRED, come `riconto_crypto`): (1) lo Sharpe con i costi contro quello dello SPY sugli stessi giorni; (2) la
probabilità di battere lo SPY; (4) i trimestri in guadagno (le finestre di `p054.trimestri` dal primo giorno della serie). La condizione
(3), i costi doppi sopra zero, non si può ricontare (le serie con i costi doppi non sono salvate): per le serie che passano (1), (2) e
(4) si legge nel file dei risultati. **Lo SPY** è la chiusura rettificata di Yahoo (`p054.spy`, gratis, senza chiavi), non quella di
Alpaca dell'esame vero: la differenza è piccola ma c'è (scritto nei risultati). Le serie «_miscela» sono la parte nella miscela della
prova 25 (3/4 la miscela, 1/4 la parte): si ricontano e si segnano, ma l'idea da sola è la serie senza «_miscela» (tranne la miscela
della prova 25, che è la strategia stessa).

Uso: `python -m stock.prove.riconto_spy` (scrive `prove/RICONTO_SPY.md`). Nessun prezzo nel repository: lo SPY e il DTB3 stanno nella
cache fuori (`STOCK_DATI_DIR`).
"""
from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime

import pandas as pd

from stock.prove.p001 import QUI
from stock.prove.p035 import sr
from stock.prove.p054 import spy as spy_di_yahoo
from stock.prove.p054 import trimestri
from stock.prove.p059 import oltre
from stock.prove.riconto_crypto import CHIUSO_DAL, file_dei_risultati, prova_di, serie_tagliate, tassi
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella, confronti

RISULTATI = QUI / "RICONTO_SPY.md"
SOGLIA = asticella.SOGLIA                    # 0,80


def spy_rendimenti(spy_prezzi: pd.Series) -> pd.Series:
    """I rendimenti dello SPY dalle chiusure rettificate, tagliati prima del periodo chiuso."""
    r = spy_prezzi.sort_index().pct_change().dropna()
    return r[[d < CHIUSO_DAL for d in r.index]]


def riconta(tutte: Mapping[str, pd.Series], spy_r: pd.Series, t: pd.Series) -> pd.DataFrame:
    """Le condizioni (1), (2) e (4) per ogni serie, tutte sui giorni in comune con lo SPY, oltre i contanti."""
    righe = []
    spy_o = oltre_i_contanti(spy_r, t)
    for nome, s in sorted(tutte.items()):
        go = oltre({"x": s}, t)["x"]
        comuni = go.index.intersection(spy_o.index)
        if len(comuni) < 60:
            continue
        a, b = go.loc[comuni], spy_o.loc[comuni]
        cfr = confronti.differenza_sharpe(a, b)
        prob = 1 - cfr["p"] if cfr["p"] == cfr["p"] else float("nan")
        q = trimestri(a, a.index.min(), CHIUSO_DAL)
        quota = sum(x > 0 for x in q) / len(q) if q else float("nan")
        righe.append({"serie": nome, "prova": prova_di(nome), "giorni": len(comuni), "sharpe": sr(a), "spy": sr(b),
                      "probabilita": prob, "z": cfr["z"], "trimestri": quota, "n_trimestri": len(q),
                      "miscela": nome.endswith("_miscela") and not nome.startswith("P025_"),
                      "passa_124": bool(sr(a) > sr(b) and prob >= SOGLIA and quota >= 0.6)})
    return pd.DataFrame(righe).sort_values("probabilita", ascending=False).reset_index(drop=True)


def v(x: float, c: int = 2) -> str:
    return "—" if x != x else f"{x:.{c}f}".replace(".", ",")


def testo(d: pd.DataFrame, fonte: str, quando: str) -> list[str]:
    passano = d[d["passa_124"]]
    sole = passano[~passano["miscela"]]
    righe = [
        "# Il riconto delle prove con la regola dell'11 dicembre 2026: battere lo SPY con i soli dati dell'idea", "",
        f"Calcolato da `python -m stock.prove.riconto_spy` il {quando}. Regola: `METODO.md`, sezione 1 (decisione del proprietario: "
        "l'asticella non cambia, ogni idea si giudica solo sui suoi dati). {fonte}; SPY rettificato di Yahoo; tutto tagliato al 31 dicembre "
        "2024.".replace("{fonte}", fonte), "",
        "## In breve", "",
        f"* **Serie ricontate: {len(d)}**. Passano le condizioni (1) Sharpe con i costi sopra lo SPY, (2) probabilità di battere lo SPY "
        f"almeno 0,80 e (4) 60% dei trimestri: **{len(passano)}**, di cui {len(sole)} da sole (le altre sono la versione nella miscela).",
        "* La condizione (3), i costi doppi sopra zero, si legge nel file dei risultati (le serie con i costi doppi non sono salvate).",
        "* Chi passa va ai suoi dati chiusi (dal 2 gennaio 2025 al 30 settembre 2026, `METODO.md` sezione 1, punto 2).", "",
        "## Le serie che passano (1), (2) e (4)", "",
        "| serie | prova | giorni | Sharpe | SPY | **probabilità** | z | trimestri | nella miscela | risultati |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for _, r in passano.iterrows():
        righe.append(f"| `{r['serie']}` | {r['prova']} | {r['giorni']} | {v(r['sharpe'])} | {v(r['spy'])} | **{v(r['probabilita'])}** | "
                     f"{v(r['z'])} | {r['trimestri']:.0%} | {'sì' if r['miscela'] else 'no'} | `{file_dei_risultati(r['serie'])}` |")
    if passano.empty:
        righe.append("| — | | | | | | | | | |")
    righe += ["", "## Tutte le serie (dalla probabilità più alta)", "",
              "| # | serie | prova | giorni | Sharpe | SPY | probabilità | trimestri |", "|---:|---|---|---:|---:|---:|---:|---:|"]
    for i, r in d.iterrows():
        righe.append(f"| {i + 1} | `{r['serie']}` | {r['prova']} | {r['giorni']} | {v(r['sharpe'])} | {v(r['spy'])} | "
                     f"{v(r['probabilita'])} | {r['trimestri']:.0%} |")
    return righe


def main(argv: Sequence[str] | None = None) -> pd.DataFrame:
    argparse.ArgumentParser(prog="python -m stock.prove.riconto_spy").parse_args(argv)
    tutte, _, _ = serie_tagliate()
    t, fonte = tassi()
    spy_r = spy_rendimenti(spy_di_yahoo("2015-11-01", "2024-12-31"))
    d = riconta(tutte, spy_r, t)
    quando = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    RISULTATI.write_text("\n".join(testo(d, fonte, quando)) + "\n")
    p = d[d["passa_124"]]
    print(f"serie {len(d)}; passano (1), (2) e (4): {len(p)} (da sole {int((~p['miscela']).sum())})")
    print(p[["serie", "sharpe", "spy", "probabilita", "trimestri"]].head(20).to_string(index=False))
    return d


if __name__ == "__main__":
    main()
