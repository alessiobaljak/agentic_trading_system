"""Il riesame delle prove 55, 56 e 57 con i contanti al tasso dei buoni del Tesoro (`METODO.md`, sezione 4).

Dalla prova 54 i contanti di una prova rendono ogni giorno di calendario il DTB3 del giorno prima diviso 360. Le prove 55, 56 e 57 hanno
fatto l'esame con i contanti a zero (visto il 30 novembre 2026 scrivendo la prova 58): qui si rifà il loro conto **con le stesse regole,
lo stesso programma e lo stesso esame**, cambiando solo la serie dei rendimenti come la prova 58 (`p058.con_i_contanti`): ogni giorno in
più la parte del conto in contanti alla chiusura prima (contanti diviso valore del conto, letti dal simulatore, compresi i soldi delle
vendite allo scoperto) per il rendimento dei contanti. Lo Sharpe resta sui rendimenti grezzi, come per lo SPY. Le cifre in dollari del
simulatore (costi pagati, valore finale) restano quelle con i contanti a zero.

Si lancia con `python -m stock.prove.p055r` (e `p056r`, `p057r`) sul lavoro di GitHub della ricerca: riscrive `P05x_risultati.md` e la
serie salvata per l'asticella, con una nota in cima e i numeri con i contanti a zero accanto. Senza FRED si ferma: l'esame non si rifà con
i contanti a zero.
"""
from __future__ import annotations

import importlib
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta

import pandas as pd

from stock.prove.p035 import sr, tot
from stock.prove.p054 import contanti, dtb3
from stock.prove.p058 import con_i_contanti

FINO = date(2024, 12, 31)


def con_la_cassa(simula: Callable) -> Callable:
    """`simula_conto` che tiene anche, nel risultato (`.cassa`), la parte del conto in contanti alla chiusura di ogni giorno: letta dallo
    stato che il simulatore passa alla strategia, prima della decisione (come `p058.strategia`). La strategia non cambia."""
    def simula_e_conta(barre, strategia, costi, **kw):
        cassa: dict = {}

        def decidi(giorno, storia, stato):
            v = stato.valore()
            cassa[giorno] = stato.contanti / v if v > 0 else 0.0
            return strategia(giorno, storia, stato)
        r = simula(barre, decidi, costi, **kw)
        r.cassa = cassa
        return r
    return simula_e_conta


def al_tasso(c: dict, tassi: pd.Series) -> dict:
    """Le serie di `calcola` con i contanti al tasso: `g` diventa la serie dell'esame, quella di prima resta in `zero`. Anche la serie
    «accanto» della prova 57 (con le notizie, da leggere)."""
    if c.get("g") is None:
        return c
    c["zero"] = c["g"]
    c["g"] = {k: con_i_contanti(v, c["out"][k].cassa, tassi) for k, v in c["g"].items()}
    acc = c.get("accanto")
    if acc:
        acc["g"] = {k: con_i_contanti(v, acc["out"][k].cassa, tassi) for k, v in acc["g"].items()}
    return c


def oltre_i_contanti(g: pd.Series, tassi: pd.Series) -> pd.Series:
    """La serie `g` meno il rendimento dei contanti dello stesso giorno (il DTB3 del giorno prima /360 per i giorni di calendario dalla
    chiusura prima, `p054.contanti`): la serie su cui si conta lo Sharpe dell'esame dalla prova 59 (`METODO.md`, sezione 4). Il primo
    giorno della serie non ha una chiusura prima e resta com'è."""
    cal = list(g.index)
    return g - contanti(cal, tassi).reindex(cal).fillna(0.0)


def tassi_dei_buoni(numero: str, finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED e la fonte; senza FRED ci si ferma (nella prova locale si va avanti con i contanti a zero, e si dice)."""
    try:
        t = dtb3()
        if t.empty or t.index.min() > date(2015, 12, 1) or t.index.max() < FINO - timedelta(days=10):
            raise ValueError("il DTB3 non copre il 2016-2024")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        if finta:
            return pd.Series([0.0], index=[date(1954, 1, 4)]), f"senza FRED ({type(e).__name__}): contanti a zero"
        raise SystemExit(f"riesame della prova {numero} fermato: il DTB3 di FRED non è disponibile ({type(e).__name__}: "
                         f"{str(e)[:150]}). Rilanciare quando FRED risponde.") from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def nota(numero: str, fonte: str, c: dict) -> str:
    z = c["zero"]
    return (f"**Riesame del {datetime.now(UTC):%Y-%m-%d} con i contanti al tasso dei buoni del Tesoro** (`METODO.md`, sezione 4: dalla "
            f"prova 54 i contanti rendono il DTB3; la prima versione di questi risultati li teneva a zero ed è nella storia di git). "
            f"Rifatto da `python -m stock.prove.p{numero}r` (`riesame_contanti.py`) con le stesse regole e lo stesso esame; {fonte}. I "
            "contanti comprendono i soldi delle vendite allo scoperto, come la prova 58; le cifre in dollari del simulatore (costi, valore "
            f"finale) restano con i contanti a zero. **Con i contanti a zero** (la versione di prima): Sharpe con i costi "
            f"{sr(z['costi']):.2f}, con i costi doppi {sr(z['costi doppi']):.2f}, senza costi {sr(z['senza costi']):.2f}; guadagno "
            f"totale con i costi {tot(z['costi']):+.1%}.")


def riesame(numero: str, finta: bool = False) -> dict:
    """Rifà `stock.prove.p<numero>` con i contanti al tasso e mette la nota in cima ai risultati. Restituisce il `calcola` rifatto."""
    m = importlib.import_module(f"stock.prove.p{numero}")
    tassi, fonte = tassi_dei_buoni(numero, finta)
    m.simula_conto = con_la_cassa(m.simula_conto)
    calcola = m.calcola
    preso: dict = {}

    def calcola_al_tasso(f: bool = False) -> dict:
        c = al_tasso(calcola(f), tassi)
        preso.update(c)
        return c
    m.calcola = calcola_al_tasso
    m.main(finta)
    if finta:
        print(f"PROVA LOCALE del riesame {numero}: {fonte}")
        return preso
    if preso.get("g") is not None:
        righe = m.RISULTATI.read_text().split("\n")
        righe[2:2] = [nota(numero, fonte, preso), ""]
        m.RISULTATI.write_text("\n".join(righe))
        print(nota(numero, fonte, preso)[-160:])
    return preso
