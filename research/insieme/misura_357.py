"""F5 e «Comprare i crolli» sullo stesso conto, misurati in avanti a tavolino ogni lunedì (il proprietario, 2 gennaio 2027: «Sì, misurala»; prova 357 versione A).

Nessun conto nuovo e nessun ordine: dai valori di fine giornata dei due conti paper a prezzi veri (`docs/state.md`), dal 4 gennaio 2027. Il conto insieme fa ogni giorno il rendimento di F5 con la
tendenza solo sulle comprate più **un terzo** di quello dei crolli: nella 357 ogni posizione dei crolli è il 3,33% del conto, nel suo conto paper è il 10%. È una stima: non c'è la regola del margine, non
c'è l'effetto del conto che cresce dentro il giorno, e nel conto paper i crolli possono essere coperti con il Bitcoin mentre nella 357 da 1.000 USDT non lo sono mai.

Uso, dalla radice: python3 -m research.insieme.misura_357   (scrive research/insieme/MISURA_357.md e .json; i giorni già salvati non si perdono)."""
from __future__ import annotations

import json
from pathlib import Path

from gate2.confronto_giorni import STATO, paper

QUI = Path(__file__).resolve().parent
USCITA = QUI / "MISURA_357.json"
DAL, BASE, CROLLI, PARTE = "2027-01-04", "f5tl", "crolli", 1 / 3


def insieme(valori: dict, dal: str = DAL) -> list:
    """[(giorno, rendimento di F5, dei crolli, insieme)] dei giorni interi da ``dal``; un giorno senza uno dei due valori, o senza quello del giorno prima, si salta."""
    out, date = [], sorted(valori)
    for ieri, g in zip(date, date[1:]):
        a, b = valori[ieri], valori[g]
        if g >= dal and all(n in x for n in (BASE, CROLLI) for x in (a, b)):
            r = {n: b[n] / a[n] - 1 for n in (BASE, CROLLI)}
            out.append((g, r[BASE], r[CROLLI], r[BASE] + PARTE * r[CROLLI]))
    return out


def conto(rendimenti: list) -> tuple:
    """(composto, discesa più grande) di una serie di rendimenti."""
    v, cima, giu = 1.0, 1.0, 0.0
    for r in rendimenti:
        v *= 1 + r
        cima = max(cima, v)
        giu = min(giu, v / cima - 1)
    return v - 1, giu


def main() -> None:
    prima = json.loads(USCITA.read_text(encoding="utf-8")) if USCITA.exists() else {}
    valori = prima | {g: x for g, x in paper(STATO.read_text(encoding="utf-8"), (BASE, CROLLI)).items() if g >= "2027-01-03"}
    USCITA.write_text(json.dumps(dict(sorted(valori.items())), indent=0) + "\n", encoding="utf-8")
    righe = insieme(valori)
    (f5, d5), (ins, di) = conto([r[1] for r in righe]), conto([r[3] for r in righe])
    testo = ["# F5 e «Comprare i crolli» sullo stesso conto: misura in avanti (prova 357 A)", "", "Da `research/insieme/misura_357.py`: stima a tavolino dai due conti paper, dal 4 gennaio 2027. Non si usa per scegliere: conferma e basta.", "",
             f"**{len(righe)} giorni interi.** Insieme {ins:+.2%}, discesa {di:.2%}; F5 da sola {f5:+.2%}, discesa {d5:.2%}; differenza {(1 + ins) / (1 + f5) - 1:+.2%}." if righe else "Nessun giorno intero ancora: si comincia lunedì 4 gennaio.",
             "", "| giorno | F5 | crolli (conto loro) | insieme |", "|---|---|---|---|"] + [f"| {g} | {a:+.2%} | {b:+.2%} | {c:+.2%} |" for g, a, b, c in righe]
    USCITA.with_suffix(".md").write_text("\n".join(testo) + "\n", encoding="utf-8")
    print(testo[4])


if __name__ == "__main__":
    main()
