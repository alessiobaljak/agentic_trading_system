"""Prova 028 sul 2025-2026 (regole: l'aggiunta del 2 gennaio 2027 in forex/ricerca/prova_028/REGOLE.md). Lo stesso motore e lo stesso calcolo, cambiano solo gli anni.

  PYTHONPATH=. python3 forex/ricerca/prova_028/chiuso_028.py prova_generale    gli stessi passi sul 2016-2024: deve rifare la prova 028 con le spese di oggi
  PYTHONPATH=. python3 forex/ricerca/prova_028/chiuso_028.py apri              il 2025-2026, solo se la prova e' aperta (forex/ricerca/vault.py)
Nessun risultato in questo file."""
import sys
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from forex.ricerca import dati, esame as E, scarica, vault
from forex.ricerca.prova_028 import calcolo as C, motore as M

PROVA = 28
CRITERI = dict(sharpe=0.40, discesa=-0.075)          # la meta' dello Sharpe e una volta e mezza la discesa della B nel 2016-2024, scritti prima


def prepara(apri: bool):
    """Il motore legge prezzi, giorni e cambi del 2025-2026 dalla prova aperta; tassi e differenze li aggiunge da solo `spese`."""
    if not apri: return M.decisioni()
    if not vault.aperta(PROVA): raise vault.PeriodoChiuso("la prova 28 non e' aperta")
    cal, M.minuti = dati.calendario(prova=PROVA), lambda c, prima=False: dati.minuti(c, [2024, 2025, 2026], PROVA)
    M.calendario = lambda prima=False: cal
    M.dollari = lambda c, prima=False: None if c[3:] == "USD" else dati.in_dollari(c[3:], PROVA)
    return [pd.Timestamp(x) for x in pd.read_csv(M.QUI / "calendario_2025_2026.csv").data]


def una(a):
    c, apri = a; giorni = prepara(apri); ops, saltate = C.scorri([c], M.coppie_di_giorni(giorni), percorso=True, uscite=("A",)); return ops["A"], saltate


def principale(apri: bool):
    giorni = prepara(apri)
    if apri: scarica.controlla_completo(M.GRUPPO)                   # si ferma se a una coppia manca un pezzo (revisore, 2 gennaio 2027)
    with ProcessPoolExecutor(3) as ex: r = list(ex.map(una, [(c, apri) for c in M.GRUPPO]))
    t = pd.concat([x for x, _ in r], ignore_index=True); saltate = [s for _, y in r for s in y]; da = "2025-01-01" if apri else "2016-01-01"; fuori = {}
    for v in "BA":
        q = C.versione(v, {"A": t}, M.GRUPPO); s = {d: C.serie(q, doppia=d)[da:] for d in (False, True)}; x = s[False]; c = (1 + x).cumprod()
        anni = (1 + x).groupby(x.index.year).prod() - 1; ev = q.assign(p=q.peso * q.netto, l=q.peso * q.lordo).groupby("data")[["l", "p"]].sum()
        fuori[v] = dict(netto=c.iloc[-1] - 1, anni={int(k): z for k, z in anni.items()}, sharpe=E.sharpe(x), discesa=float((c / c.cummax() - 1).min()), eventi=len(ev),
                        riunioni_in_guadagno=int((ev.p > 0).sum()), lordo_medio=ev.l.mean(), netto_medio=ev.p.mean(), operazioni=len(q), differenza_doppia=float((1 + s[True]).prod() - 1),
                        peggiore_dentro=C.dentro_il_giorno(q), per_coppia=(q.peso * q.netto).groupby(q.coppia).sum().to_dict(), per_evento={str(k.date()): z for k, z in ev.p.items()})
        if apri:
            x.rename("netto").rename_axis("giorno").to_csv(M.QUI / f"chiuso_serie_{v}.csv", float_format="%.8f")
            q[["entrata", "uscita", "coppia", "lato", "peso", "lordo", "differenza", "scarto", "notte", "netto"]].to_csv(M.QUI / f"chiuso_operazioni_{v}.csv", index=False, float_format="%.8f")
    b = fuori["B"]; cond = dict(netto_positivo=b["netto"] > 0, nessun_anno_in_perdita=min(b["anni"].values()) > 0, sharpe=b["sharpe"] >= CRITERI["sharpe"], discesa=b["discesa"] >= CRITERI["discesa"])
    tardi = t[(t.ritardo > 5) | (t.notti > 1)][["coppia", "entrata", "uscita", "notti", "ritardo"]]; print("uscite in ritardo o piu' di una notte:", len(tardi)); print(tardi.to_string() if apri else "")
    for v, d in fuori.items(): print(v, {k: ({a: round(z * 100, 2) for a, z in w.items()} if isinstance(w, dict) else round(w * 100, 3) if k in ("netto", "discesa", "lordo_medio", "netto_medio", "differenza_doppia") else w) for k, w in d.items()})
    print("riunioni", len(giorni), "saltate", saltate, "condizioni sulla B", cond, "tutte", all(cond.values()))


if __name__ == "__main__": principale(sys.argv[1:] == ["apri"])
